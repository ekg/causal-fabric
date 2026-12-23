# Round-17 lane `higherdim` — all-dimensional Conjecture F

Owner `round17-higherdim` · round 17 · claim prefix `R17HDIM-` ·
command `python3 -m experiments.round17_higherdim.run_all` ·
test command `python3 -m pytest -q tests/test_round17_higherdim.py`.

## 0. Result

**Theorem (All-dimensional Conjecture F).** Let `n >= 2` and let
`f` be a real functional on nonempty compact convex subsets `K ⊂ R^n`.
Assume:

- **(A1)** translation invariance `f(K+t)=f(K)`;
- **(A2)** Minkowski additivity `f(K+L)=f(K)+f(L)`;
- **(A5)** segment law `f([x,y])=|x-y|`;
- **(TB)** universal planar triangle bound
  `f(conv{a,b,c}) <= (|a-b|+|b-c|+|c-a|)/2` for every triple in `R^n`;
- **(HL)** sup-norm Lipschitz continuity on the support-function span, or
  **(A6)** inclusion monotonicity (`K ⊂ L => f(K) <= f(L)`), which implies
  HL with constant `f(B)`.

Then
`f(K) = W_2(K) := ∫_{S^{n-1}} h_K(u) dμ_0(u)`
for every compact convex `K ⊂ R^n`, where `μ_0` is the unique
rotation-invariant even finite measure on `S^{n-1}` satisfying
`∫ |u·v| dμ_0(u) = 2|v|` for all `v ∈ R^n`. Equivalently, `f` is normalized
mean width in every dimension; in particular on every affine 2-plane `P` it
is half the planar perimeter.

This closes the `n >= 3` question left open in `round17_foundations`. The
tetrahedral cuboctahedron non-zonotope obstruction remains valid: it rules
out the **direct segment-decomposition proof route**, not the theorem.

The hypothesis set is exactly the abstract price class of the Round-16/17
Conjecture F classification. The proof does **not** construct a tensor
spectral point, verify the unverified OpenAI Euclidean flat-law preprint, or
prove a causal/nearest-neighbour realization. Bare Hausdorff continuity
(A3) without HL remains the Round-16 proof gap and is not used.

---

## 1. Step H1 — signed support-function representation

Let `H = span{h_K − h_L : K,L compact convex in R^n}` with the sup norm on
`S^{n-1}`. Under (HL), `L_f(h_K − h_L) := f(K) − f(L)` is a well-defined
real-linear functional on `H`, bounded by the HL constant times `||·||∞`.
Under (A6), `K ⊂ L + εB` and `L ⊂ K + εB` whenever
`||h_K − h_L||∞ <= ε`, so monotonicity and (A2) give
`|f(K) − f(L)| <= f(εB) = ε f(B)`. Here positive homogeneity holds because A2
gives `f(nK)=n f(K)` and `f(K/n)=f(K)/n` for integers `n>=1` (as `n` copies
of `K/n` sum to `K`), hence rational homogeneity, and monotonicity squeezes
`f(εB)` between rational multiples `r_n f(B) <= f(εB) <= s_n f(B)` with
`r_n,s_n -> ε`; also `f(point)=0` by A5 and monotonicity gives `f>=0`.
Hence (A6) implies (HL).

The support functions span a dense subspace of `C(S^{n-1})`: for any smooth
odd or general `g` on the sphere, extend it 1-homogeneously to `R^n`; for
`C` large enough, `g(v)+C|v|` has nonnegative spherical Hessian
`Hess_{S^{n-1}}(g+C)+ (g+C)I >= 0`, hence is the support function of a
compact convex body, so `g` is a difference of two support functions. By
Riesz representation and density, there is a unique finite signed Radon
measure `μ` on `S^{n-1}` such that

`f(K) = ∫ h_K(u) dμ(u)`

for every compact convex `K`. Translation invariance (A1) gives
`∫ u·t dμ(u) = 0` for all `t ∈ R^n`, so `∫ u dμ(u) = 0` (zero barycentre).
This is the functional classification of `round16_invariants` /
`round17_foundations`, now used in dimension `n`; no new hypothesis is
introduced beyond HL/A6.

## 2. Step H2 — segment law fixes the even part up to a rotation-invariant measure

For `v ∈ R^n`, (A5) gives

