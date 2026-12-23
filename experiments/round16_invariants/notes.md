# Round-16 Stage-B lane B2: invariants (`round16_invariants`)

Owner `round16-invariants` (lane B2, main new-mathematics discovery lane) ·
round 16 · command `python3 -m experiments.round16_invariants.run_all` · test
command `python3 -m pytest -q tests/test_round16_invariants.py`.

All numeric evidence in this lane is **exact rational arithmetic**
(`fractions.Fraction`); no floating point, randomness, wall clock or sibling
imports are used. Bounded exact computations support the proofs and never
establish asymptotic/unbounded statements.

---

## 0. Summary of mathematical outcome

This lane attempted new invariants/theorems of tensor geometry and recorded
both positive results and rigorous obstructions.

1. **Classification theorem for Minkowski-additive geometric prices (Theorem
   A, proved).** On planar convex charts, a functional satisfying (A1)
   translation invariance, (A2) Minkowski additivity, (A5) the segment law
   `f([x,y])=|x-y|`, and either (A6) inclusion monotonicity (which implies the
   sup-norm Lipschitz condition (HL) on the support-function span and also A3
   Hausdorff continuity and A4 positive homogeneity) or explicit (HL)
   `|f(K)-f(L)| <= C ||h_K-h_L||_∞` is exactly
   `f(K) = ∫ h_K dμ` for a unique finite signed Radon measure `μ` on `S^1`
   with zero barycentre. Bare (A3) Hausdorff continuity alone is a proof gap
   for the Riesz extension, not a silently assumed hypothesis. The even part
   is forced to be the uniform measure `(1/2)dθ`, so `f = W_2 + L_ν` with `ν`
   odd and zero-barycentre. Conversely every finite signed Radon `μ` with zero
   barycentre and even part `μ_e=(1/2)dθ` satisfies A1,A2,A3,A4,A5 and (HL)
   with `C=|μ|(S^1)`; inclusion monotonicity (A6) holds iff `μ ≥ 0` (signed
   `μ_9=(1/2+9cos3θ)dθ` has `f_9(-T)=-12/25<0` and is not monotone).
2. **Refutation of the A3 open-question conjecture (Theorem B, refuted).**
   Adding Minkowski additivity to joint convexity + monotonicity + translation
   invariance + homogeneity + pair values does **not** force the normalized
   mean width `W_2`. The explicit positive-measure family
   `μ_ε = (1/2 + ε cos 3θ)dθ` (`0 < |ε| ≤ 1/2`) satisfies every one of those
   axioms, including Minkowski additivity and joint convexity, and differs from
   `W_2` by an exact rational amount (e.g. on the 3-4-5 triangle
   `W_2 = 6`, `∫h cos 3θ = 18/25`, so `f_{1/2} = 159/25`). The corrected
   minimal symmetry axiom is **central-reflection invariance (`K ↦ -K`) or
   rotation invariance**, which kills the odd modes and forces `f = W_2`
   (Corollary A2, proved, and valid even for signed measures).
3. **Fourier certificate of the even part (Theorem C, proved).** The even
   Fourier coefficients of `|cos θ|` are all nonzero rationals:
   `I_{2k} = (-1)^{k-1} 2/(4k²-1)` for `k ≥ 1` (`I_0 = 2`), while odd
   coefficients `I_n = 0` for odd `n ≥ 3` and `I_1 = π/2 ≠ 0`; the
   zero-barycentre condition `∫u dμ = 0` (not `|cos|`) removes the first odd
   harmonic, and hence the cosine transform is injective on finite even
   signed measures and the segment law pins the even part to `(1/2)dθ`.
   (Audit correction R09: the original claim wrote `I_n=0` for all odd `n`,
   which is false at `n=1`; the even-part proof and Theorem A are unaffected
   because zero barycentre supplies the `n=1` condition independently.)
4. **Restriction-preorder obstructions from cut spectra (Theorem D and Lemma
   E, proved).** Party-cut flattening ranks are not complete for exact
   restriction (W-state vs GHZ, profiles `(2,2,2)`); even full party-cut
   spectra and entropies are not complete (`Δ_4` vs the `M_2` triangle, both
   flat `1/4`, local entropies `(2,2,2)` bits, yet `M_2` is not a restriction
   of `Δ_4`). The proof uses self-contained exact rank lower bounds from the
   party-slice space: `rank(W) ≥ 3` (slice determinant `−λ_0²`), and
   `rank(M_2) ≥ 5` (every slice is `diag(Λ,Λ)`, so no rank-one slice exists).
   Consequently no restriction-monotone function of the party-cut rank tuple
   or party-cut spectrum can be a complete invariant of the restriction
   preorder.
5. **Sharp triple-bound theorem (former Conjecture F, now proved for the
   abstract Minkowski-additive price class).** Under (A1),(A2),(A5) and the
   universal triangle bound `f({a,b,c}) ≤ half-perimeter = W_2({a,b,c})` for
   all triples and placements, the Round-17 foundations proof F1-F6 forces
   `f = W_2` on all triangles and convex polygons (and on all compact convex
   bodies when A3 or A6 is added). The Round-16 finite odd-harmonic checks
   (`(C_m,S_m)≠(0,0)` for `m = 3,5,7,9,11` on the 3-4-5 triangle) are retained
   as independent supporting evidence only. This is an abstract
   convex-geometry characterization; it does not construct a genuine tensor
   spectral point or verify the source preprint flat law (see §6), and the
   higher-dimensional `n≥3` case remains open/conditional (the tetrahedron
   difference body is not a zonotope).

No unverified preprint theorem is used as a premise. Connections to the OpenAI
Euclidean flat law (Theorem 5.3 of the revision, a preprint result) are
explicitly conditional and discussed in §6.