`|v| = f([0,v]) = ∫ max(0,u·v) dμ(u)`.

Decompose `μ = μ_e + μ_o` into even and odd parts under `u ↦ -u`. Since
`max(0,a) = (a + |a|)/2`, the zero-barycentre identity kills the linear
term `∫ u·v dμ`, and `|u·v|` is even in `u`, so only `μ_e` remains:

`∫ |u·v| dμ_e(u) = 2|v|`  for every `v ∈ R^n`.   (1)

`μ_e` is an even signed measure. Equation (1) determines `μ_e` uniquely.

### Lemma 1 (cosine transform injective on even measures)

The spherical cosine transform `Cη(v) := ∫ |u·v| dη(u)` is injective on
finite even signed measures `η` on `S^{n-1}`.

**Proof.** Homogeneity in `v` reduces to `v ∈ S^{n-1}`. For a finite even signed
measure `η`, integrate `Cη(v)` against any spherical harmonic `Y_l(v)` and
use Fubini plus rotational invariance: by Funk–Hecke, the action of `C` on
degree-`l` harmonics is the scalar obtained by expanding `|u·v|` in
Gegenbauer polynomials `C_l^α`, `α = (n-2)/2`. Since even spherical harmonics
are dense in even continuous functions, vanishing of all even harmonic
moments forces `η=0` (uniqueness of Riesz representation on `S^{n-1}`). Odd `l` have zero coefficients by parity. For
`n >= 3` (`α > 0`) and even `l = 2m`, the coefficient integral is

`I_{2m} = ∫_{-1}^{1} |t| C_{2m}^α(t) (1-t^2)^{α-1/2} dt`.

Using the Sturm–Liouville equation for `C_l^α` with weight
`w=(1-t^2)^{α-1/2}` and `p=(1-t^2)^{α+1/2}` gives, for `l >= 1`,

`I_l = -2 C_l^α(0) / [ l(l+2α) - (2α+1) ]`

and `I_0 = 2/(2α+1)`. For `l=2m` (`m >= 1`), the denominator factors as
`(2m-1)(2m+2α+1) > 0`, and
`C_{2m}^α(0) = (-1)^m (α)_m / m! != 0`. Thus every even spherical harmonic
is multiplied by a nonzero scalar. For `n=2` (`α=0`), the Fourier expansion
is `|cos θ| = 2/π + (4/π) Σ_{m>=1} (-1)^m cos(2mθ)/(1-4m^2)`, again with
all even harmonics nonzero. Hence `Cη=0` implies every even harmonic
coefficient of `η` vanishes; `η=0`. ∎

Consequently there is a unique rotation-invariant even measure `μ_0` with
`∫ |u·v| dμ_0 = 2|v|`. (Explicitly, `μ_0 = c_n σ_{n-1}` for a constant
`c_n > 0`; the lane works with the defining identity rather than its
normalizing constant.) Define

`ν := μ − μ_0`.

Then `ν` is an **odd** signed Radon measure on `S^{n-1}` with zero
barycentre. Note that (A1),(A2),(A5) alone do not force `ν=0`: any odd
zero-barycentre measure `ν` produces an odd term `∫ h_K dν` whose segment
values are `∫ max(0,u·v)dν = 0` (verified exactly in
`finite_checks.odd_zero_barycentre_segment_law_but_triangle_failure`). The
triangle bound is what will kill `ν`.

## 3. Step H3 — planar restrictions

Let `P=x_0+P_0` be any affine 2-plane in `R^n`, with direction plane `P_0`
through the origin. For compact convex `K ⊂ P`, writing `K-x_0 ⊂ P_0`,
`h_K(u)=u·x_0 + h_{K-x_0}^P(proj_{P_0}u)`; the affine offset `u·x_0`
integrates to zero against `ν` because `ν` has zero barycentre (A1), and the
remaining planar support function is `h_{K-x_0}^P` on `P_0`. Restricting `f` to
bodies in `P` inherits (A1),(A2),(A5),(TB) and HL (or A6). The planar F1–F6
theorem of `round17_foundations` therefore gives `f(K)=W_2^P(K)`.

The rotation-invariant measure `μ_0` also computes `W_2^P` on planar bodies
(its push-forward to `P` is rotationally invariant on `S^1`; the segment
identity (1) pins its first cosine coefficient, hence it is the planar
`W_2` measure). Therefore, for every planar convex `K ⊂ P` and every affine
2-plane `P`,

`∫ h_K(u) dν(u) = 0`.   (2)

Since `ν` is odd, only the odd part `h_K^o(u) := (h_K(u) − h_K(−u))/2` of a
support function contributes to (2). Conversely, every odd smooth
1-homogeneous function `g` on `P_0` can be realized as `h_K^o` for a compact
convex `K ⊂ P`: choose `C` large enough that `g+C|·|` is a support function,
and take `K` with support `g+C|·|`; the even term `C|·|` drops in `h_K^o`.
Thus, for every plane `P` and every odd continuous `φ` on the unit circle
`S^1_P`, with `g(v)=|v| φ(v/|v|)`:

`∫_{S^{n-1}} |proj_P u| φ(proj_P u / |proj_P u|) dν(u) = 0`,   (3)

where the integrand is `0` when `proj_P u=0`.

For `n=2`, `P=R^2`, `|proj_P u|=|u|=1`, and (3) directly says
`∫ φ(u) dν(u)=0` for all odd continuous `φ` on `S^1`; odd continuous
functions are dense in the odd subspace, so `ν=0` immediately. Hence assume
`n>=3` in Steps H4–H5.

## 4. Step H4 — hyperplane vector moments

Let `H = v^\perp` be any hyperplane through the origin in `R^n`, and let
`w ∈ H` be a unit vector. Take the plane `P = span(v,w)`. Let
`φ_ε` be an odd continuous test function on `S^1_P` approximating
`δ_w − δ_{−w}` (symmetric narrow bumps at `±w` with opposite signs). In the
limit `ε -> 0`, (3) gives

`∫_{S^{n-1} ∩ H} (u·w) dν(u) = 0`.   (4)

Indeed, on the hemisphere where `proj_P u` points along `w`, one has
`u·v=0`, `u·w>0`, and `|proj_P u|=u·w`; on the opposite hemisphere
`u·w<0`, `|proj_P u|=−u·w`, while the odd test function contributes the
opposite sign. Approximate identity (dominated convergence against the
finite measure `ν`) justifies the limit. Since (4) holds for every `w ∈ H`,
the vector moment vanishes:

`M(H) := ∫_{S^{n-1} ∩ H} u dν(u) = 0`  for every hyperplane `H` through `0`.   (5)

## 5. Step H5 — Funk injectivity kills `ν`

For each coordinate `i = 1,...,n`, define the finite signed measure
`ν_i` by `dν_i(u) = u_i dν(u)`. Because `ν` is odd and `u_i` is odd,
`ν_i` is **even**: `ν_i(−A) = ∫_{-A} u_i dν = ∫_A x_i dν = ν_i(A)`.

Equation (5) says exactly that the Funk transform of `ν_i` vanishes at every
unit normal `v`:

`(Fν_i)(v) = ∫_{S^{n-1} ∩ v^\perp} dν_i(u) = ∫_{S^{n-1} ∩ v^\perp} u_i dν(u) = 0`.

The spherical Funk transform `F` on `S^{n-1}` integrates over great
`(n−2)`-spheres. For a finite even signed measure `η`, integrating `Fη(v)`
against a spherical harmonic `Y_l(v)` and applying Fubini/Funk–Hecke gives
`λ_l ∫ Y_l dη`, where `λ_l` is proportional to `C_l^α(0)` (and vanishes for
odd `l` by antipodal symmetry); for even `l=2m`,
`C_{2m}^α(0)=(-1)^m(α)_m/m! != 0` (for `n=2` and unit `w ⊥ v`, `F(f)(v)=f(w)+f(-w)=2f(w)` on even functions). Since
even spherical harmonics are dense in even continuous functions, all even
moments of `η` vanish, so `η=0` by Riesz uniqueness. Hence `F` is injective on
even finite signed measures (for finite signed measures this follows by
taking the distributional Funk transform: `Fν_i=0` pointwise implies the
distribution `Fν_i` vanishes, and the classical even Radon/Funk inversion
(or its Fourier-spherical-harmonic multiplier) gives `ν_i=0`; equivalently,
the even spherical-harmonic moments `∫Y_l dν_i` vanish because the Funk
eigenvalue on even degree `l` is nonzero and the pairing with smooth `Y_l`
is legitimate in the distributional sense). Therefore `ν_i=0` for every `i`. Since `Σ_i u_i^2 = 1`
on `S^{n-1}`, at every point some `u_i != 0`, so `ν=0`. Thus `μ=μ_0` and