---

## 1. Definitions and conventions

### 1.1 Planar configurations, support functions, mean width

Let `K ⊂ R²` be a nonempty compact convex set. Its **support function** is
`h_K(u) = max_{x∈K} u·x` for `u ∈ S¹`. We identify `u(θ)=(cosθ,sinθ)` and
write `h_K(θ)`.

The **normalized mean width** (the planar Euclidean shared-label price) is

```
W_2(K) = (1/2) ∫_0^{2π} h_K(θ) dθ = (1/2) perimeter(K)
```

(the Cauchy projection formula; a singleton has `W_2=0`, a segment `[x,y]` has
`W_2=|x-y|`, a planar triple has half its perimeter). All identities below are
exact algebra/analysis over `R`; when a finite polygon is evaluated, we use
`Fraction` arithmetic and require all edge lengths rational so outward unit
normals are rational vectors and every trigonometric integral is a rational
number.

### 1.2 Axioms examined

For a functional `f` on nonempty compact convex subsets of `R²`:

- **(A1) Translation invariance:** `f(K+t) = f(K)` for all `t ∈ R²`.
- **(A2) Minkowski additivity:** `f(K+L) = f(K) + f(L)`.
- **(A3) Continuity** in Hausdorff distance (equivalently in sup-norm of
  support functions).
- **(A4) Positive homogeneity:** `f(λK) = λ f(K)` for `λ ≥ 0`.
- **(A5) Segment law:** `f([x,y]) = |x-y|`.
- **(A6) Inclusion monotonicity:** `K ⊆ L ⇒ f(K) ≤ f(L)`.
- **(A7) Joint convexity:** for site coordinates `x_i(λ) = λ a_i + (1−λ)b_i`,
  `f(conv{x(λ)}) ≤ λ f(conv{a}) + (1−λ) f(conv{b})`.
- **(A8) Central-reflection invariance:** `f(−K) = f(K)`.

A finite Euclidean chart is the convex hull of a finite site set; `h_K` and
therefore all functionals below depend only on `conv(S)`.

Status labels used here: **proved** (self-contained algebraic/analytic proof
plus exact computational checks where finite), **independently reproduced**
(re-derived classical input), **numerically supported** (not used),
**conjectural**, **refuted** (explicit counterexample/obstruction).
"proved" local finite checks are supporting certificates; unbounded analytic
statements are proved in the text.

---

## 2. Theorem A: classification of Minkowski-additive geometric prices

### Theorem A (Classification)

Let `f` be a real-valued functional on nonempty compact convex subsets of `R²`
satisfying (A1) translation invariance, (A2) Minkowski additivity, (A5) the
segment law `f([x,y])=|x-y|`, and **either** (A6) inclusion monotonicity
[which implies the sup-norm Lipschitz condition (HL)
`|f(K)−f(L)| ≤ f(B) ||h_K−h_L||_∞` on the support-function span for any
compact convex `B` such as the unit disk, and also implies (A3) Hausdorff
continuity and (A4) real positive homogeneity, as proved in Step 1] **or**
the explicit condition (HL): there exists `C < ∞` with
`|f(K)−f(L)| ≤ C ||h_K−h_L||_∞` for all compact convex `K,L`.
Bare Hausdorff continuity (A3) alone is **not** shown by this proof to bound
the linear functional on the support-function span: the cone of support
functions has empty sup-norm interior (witness `h_n = 2 + (1/n²)cos(nt)`, whose
curvature `g''+g+C = 2 + (1/n²)(1−n²)cos(nt)` is at least `1+1/n²>0`, so `h_n`
is a support function, while `||h_n − 2||_∞ = 1/n² → 0`); hence (A3) alone is a
proof gap for the Riesz extension, not a silently assumed hypothesis.
Then there exists a unique finite signed Radon measure `μ` on `S¹` with zero
barycentre `∫ u dμ(u) = 0` such that

```
f(K) = ∫_{S¹} h_K(u) dμ(u)     for every compact convex K.
```

Conversely every **finite signed** Radon measure `μ` with zero barycentre and
even part `μ_e=(1/2)dθ` (equivalently `μ=(1/2)dθ+ν` with `ν` odd
zero-barycentre) defines `f(K)=∫h_K dμ` satisfying (A1),(A2),(A5) and (HL)
with `C=|μ|(S¹)`; it satisfies (A3) Hausdorff continuity and (A4) positive
homogeneity automatically, and it satisfies (A6) inclusion monotonicity **if
and only if** `μ ≥ 0`. A signed `μ` with `μ_e=(1/2)dθ` but `μ` not `≥0`
satisfies A1,A2,A3,A4,A5,(HL) but **not** A6: for example
`μ_9=(1/2+9cos3θ)dθ` has density `−17/2<0` at `cos3θ=−1`, zero barycentre and
the segment law, yet on the 3-4-5 triangle `W_2=6`, `C_3=18/25`, so
`f_9(T)=312/25` while `f_9(−T)=−12/25<0` and `{0}⊆−T` has `f_9({0})=0`, a
monotonicity failure (`results.json`
`classification_hypotheses_audit.mu_9_counterexample`). Zero barycentre alone
is insufficient: `mu=cos(3theta)dtheta` has zero barycentre but
`f(segment)=0 != length` (segment `(0,0)-(3,4)` has length 5), since
`h_segment` is even up to the linear midpoint term; this audit counterexample
is preserved as a scope qualification, not a refutation of the forward
classification.
Moreover:

1. The even part `μ_e = (μ + μ̃)/2` (where `μ̃` is the pushforward under
   `u ↦ −u`) equals `(1/2)dθ`, so `f = W_2 + L_ν` with `ν = μ_o = μ − μ_e`
   odd and zero-barycentre (`∫u dν = 0`), and `L_ν(K) = ∫ h_K dν`.
2. `f` is inclusion-monotone (A6) iff `μ ≥ 0`; if `μ ≥ 0` then `f` is also
   jointly convex in the site coordinates (A7), and `f ≥ 0`.
3. Without monotonicity, (A6) may fail; the signed family is genuinely larger
   (§3.3).

### Proof

**Step 1 (additivity/homogeneity/monotonicity imply continuity and
homogeneity).** Suppose (A6) holds. The support functions satisfy
`h_{K+L} = h_K + h_L`, `h_{λK} = λ h_K`, and for compact convex sets
`d_H(K,L) = ||h_K − h_L||_∞`. Also `f({p})=0`: translation invariance reduces
to `f({0})`, and `f({0})=f({0}+{0})=2f({0})`. Monotonicity gives `f(K) ≥ 0`
for every `K` (translate a point `p∈K` to `0`, `{0}⊆K`).
Additivity gives `f(nK)=n f(K)` for integers `n`, hence
`f((p/q')K) = (p/q') f(K)` for rationals. Translate `K` to contain `0` (by
(A1)); then for rationals `0 ≤ q ≤ ε ≤ q'` we have `qK ⊆ εK ⊆ q'K`, so
monotonicity sandwiches `f(εK)` between `q f(K)` and `q' f(K)`; letting
`q,q'→ε` gives real positive homogeneity `f(εK)=ε f(K)` (and hence continuity
of `ε ↦ f(εK)`). If `d_H(K,L) ≤ δ`, then
`K ⊆ L + δB` and `L ⊆ K + δB` (unit disk `B`), so
`f(K) ≤ f(L+δB) = f(L) + δ f(B)`; symmetrically, hence
`|f(K) − f(L)| ≤ f(B) d_H(K,L)`. So `f` is Hausdorff continuous and (by
rational approximation) positively homogeneous for all real `λ ≥ 0`. (If
(A3)/(A4) are assumed directly, this step is redundant.)

**Step 2 (linear functional on support functions).** Put `φ(h_K)=f(K)`. It is
well defined (`h_K` determines `K`), additive on the cone of support
functions, monotone under pointwise order and bounded by `f(B)||·||_∞`.
Extend to the linear span by `φ(h₁−h₂)=φ(h₁)−φ(h₂)`; monotonicity makes it
well-defined and bounded. The span is dense in `C(S¹)`: for any smooth
`g: S¹→R` and large `C ≥ 0`, the degree-one homogeneous extension
`x ↦ |x|(g(x/|x|)+C)` is convex because its spherical curvature `g''+g+C` is
nonnegative for `C` large, so `g+C = h_{K_g}` is a support function and
`g = (g+C) − h_{CB}`; smooth functions are dense in `C(S¹)`. Hence `φ` extends
uniquely to a continuous linear functional on `C(S¹)`, and by the Riesz
representation theorem there is a unique signed Radon measure `μ` on `S¹`
with `φ(g)=∫g dμ`.

**Step 3 (translation invariance).** `h_{K+t} = h_K + u·t` gives
`∫ u·t dμ(u)=0` for all `t`, hence `∫ u dμ(u)=0`.

**Step 4 (segment law pins the even part).** For the segment `[0,v]` with
`v = |v|(cosφ,sinφ)`,

```
h_{[0,v]}(θ) = max(0, v·u(θ)) = (v·u(θ))/2 + (|v|/2) |cos(θ−φ)|,
```

and `∫ (v·u(θ)) dμ = v·∫u dμ = 0` by Step 3. Thus (A5) gives

```
(|v|/2) · ∫ |cos(θ−φ)| dμ(θ) = |v|,   i.e.   ∫ |cos(θ−φ)| dμ(θ) = 2  ∀φ.
```

The kernel `|cos|` is even, so only `μ_e` contributes:
`∫|cos(θ−φ)|dμ_e(θ)=2`. Write `μ_e` by its Fourier series; the Fourier
coefficients of `|cos|` on a period are proportional to
`I_n = ∫_{-π/2}^{π/2} cos t cos(n t) dt`, with

```
I_0 = 2,   I_{2k} = (-1)^{k-1} · 2/(4k²−1)  (k ≥ 1),   I_{2k+1} = 0.
```

All positive even coefficients are nonzero. The convolution identity forces
every nonzero even Fourier coefficient of `μ_e` to vanish; the odd ones vanish
by evenness. Trigonometric polynomials are dense in `C(S¹)`, so `μ_e` is a
multiple of the uniform measure `c dθ`; evaluating the integral gives
`c ∫_0^{2π}|cos(θ−φ)|dθ = c·4 = 2`, so `c = 1/2`. Hence
`μ_e = (1/2)dθ` and `W_2(K) = ∫h_K d(1/2)dθ = (1/2)∫h_K dθ`. This proves (1).

**Step 5 (monotonicity ⇔ positivity).** If `μ ≥ 0`, then `K⊆L` gives
`h_K ≤ h_L` pointwise and `f(K) ≤ f(L)`. Conversely if `f` is monotone and
`g ≥ 0` is smooth, write `g = h_{K_g} − h_{B_C}` as in Step 2 with
`h_{K_g} ≥ h_{B_C}`; monotonicity gives `∫g dμ ≥ 0`; taking nonnegative smooth
`g → 1_E` for Borel `E` (or using the standard monotone-class argument) gives
`μ ≥ 0`. Joint convexity: `h_{λK+(1−λ)L} = λh_K+(1−λ)h_L`; for site
coordinatewise mixing `h_{S(λ)}(u) = max_i u·(λ a_i+(1−λ)b_i) ≤ λ h_S(u) +
(1−λ)h_T(u)` pointwise, and integrating against `μ ≥ 0` gives
`f(S(λ)) ≤ λ f(S)+(1−λ)f(T)`. ∎