`f(K) = ∫ h_K dμ_0 = W_2(K)`

for every compact convex `K ⊂ R^n`. ∎

## 6. Exact finite certificates and explicit obstructions

`data/results.json` records 7 exact checks (0 failures, `Fraction` only):

1. Gegenbauer ODE and the closed-form cosine coefficients for
   `n=3,4,5,6`, `m=0,...,8` (36 rows): all even coefficients nonzero,
   denominators positive and factored as `(2m-1)(2m+2α+1)`.
2. Direct rational integration `∫_{-1}^1 |t| C_l^{1/2}(t) dt` for
   `n=3`, `m=0,...,8`, matching `I_l` exactly.
3. `n=2` Fourier coefficients for `m=1,...,20`: all nonzero.
4. All odd harmonics `l=1,3,5,7` have zero cosine coefficient (`n=2..6`).
5. Explicit odd zero-barycentre measure on `S^2`:
   `ν = 3(δ_{u_1}−δ_{−u_1}) + 4(δ_{u_2}−δ_{−u_2}) + 5(δ_{u_3}−δ_{−u_3})`
   with `u_1=(1,0,0)`, `u_2=(0,1,0)`, `u_3=(-3/5,-4/5,0)`. Its barycentre
   is `(0,0,0)`, so its segment functional vanishes on test directions, but
   for the triangle `conv{0,(1,0,0),(0,1,0)}` its support integral is `3 != 0`.
   This shows concretely why (A1),(A2),(A5) alone do not kill odd measures.
6. A delta odd pair `δ_{e_1}−δ_{−e_1}` has nonzero vector moment `2e_1`
   over `e_3^\perp`, illustrating the hyperplane moment (5).
7. All denominator `C_l(0)` checks pass across the 36-row table.

These finite checks are supporting certificates only; the all-`n` theorem is
the analytic proof above.

## 7. Scope, weakest hypotheses, and relation to tensor geometry

- **What is proved:** all-dimensional determination of abstract
  Minkowski-additive functionals satisfying segment law, universal planar
  triangle bound, and HL/A6.
- **What is not proved:** existence of a tensor spectral point or of the
  Euclidean flat-law price; bare A3 Hausdorff continuity sufficiency; any
  causal or computational realization. The all-dimensional theorem does not
  by itself solve the balanced/intrinsic geometric-price separation problem.
- **Weakest hypotheses known to this lane:** A1,A2,A5,TB+(HL); A6 suffices
  because it implies HL. The tetrahedral non-zonotope fact is preserved as an
  obstruction to the planar segment-decomposition proof, not as an
  obstruction to the theorem.
- **Source/novelty discipline:** the ingredients—support-function Riesz
  representation, spherical cosine/Funk transforms and nonzero even
  Gegenbauer coefficients—are classical convex geometry/integral geometry.
  This is a characterization of translation-invariant *Minkowski-additive*
  functionals (linear in support functions), not a new theory of continuous
  valuations/mixed volumes; the all-dimensional reduction and its exact
  hypotheses are the contribution, with no broad priority claim.
  (Schneider, *Convex Bodies*, 2nd ed. 2014; Goodey–Weil, J. Differential
  Geom. 35 (1992) 675–688, DOI `10.4310/jdg/1214448262`; Zhang, Trans. AMS
  1994, DOI `10.1090/s0002-9947-1994-1254193-9`; Quellmalz, *A
  generalization of the Funk–Radon transform*, TU Berlin preprint
  `https://page.math.tu-berlin.de/~quellm/paper/sphericalTransform.pdf`,
  accessed 2026-12-23, §4.2 Theorem 4.4 and intro p.1: the Funk–Radon
  transform has nullspace the odd functions / is injective on even continuous
  functions on `S^2`; our higher-dimensional statement follows from the same
  Funk–Hecke/eigenvalue argument). The
  all-dimensional Theorem and its exact odd-measure/Funk proof route are
  established here by combining these classical lemmas with the Round-17
  planar F1–F6 theorem; no priority claim beyond the recorded source audit is
  made.