### Corollary A2 (symmetry pins `W_2`)

Within the class of Theorem A, the following are equivalent:
(a) `f(−K)=f(K)` for all `K` (central reflection / rotation by `π`);
(b) `μ` is even;
(c) `ν=0` and `f=W_2`. All-rotation invariance is likewise equivalent to
`f=W_2` (a rotation-invariant measure is constant multiple of `dθ`, and (A5)
fixes the constant). The implication `(a)⇒(c)` holds even for signed `μ`
(without monotonicity), because `(A5)` already pins `μ_e` and evenness removes
`μ_o`.

**Proof.** `h_{−K}(u)=h_K(−u)`, so `f(−K)=∫h_K(−u)dμ(u)=∫h_K dμ̃`; `f` and
the measure `μ̃` define the same functional on the dense span, so `μ=μ̃`.
Conversely `μ` even makes `f(−K)=f(K)`. Then `μ_o=0`. ∎

### Exact computational certificate (Section exact_evidence in results.json)

`core.py` implements exact sector integration of `h_K` against `cos(mθ)` and
`sin(mθ)` on Pythagorean convex polygons (rational edge lengths ⇒ rational
unit outward normals ⇒ rational trigonometric values). Checks (all exact
`Fraction`, 0 mismatches):

- `∫_0^{2π} h_K dθ = 2W_2`: triangle `12=2·6`, rectangle `14=2·7`.
- Odd Fourier data on the 3-4-5 triangle `T=conv{(0,0),(3,0),(0,4)}`:
  `C_3=18/25`, `S_3=−24/25`, `C_5=234/625`, `S_5=88/625`; nonzero.
- Translation invariance of odd modes: `C_3(K+t)=C_3(K)` for `t=(2,−3)`.
- Homogeneity: `C_3((3/2)K) = (3/2) C_3(K)`.
- Minkowski additivity: for `K+L` of Pythagorean polygons `W_2(K+L)=W_2(K)+W_2(L)`
  and `C_m(K+L)=C_m(K)+C_m(L)` (`m=3,5`); nontrivial pair
  `K=T`, `L=R_{3/5,4/5}T` (both components nonzero): `C_3` sum `48/125`,
  `S_3` sum `24/125`.
- Segment law: for `[0,(3,4)]`, `C_3=C_5=S_3=0`, `W_2=5`.
- Rotation covariance: `(C_m(R_αK), S_m(R_αK))` transforms by rotation `mα`
  (`α` with `(cos,sin)=(3/5,4/5)`, `cos3α=−117/125`, `sin3α=44/125`;
  `C_3` rotates to `−42/125`, `S_3` to `144/125`).
- Central reflection flips odd modes (`C_3(−T)=−18/25`) while `W_2` is
  translation-, rotation- and reflection-invariant.

These are supporting finite certificates for the exact algebraic identities
used in the proof; the representation/uniqueness statement itself is analytic.

---

## 3. Theorem B: refutation of the A3 open-question conjecture

A3 (`experiments/round16_euclidean_chart/notes.md`, §9 open question 1)
conjectured that adding Minkowski additivity `W(K+L)=W(K)+W(L)` to joint
convexity, monotonicity, translation invariance, homogeneity and pair values
might force `W`. Theorem A shows this conjecture is false and identifies the
complete freedom.

### Theorem B (refuted conjecture; explicit infinite-dimensional family)

For every real `ε` with `|ε| ≤ 1/2`, put `μ_ε = (1/2 + ε cos 3θ) dθ`. Then
`μ_ε ≥ 0` (density bounded below by `1/2−|ε| ≥ 0`), `∫ u dμ_ε = 0`, and

```
f_ε(K) = ∫ h_K dμ_ε = W_2(K) + ε ∫ h_K cos(3θ) dθ
```

satisfies (A1) translation invariance, (A2) Minkowski additivity,
(A4) positive homogeneity, (A6) inclusion monotonicity, (A7) joint convexity in
site coordinates and (A5) the segment law. For every `ε ≠ 0`, `f_ε ≠ W_2`;
on the rational 3-4-5 triangle `T = conv{(0,0),(3,0),(0,4)}`:

```
W_2(T) = 6,   ∫ h_T cos(3θ)dθ = 18/25,   f_{1/2}(T) = 159/25 ≠ 6.
```

Moreover `f_ε` is not invariant under central reflection (`f_ε(−T)=141/25` at
`ε=1/2`), consistent with Corollary A2.

**Proof.** Positivity of the density gives `μ_ε ≥ 0`; the zero-barycentre
identity `∫ (cosθ,sinθ) cos(3θ)dθ = 0` gives (A1) via Step 3; (A2), (A4),
(A6), (A7) follow from Theorem A(2) and positivity; (A5) holds exactly because
the segment support function has zero projection onto every odd harmonic
(`∫ max(0,cosθ) cos(3θ)dθ = 0`, verified in §2 and exact in `core.py`). The
value on `T` is the exact rational Fourier integral computed by sector
decomposition. ∎

**Why monotonicity does not kill `ν`.** Positivity of `μ = (1/2)dθ + ν` is an
inequality on the *measure*, not on its Fourier modes; an odd dominated
perturbation (`|ν| ≤ (1/2)dθ`) preserves positivity because the uniform even
part makes the density nonnegative. Thus the obstruction is not the existence
of negative values of `L_ν` alone; `f_ε` is a genuine monotone price.

**Contrast with A3's earlier witnesses.** A3's diameter and Steiner-gauge
witnesses were not Minkowski additive; Theorem B gives counterexamples that
satisfy the stronger A3 axiom list *plus* Minkowski additivity, joint
convexity and segment law. This strengthens the obstruction and corrects the
open question: the missing axiom is a symmetry (reflection/rotation), not
additivity.

### 3.3 Signed freedom without monotonicity

Without `μ ≥ 0`, Theorem A leaves an infinite-dimensional linear family: any
odd zero-barycentre signed Radon measure `ν` gives
`f_ν(K)=W_2(K)+∫h_K dν`. Example: the antisymmetric atomic measure
`ν = Σ_{v∈{(1,0),(0,1),(−1,−1)}} (δ_v − δ_{−v})` has `Σ v = 0` (so zero
barycentre), gives `F_ν(segment)=0` (so segment law), is translation invariant
and Minkowski additive, but is not monotone: on `T` it takes value `3`, on
`−T` value `−3`, and the segment `[−T_0,−T_1]` inside `−T` has value `0 > −3`
(exact witness in `results.json`). This shows the positivity/monotonicity
hypothesis is essential for the convex family, and even then does not remove
the odd freedom (Theorem B). ∎

**Converse caveat and `μ_9` witness.** A signed `μ` with the correct even part
`(1/2)dθ` already satisfies A1,A2,A3,A4,A5 and (HL), but not necessarily A6.
The exact witness `μ_9=(1/2+9cos3θ)dθ` has density `−17/2<0` at `cos3θ=−1`,
zero barycentre, the segment law, and `f_9(T)=312/25`, `f_9(−T)=−12/25<0` on
the 3-4-5 triangle; since `{0}⊆−T` has `f_9({0})=0`, monotonicity fails
(`results.json` `classification_hypotheses_audit`).

---

## 4. Theorem C: Fourier certificate for the even part

For `I_n = ∫_{-π/2}^{π/2} cos t cos(nt) dt`:

```
I_0 = 2,   I_{2k} = (-1)^{k-1} · 2/(4k²-1),   I_1 = π/2,   I_{2k+1} = 0 (k ≥ 1).
```

Proof: `cos t cos(nt) = (cos((n+1)t)+cos((n−1)t))/2`; the antiderivative is
`sin((n+1)t)/(2(n+1)) + sin((n−1)t)/(2(n−1))`; evaluating at `±π/2` uses
`sin(mπ/2) ∈ {0,±1}` depending on `m mod 4`, giving the closed form for even
`n`, `I_1 = ∫ cos² = π/2` at `n=1`, and `0` for odd `n ≥ 3` (`n=0` directly
gives 2). In particular every even positive harmonic coefficient is nonzero,
which is the injectivity statement used in Step 4; the `n=1` zero is supplied
by the zero-barycentre hypothesis, not by `|cos|`. `results.json:
fourier_abs_cos` records exact rows for `n ≤ 16` (`all_positive_even_nonzero=true`,
`all_odd_zero=false`, `odd_ge_3_zero=true`, row `n=1` symbolic `pi/2`).

*Proof detail for injectivity*: if an even finite signed measure `η` has
`∫|cos(θ−φ)|dη(θ)=0` for all `φ`, then its Fourier coefficients satisfy
`c_n η̂(−n)=0` for every `n`, where `c_{2k} = I_{2k}/(2π) ≠ 0`; hence every
Fourier coefficient of `η` vanishes, so `η=0` by density of trigonometric
polynomials. Applying this to `η=μ_e−(1/2)dθ` gives Step 4.

---

## 5. Restriction-preorder obstructions and slice-rank lower bounds

### 5.1 Setup and basic monotonicity facts

For a `k`-party tensor `T` over a field, the **restriction preorder** is
`S ≤ T` iff `S = (⊗_j A_j) T` for local linear maps `A_j`. The following are
restriction-monotone: tensor rank `R`, flattening rank across any partition,
exact subrank `Q`, and every spectral point. Proof of `R(S) ≤ R(T)`: if
`T = Σ_{i=1}^r ⊗_j v_{j,i}` then `S = Σ_i ⊗_j A_j v_{j,i}`, a sum of `r`
rank-≤1 terms.

### Theorem D (rank-profile rigidity and party-cut obstructions)

**(i) Rigidity.** For a `k`-party tensor `T` over a field and integer `r ≥ 1`,
the following are equivalent:
(a) `T` is restriction-equivalent to the diagonal tensor `Δ_r` (both
`T ≤ Δ_r` and `Δ_r ≤ T`);
(b) `R(T)=Q(T)=r`;
(c) `R(T)=r` and every party-cut flattening rank of `T` equals `r`.

*Proof.* (a)⇒(b): `R(Δ_r)=Q(Δ_r)=r` and both are restriction-monotone.
(b)⇒(c): `T ≤ Δ_r` gives `R(T) ≤ r`; `Δ_r ≤ T` gives, for every party `j`,
`r_j(T) ≥ r_j(Δ_r) = r` by monotonicity of flattening rank; and
`r_j(T) ≤ R(T) = r` because the flattening of a sum of `r` rank-1 terms has
rank at most `r`. (c)⇒(a): `T ≤ Δ_r` from `R(T)=r`. Take a rank-`r`
decomposition `T = Σ_{i=1}^r ⊗_j u_{j,i}`. For each party `j`, the flattening
across party `j` has rank `r_j(T)=r`, while its row space is contained in
`span{u_{j,i}}`, whose dimension is at most `r`; hence `{u_{j,i}}` is a basis.
Choose `A_j` with `A_j u_{j,i} = e_i`; then `(⊗_j A_j)T = Σ_i ⊗_j e_i = Δ_r`.
∎

**(ii) Pair-cut rank profiles are incomplete.** Let `W` be the 3-qubit
W-state and `GHZ=Δ_2`. Both have party-cut flattening ranks `(2,2,2)` (and
local ranks 2), but `R(W)=3 > 2=R(GHZ)`, hence `W ≰ GHZ` by monotonicity of
rank. Therefore no restriction-monotone function of the party-cut rank tuple
can be a complete invariant of the restriction preorder: such a function
assigns the same value to `W` and `GHZ` and cannot distinguish that
`W ≰ GHZ`. (The party-cut Gram diagonal is `(2,1)` for `W` and `(1,1)` for
`GHZ`, so this pair does *not* obstruct invariants that use the full cut
spectrum; the next witness does.)

**(iii) Even full party-cut spectra and entropies are incomplete.** Let `Δ_4`
be the rank-4 diagonal (`r=4`) and let `M_2` be the `2×2` matrix multiplication
tensor regrouped as the triangle with parties `A=(i,j)`, `B=(j,k)`, `C=(k,i)`
(local dimension 4 each). Exact computation over `Q`:

| tensor | party-cut ranks | Gram matrix per cut | normalized cut spectrum | local entropy |
|---|---|---|---|---|
| `Δ_4` | `(4,4,4)` | `I_4` | flat `1/4` | `2` bits |
| `M_2` | `(4,4,4)` | `2 I_4` | flat `1/4` | `2` bits |

By Lemma E(b) below, `R(M_2) ≥ 5 > 4 = R(Δ_4)`, so `M_2 ≰ Δ_4`. Since the
party-cut spectra/ranks/entropies are identical, any function of that party-cut
data assigns equal values and cannot detect the non-restriction. Hence **no
restriction-monotone function of the party-cut spectrum (or ranks, or local
entropies) is complete for the restriction preorder**. This is a rigorous
no-go for the natural programme of reconstructing/computing restriction from
party-cut spectral data. ∎

### Lemma E (slice-space rank lower bounds)

For a 3-party tensor `T ∈ A⊗B⊗C`, the **slice space** is
`S_A(T) = {(α⊗Id⊗Id)T : α∈A*}`; its dimension equals the party-`A` flattening
rank `r_A(T)`.

**Lemma.** If `R(T) ≤ r_A(T)`, then `S_A(T)` is spanned by `r_A(T)` rank-one
matrices that lie in `S_A(T)`. Consequently, if the rank-one elements of
`S_A(T)` do not span `S_A(T)`, then `R(T) > r_A(T)`.

*Proof.* If `T = Σ_{i=1}^s u_i⊗v_i⊗w_i` with `s=R(T)`, then
`S_A(T) ⊆ span{v_i⊗w_i}`, so `dim S_A(T) ≤ s`. If `s ≤ r_A(T)=dim S_A(T)`,
then `s=r_A(T)`, the `v_i⊗w_i` form a basis of `S_A(T)`, and each lies in
`S_A(T)`; each has rank ≤ 1, and rank 0 is impossible for a basis vector of
nonzero terms (or after dropping zero terms). ∎

**Applications (exact certificates).**

1. **`R(W)=3`.** Party-`A` slices of `W = |100>+|010>+|001>` are
   `S_0 = [[0,1],[1,0]]`, `S_1=[[1,0],[0,0]]` (in the ordering fixed in
   `core.py`), so `M(λ)=λ_1 S_1?` general slice has `2×2` matrix
   `[[λ_1,λ_0],[λ_0,0]]`, determinant `−λ_0²`. The rank-one locus is the
   single line `λ_0=0`; it does not span the 2-dimensional space `S_A(W)`.
   Since `r_A(W)=2`, Lemma gives `R(W) ≥ 3`; the explicit 3-term expansion
   gives `R(W)=3`.
2. **`R(M_2) ≥ 5`.** In the grouping `A=(i,j)`, `B=(j,k)`, `C=(k,i)`, every
   party-`A` slice is, after grouping `B`-rows by `k` and `C`-columns by `k`,
   block diagonal with two identical `2×2` blocks: `M(λ)=diag(Λ,Λ)` where
   `Λ_{j,i}=λ_{ij}` (exact basis checks in `results.json`). Hence every slice
   has even rank in `{0,2,4}`; `S_A(M_2)` contains no rank-one matrix at all
   while `dim S_A(M_2)=4`. Lemma gives `R(M_2) ≥ 5` (the classical exact value
   is 7, Strassen 1969 upper / Winograd 1971 lower, cited only for context).

The exact `Fraction` computations in `core.py` verify the slice matrices,
the determinant quadratic form `−λ_0²` and its discriminant, and the
`diag(Λ,Λ)` block structure for all four basis slices of `M_2`; the rank
lower bounds are then exact algebraic consequences.

### 5.2 What this obstruction does and does not say

- It does not claim the party-cut spectrum is a poor *heuristic*; it proves it
  is not a **complete** restriction invariant and cannot be the sole input of
  a complete monotone invariant.
- It is consistent with the asymptotic-spectrum picture: `M_2` vs `Δ_4` may
  still be separated asymptotically only if `ω > 2` (equivalent to
  `R_asy(M_2)>4`; see `sources/round16_findings.md` F7/F9 and the
  `2` vs `ω` parameterization). We do **not** assume `ω>2`; the exact
  obstruction here only uses the exact rank lower bound `R(M_2) ≥ 5` and
  exact non-restriction `M_2 ≰ Δ_4`.
- The rank-profile rigidity theorem (i) identifies exactly when party-cut
  ranks *are* complete: when the common value equals the tensor rank (then
  the tensor is restriction-equivalent to `Δ_r`). The two obstruction
  witnesses are precisely the cases where rank exceeds the party-cut ranks.

---

## 6. Relation to the Stage-A/preprint geometric price theory

- The OpenAI Euclidean paper (revision Dec 10 2026, Theorem 5.3/flat law;
  see `experiments/round16_tensor_foundations/notes.md` and
  `sources/round16_findings.md`) asserts that in a spectral space containing
  an isometric Euclidean flat, the shared-label price is `δ(V)=W(V)`. That
  theorem is a **preprint result** (not independently verified; Lean only
  covers a finite-dimensional convex CAT(0) chart with extra hypotheses).
- Our Theorem A is independent of that preprint: it classifies functionals
  satisfying the abstract price axioms on Euclidean charts. It shows that
  if one attempts to *axiomatize* the flat law by the price axioms
  (translation invariance, wire/segment law, Minkowski additivity,
  monotonicity), the conclusion `δ=W_2` does not follow (Theorem B); a
  symmetry condition such as central-reflection or rotation invariance is
  needed (Corollary A2). Thus any proof of the flat law must use additional
  structure beyond these axioms (in the preprint: spectral-space compatibility,
  concentration and the crossing/extension machinery).
- Conversely, the preprint's constructed Euclidean price does satisfy
  `H(Δ_S(q))=W(S)\log_2 q` (Theorem 1.1); our convex-geometry classification
  is the exact algebraic shadow of that statement on shared labels and its
  sharpness boundary. No causal/nearest-neighbour realization or protocol is
  claimed: these are static prices.

---

## 7. Former Conjecture F (now proved) and open problems

### Theorem F (triple bound excludes odd modes; proved in the abstract price class)

Let `f` satisfy (A1) translation invariance, (A2) Minkowski additivity, (A5)
the segment law, and the universal triangle bound

```
f(conv{a,b,c}) ≤ (|a−b|+|b−c|+|c−a|)/2 = W_2(conv{a,b,c})
```

for every planar triple and every placement. Then `f(T)=W_2(T)` for every
planar triangle `T` and `f(P)=W_2(P)` for every convex polygon `P`. For all
nonempty compact convex planar bodies add either (A3) Hausdorff continuity or
(A6) inclusion monotonicity (which implies Hausdorff Lipschitz continuity);
then `f=W_2` on all compact convex bodies. Status: **proved** for this abstract
Minkowski-additive price class by the Round-17 foundations proof F1-F6
(`experiments/round17_foundations/data/results.json`, `conjecture_F.steps`).

**Proof steps F1-F6 (Round-17 foundations).**

- **F1 (difference-body segment sum).** For `T=conv{p0,p1,p2}` and
  `u=p1−p0`, `v=p2−p0`, the support-function identity
  `h_Z(w)=max(0,u·w)+max(0,v·w)+max(0,(v−u)·w)=width_T(w)+v·w` gives
  `Z=[0,u]+[0,v]+[0,v−u]=(T−T)+v` exactly, so
  `f(Z)=f(T−T)=f(T)+f(−T)`.
- **F2 (perimeter value).** A2 and A5 give
  `f(T)+f(−T)=f(T−T)=|u|+|v|+|v−u|=perimeter(T)` (for degenerate collinear
  triangles this is twice the diameter, i.e. the Cauchy perimeter of the
  segment).
- **F3 (triangle bound equality).** The two universal bounds
  `f(T)≤perimeter(T)/2` and `f(−T)≤perimeter(T)/2` sum to `perimeter(T)`, which
  equals `f(T)+f(−T)`; hence both are equalities and
  `f(T)=f(−T)=perimeter(T)/2=W_2(T)` for every planar triangle.
- **F4 (convex-union valuation).** If `K,D` are nonempty compact convex with
  `K∪D` convex, `A=conv(K∪D)=K∪D` and `B=K∩D`, then `A+B=K+D`
  (and `h_A+h_B=h_K+h_D`, equivalently `h_A=max(h_K,h_D)`,
  `h_B=min(h_K,h_D)`).
- **F5 (triangulation induction).** Fan-triangulating a convex polygon and
  applying F4 cancels internal diagonals once, leaving
  `f(P)=(1/2)perimeter(P)=W_2(P)` for every convex polygon.
- **F6 (Hausdorff extension).** Under A6, monotonicity gives
  `|f(K)−f(L)|≤f(B)d_H(K,L)`; alternatively A3 is assumed. Inscribed polygons
  approximate any compact convex `K` in Hausdorff distance, and `W_2` is
  continuous, so `f=W_2` on all nonempty compact convex planar bodies.

**Retained Round-16 evidence (supporting only).** The original finite
odd-harmonic computation remains valid independent evidence: on the rational
3-4-5 triangle `(C_m,S_m)≠(0,0)` for `m=3,5,7,9,11`, and every nonzero
Fourier-3 mode (`μ_ε=(1/2+ε cos3θ)dθ`, `ε≠0`) violates the triangle bound in
some orientation (`C_3=18/25` identity, `−18/25` reflected). The earlier
rotation-average/Fourier route to nonvanishing of all odd triangle harmonics
is no longer required for the theorem but is preserved as supporting analysis.

**Scope separation (important).** F1-F6 prove an abstract convex-geometry
characterization of Minkowski-additive prices with the universal triangle
bound. They do **not** construct a genuine tensor spectral point, do not
verify the source preprint or Euclidean flat law, and make no
causal/nearest-neighbour realization claim. Whether a genuine spectral-space
price realizes `W_2` or the source flat law remains conditional/unverified.

**Higher-dimensional obstruction.** The planar proof does not extend
automatically to `n≥3`: the difference body `T−T` of a tetrahedron is a
cuboctahedron with a non-centrally-symmetric triangular exposed face, hence is
not a zonotope, so the planar 3-segment identity F1 has no 3D analogue. What is
proved is the planar-subspace restriction `f=half_perimeter_P` on every affine
2-plane `P` inside `R^n`; classification on genuinely 3D bodies remains
open/conditional on an additional spherical cosine/Radon injectivity and
density lemma.

**Why this matters.** The theorem characterizes `W_2` purely from the universal
triangle-extraction bound (the 3-AP-free wire extraction of the Euclidean
paper §5.1, itself a source/cited input), without the full flat-law machinery,
and shows the odd Fourier freedom of Theorem B is excluded in the abstract
price class under that bound. It remains separate from any claim about
existence of genuine spectral points.

### Other open questions (prioritized)

1. **Genuine spectral exclusion of µ_o.** The abstract price-class statement
   (former Conjecture F) is now proved via F1-F6; what remains open is whether
   a genuine tensor spectral point or the source Euclidean flat law exists
   with the required properties, and whether the universal triangle bound
   follows for actual spectral prices without source assumptions. The finite
   odd-harmonic checks remain useful independent certificates.
2. **Which positive measures are spectral?** Characterize positive zero-
   barycentre `μ` on `S¹` that arise as `shared-label` derivatives of an
   actual spectral price in some spectral space. Conjecture: only `μ=(1/2)dθ`
   (consistent with the preprint flat law in Euclidean flats). Note that
   abstract positive measures correspond to monotone Minkowski-additive
   functionals, not necessarily to spectral spaces; the gap is precisely the
   extra structure of spectral points.
3. **Non-planar / higher-dimensional analogue.** Extend Theorem A to convex
   bodies in `R^d` with the spherical cosine transform (Gegenbauer
   coefficients nonzero for even degrees); check the odd-mode classification
   and the number of surviving symmetry constraints. We only proved the
   planar case in detail. The direct planar proof does not generalize: the
   tetrahedron difference body is a cuboctahedron whose triangular exposed
   face is not centrally symmetric, hence not a zonotope; only the affine
   2-plane restriction `f=half_perimeter_P` is proved. Higher-dimensional
   classification is open/conditional on spherical cosine/Radon injectivity
   and density.
4. **Complete restriction invariants below full tensor rank.** Is there a
   polynomial-time/exact invariant (beyond party-cut spectra) that decides the
   restriction preorder on `M_2`, `W`, `GHZ` and small stabilizer tensors,
   with proof? Our obstruction shows party-cut data cannot; a candidate must
   use multi-leg / matroid / amplitude information or exact rank lower bounds.
5. **Spectral points via slice spaces.** The slice-space rank lemma gives
   exact rank lower bounds; can it be extended to a restriction-monotone
   *spectral point* or to asymptotic rank bounds (a "slice functional")? This
   is a new candidate invariant direction, related to known support/slice
   functionals (prior art: CVZ quantum functionals, slice rank, KMZ geometric
   rank); any candidate must be positioned against those.

---

## 8. Limitations and honesty about novelty

- **Novelty positioning.** The representation of continuous translation-
  invariant Minkowski-additive valuations on convex bodies by integrals of
  support functions is classical convex geometry (mixed-volume/Minkowski-
  linear theory, Riesz representation). The Fourier pinning of the even part
  and the explicit odd-mode classification are elementary but, in this repo
  and round, provide (i) a complete classification and sharpness theorem where
  A3 had only two non-additive witnesses and an open conjecture, and (ii) a
  refutation of the A3 conjecture with an infinite-dimensional monotone
  Minkowski-additive family. We do **not** claim priority over classical
  convex geometry or diversity theory (Bryant–Tupper; sources R16-S14/S15).
- **Tensor obstruction novelty.** The witness pairs `Δ_4` vs `M_2` and
  `W` vs `GHZ` are standard in the stabilizer/tensor-rank literature; what is
  proved here is the exact incompatibility of *party-cut profiles and full
  party-cut spectra* with completeness for the restriction preorder, with a
  self-contained rank lower bound `R(M_2)≥5` from slice parity (sharper exact
  rank 7 is classical and cited, not re-proved). The slice-space lemma is an
  elementary standard consequence of the rank decomposition, presented with
  exact certificates.
- **Not claimed:** no new asymptotic rank or `ω` bound; no `ω>2` assumption;
  no spectral-space realization of non-Euclidean prices; no protocol,
  physical energy, causal or operational claim; no adelic/arithmetic claims;
  no assertion that the preprint Euclidean theorem is verified. All
  comparisons to the preprint flat law are conditional and labeled.
- **Computational scope.** Exact checks are finite/bounded on rational
  Pythagorean polygons and small tensors (local dim ≤ 4, 3 parties, harmonics
  up to 11, Fourier table to 16). No bounded computation proves the analytic
  representation theorem or any unbounded Fourier statement; those are proved
  in the text or reduced to stated lemmas. The `results.json` provenance hashes
  cover the read-only context/Stage-A files used.

---

## 9. Reproduction

From the repository root:

```bash
python3 -m experiments.round16_invariants.run_all
python3 -m pytest -q tests/test_round16_invariants.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic `data/results.json` (canonical JSON, sorted
keys, 2-space indent) and `manifest.json` records SHA-256 hashes of all owned
files. Expected: all tests green; re-running `run_all` reproduces byte-identical
`results.json`; manifest hashes match committed files.
