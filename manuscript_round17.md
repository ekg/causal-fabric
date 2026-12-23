# Bipartition spectra, local filtering, and geometric tensor prices

Standalone manuscript for Round 17 (`my00tti9-z7em1j`). All statements are
scoped by the hypotheses and labels in the accompanying machine-checked
artifacts; conditionality on unverified source preprints is stated explicitly.
Exact arithmetic is used for central claims; finite enumerations are supporting
certificates only.

## Abstract

We study whether the complete labeled bipartition singular-value spectral
profile `B(T)` of a multipartite tensor determines its geometric tensor prices.
We prove: (i) the all-dimensional triangle-bound characterization formerly
called Conjecture F for Minkowski-additive translation-invariant prices under
support-function Lipschitz/monotonicity hypotheses, upgrading the planar
theorem to every `n≥2` and retaining the tetrahedral non-zonotope fact only
as an obstruction to the direct segment-decomposition proof; (ii) an explicit
tripartite family `D_d/U_d` with identical complete labeled profiles and local
`GL` equivalence `D_d~Y_d`, giving conditional Euclidean price separation for
`d≥25` while showing why the literal problem is distorted by the
local-filtering gauge; (iii) an unconditional balanced `d=3` structural
separation `Y_3` vs `U_3=cw_2` with identical complete spectra and maximally
mixed marginals and unconditional exact tensor-rank difference (border rank and
single-copy subrank carry the cited dependencies declared in CW04/CW10;
asymptotic rank R~(U_3) is open in [3,3.931), not 4, correcting the earlier
CHL-derived claim; the open value 3 implies ω=2);
(iv) a cut-incidence determination dichotomy and `n=3` convex duality showing
exactly which shared-label additive prices are visible to `B`; (v) a qubit
stabilizer cut-collapse theorem and exhaustive `n≤6` graph-state certificates;
(vi) connected four-party isospectral families and exact LU invariants; and
(vii) an analytic additive cellular-automaton duality family whose members
have identical complete cut spectra but different minimal CA depth, while
showing that in the additive ring-CA class matched spectra force collapsed
prices. Within the declared finite-metric geometric-price axiom class GP1–GP8 we
prove an unconditional counterexample: `D_2=|000>+√2|111>` and
`U_2=W=|011>+|101>+|110>` have identical complete `B` (`diag(1,2)`,
spectrum `{1/3,2/3}`, charpoly `x²−x+2/9`), different ranks 2 vs 3, and are
separated by the uniform CVZ quantum functional (`2` vs `(27/4)^{1/3}`) and
by the explicit CVZ-induced admissible geometric price `P_theta` on the unit
equilateral triangle (`3/2` vs `(3/2)log_2 3−1`, gap
`(1/2)log_2(32/27)>0`). The source Euclidean `P_E` at `d=2,3` and the
balanced locus remain open; no unconditional balanced or connected
four-party geometric-price separator is claimed. The `D_2` pair does not
eliminate the local-filtering loophole because `D_2` is locally
`GL`-equivalent to `GHZ_3`; the finite-metric counterexample refutes the
universal determination statement within GP1–GP8 while leaving the
balanced/intrinsic formulation open. Beyond that: direct audit of the
original OpenAI proofs shows source `P_E` is existential/non-canonical and
the flat law conditional on unverified theorem chains; spectral analysis shows
CVZ/support/edge blindness on balanced tripartite tensors and reduces
balanced separators to diagonals; `M^∞` and bipartite spectral regions are
classified; D4/Q8 group tensors are locally unitary equivalent; and for
every `n≥4` a connected balanced matched-B family has exact rank
`2^{n−1}` versus `≥2^{n−1}+1` (controlled shared-party Bell lift from the
`M2/Δ4` seed), while geometric-price separation remains open.

## 1. Conventions

Let `T∈V_1⊗…⊗V_n` be a nonzero complex tensor with labeled local dimensions
`d_i`. For `∅≠A⊊[n]`, let
`ρ_A(T)=Tr_{A^c}|T><T|/<T,T>`, and define the complete labeled bipartition
spectral profile
`B(T)=(Spec ρ_A(T))_{∅≠A⊊[n]}` including multiplicities, zero eigenvalues and
the identity of each labeled cut. `G_GL=∏ GL(V_i)` acts by local invertible
maps; `G_U=∏ U(V_i)` by local unitaries. A tensor is balanced if
`ρ_i(T)=I_{d_i}/d_i` for every `i`. The complete locally filtered spectral
region is
`M(T)=closure{B((A_1⊗…⊗A_n)T): A_i∈GL(V_i)}`.

A **spectral point** `F` is a nonnegative function on tensors satisfying
`F(0)=0`, `F(1)=1`, monotonicity under restriction `S≤T` (where
`S=(⊗ local linear maps)T`), multiplicativity under `⊗`, and direct-sum
additivity. Prices are `H=log_2 F`. Flattening rank across a cut, tensor rank,
support/quantum functionals and geometric spectral points are distinguished;
`G_GL`-invariance holds for spectral points but not for ordinary Schmidt
spectra, which are `G_U`-invariant only.

## 2. Former Conjecture F: abstract planar characterization

**Theorem 2.1 (Triangle-bound forcing).** Let `f` be a translation-invariant
(A1), Minkowski-additive (A2) functional on nonempty compact convex subsets of
`R^2`, satisfying the segment law `f([x,y])=|x−y|` (A5) and the universal
triangle bound `f(T)≤perimeter(T)/2` (TB) for every planar triangle. Then
`f=W_2` on all planar triangles and convex polygons. If in addition `f` is
Hausdorff continuous (A3) or inclusion-monotone (A6), then `f=W_2` on all
planar compact convex bodies. Neither reflection/rotation invariance, joint
convexity, nor four-point axioms is needed.

*Proof.* For `T=conv{0,u,v}` let
`Z=[0,u]+[0,v]+[0,v−u]`. For any direction `w`, put `x=u·w`, `y=v·w`. The
four-sign case split gives
`max(0,x)+max(0,y)+max(0,y−x)=h_{T−T}(w)+y·w`,
so `Z=(T−T)+v=(T+(−T))+v` by support-function uniqueness. Translation
invariance and Minkowski additivity yield
`f(T)+f(−T)=f(Z)=|u|+|v|+|v−u|=perimeter(T)`. Applying TB to `T` and `−T`
gives both values `≤perimeter(T)/2` and their sum is `perimeter(T)`, so
`f(T)=f(−T)=perimeter(T)/2`.

For a convex polygon split by a diagonal into convex `A,B` with segment
`D=A∩B`, convexity of `K=A∪B` implies the minimum-support identity
`h_A+h_B=h_K+h_D`: let `x_A,x_B` maximize a direction `w` on `A,B`; if
`h_A(w)≤h_B(w)`, the segment `[x_A,x_B]⊂K` crosses `D` at a point with
support `h_A(w)`, while `h_D(w)≤min(h_A,h_B)=h_A(w)`. Thus `A+B=K+D` and
`f(K)=f(A)+f(B)−f(D)`. Fan triangulation induction cancels internal diagonal
lengths and gives `f(K)=perimeter(K)/2`. For arbitrary compact convex bodies,
monotonicity (or A3) squeezes `f` between inscribed and circumscribed
polygons whose half-perimeters converge to `perimeter(K)/2`. ∎

**Theorem 2.2 (All-dimensional extension; `round17_higherdim`).** Let `n≥2`
and let `f` satisfy A1,A2,A5, the universal planar triangle bound TB on every
triangle in `R^n`, and HL (sup-norm Lipschitz on the support-function span)
or A6 inclusion monotonicity (which implies HL). Then `f(K)=W_2(K)` for every
compact convex `K⊂R^n`.

*Proof sketch.* A1+A2+HL yield a unique finite signed Radon measure `μ` on
`S^{n−1}` with `f(K)=∫h_K dμ` and zero barycentre. A5 gives
`∫|u·v|dμ_e=2|v|` for the even part; spherical cosine-transform injectivity
on even measures (nonzero even Gegenbauer/Fourier coefficients) forces
`μ_e=μ_0` and leaves an odd zero-barycentre `ν`. On every affine 2-plane, TB
and Theorem 2.1 give `∫h_K dν=0`; odd parts of planar support functions span
all odd continuous 1-homogeneous functions, so odd test functions pin the
vector moment `∫_{H∩S^{n−1}}u dν=0` for every hyperplane `H`. For each
coordinate `i`, `u_i dν` is even and has zero Funk transform on every great
`(n−2)`-sphere; even Funk injectivity gives `u_i dν=0` for all `i`, hence
`ν=0` and `f=W_2`. Neither A1,A2,A5 alone nor the tetrahedral
non-zonotope obstruction prevents this result: the tetrahedron difference
body is a cuboctahedron with non-centrally-symmetric facet
`{(0,2,2),(2,0,2),(2,2,0)}` and is not a zonotope, which only rules out the
direct planar segment-decomposition proof route. Bare Hausdorff continuity A3
without HL remains the separate Round-16 proof gap, and Theorem 2.2 is an
abstract convex-geometry characterization, not a tensor spectral-point
existence or Euclidean flat-law theorem.

## 3. Literal full-spectrum family `D_d/U_d`

Let `U_d=Σ_{j=1}^{d−1}(|0,j,j>+|j,0,j>+|j,j,0>)`,
`D_d=√(d−1)|000>+√2 Σ_{j=1}^{d−1}|jjj>`, and
`Y_d=Σ_{j=0}^{d−1}|jjj>`.

**Theorem 3.1.** For every `d≥2`:
1. `D_d` and `U_d` have identical one-party Gram matrices
   `diag(d−1,2,…,2)` (trace `3(d−1)`), flattening rank `d` on each of the
   three labeled cuts, and identical complete profile
   `B(D_d)=B(U_d)` with nonzero spectrum `{1/3, 2/(3(d−1))^{×(d−1)}}`.
2. `D_d=(diag(√(d−1),√2,…,√2)⊗I⊗I)Y_d` over `C`/`R`, with nonzero
   determinant; hence `D_d` and `Y_d` are mutually restricting and every
   restriction-monotone price satisfies `P(D_d)=P(Y_d)` unconditionally.
3. `U_d` is not locally `GL`-equivalent to `Y_d` for any `d≥2` (the
   `A`-slice space has no rank-one element for `d≥3`, and only one rank-one
   line for `d=2`, whereas a diagonal equivalent slice space must be spanned
   by `d` rank-one matrices).
4. Conditional on the cited Round-16 Euclidean Theorem 1.1 and ordinary-sum
   bound, on the unit equilateral triangle
   `H_E(D_d)=H_E(Y_d)=(3/2)log_2 d` and
   `H_E(U_d)≤(1/2)log_2(27(d−1)^2)`; strict separation is certified whenever
   `d^3>27(d−1)^2`, first at integer `d=25` (`g(24)=−459`, `g(25)=73`,
   `g(d+1)−g(d)=3d^2−51d+28>0` for `d≥17`). This is the threshold of the
   sufficient wire-upper-bound inequality, **not** the actual tensor-price
   separation threshold, which remains open for `2≤d≤24` (including `d=3`).

**Local-filtering loophole.** Ordinary Schmidt spectra transform by congruence
and partial trace under `GL` filters (e.g. `diag(2,1)` maps `(1/2,1/2)` to
`(4/5,1/5)`), while spectral prices are constant on `GL` orbits. The `D_d`
construction matches spectra only by choosing a `GL`-equivalent representative
of `Y_d`; it resolves the literal question relative to the conditional
Euclidean framework but is not an intrinsic separation.

## 4. Balanced `d=3` structural separation

**Theorem 4.1.** `Y_3` and `U_3=cw_2` are both balanced
(`ρ_i=I_3/3`), have an identical complete labeled bipartition profile
`(1/3,1/3,1/3)` on all cuts (and equal entropy `log_2 3`), yet are not locally
`GL`-equivalent: `R_C(Y_3)=3` while `R_C(U_3)=4` (unconditional). Border
rank `4` for `U_3` uses an explicit degeneration plus the cited lower-bound
theorem, and single-copy subrank `2` vs `3` is recorded in CW10. Asymptotic
rank is NOT certified as a separator: `R~(Y_3)=3` while `R~(U_3)` is open in
`[3,3.931)` (Alman-Li CCC 2026 Thm 1.3 upper; flattening lower 3; the CHL
square border rank 16 is an upper constraint on the submultiplicative
border-rank limit, not a lower bound `R~≥4`; open `R~(U_3)=3` implies `ω=2`).

*Proof of `R_C(U_3)=4`.* The slices of `U_3` with respect to the first party
are `M_0=diag(0,1,1)`, `M_1=E_{01}+E_{10}`, `M_2=E_{02}+E_{20}`. A general
element `αM_0+βM_1+γM_2` has matrix
`[[0,β,γ],[β,α,0],[γ,0,α]]`; if it is rank one it must be `vv^T`, forcing
`v_0=0`, `v_1v_2=0` and then `α=β=γ=0`. Hence the slice space contains no
nonzero rank-one matrix, so a rank-3 decomposition (which would span the slice
space by three rank-one matrices) is impossible: `R(U_3)≥4`. The exact
identity
`U_3=(1/8)Σ_{ε_1ε_2ε_3=1} L_ε^{⊗3}` with
`L_ε=ε_1 e_0+ε_2(e_1+i e_2)+ε_3(e_1−i e_2)` over `Q(i)` gives the matching
upper bound. ∎

The three-qutrit balanced family `Δ_3,U_3,A_3` has identical complete
profiles and ranks `3`, `4` (rank_C; `4≤rank_Q/R≤6`), `5`; all CVZ quantum
functionals equal `3` on these balanced tripartite tensors. Balanced three-qubit
tensors are all LU-equivalent to `GHZ_3`, so no `(3,2)` separation exists. No
balanced geometric-price separator is proved: at `d=3`,
`H_E(Y_3)=(3/2)log_2 3`, `H_E(U_3)∈[1,(3/2)log_2 3+1]` open.

## 4bis. Unconditional finite-metric separation (`D_2/W`) and realizability

**Theorem 4.2 (Unconditional B-matched separation).** Let
`D_2=|000>+√2|111>` and `U_2=W=|011>+|101>+|110>` in `C^2⊗C^2⊗C^2`.
Then:
1. `B(D_2)=B(U_2)`: every labeled one-party Gram matrix is `diag(1,2)`,
   normalized spectrum `{1/3,2/3}`, normalized characteristic polynomial
   `x²−x+2/9`.
2. `D_2=(diag(1,√2)⊗I⊗I)GHZ_3` is locally `GL`-equivalent to the GHZ state;
   `rank_C(D_2)=2` and `rank_C(U_2)=3` (the slice space of W has unique
   rank-one line `span(M_0)` via `det(αM_0+βM_1)=−β²`), so they are not
   locally `GL`-equivalent.
3. For uniform `θ=(1/3,1/3,1/3)` on the three bipartitions, the CVZ quantum
   functional satisfies `F_theta(D_2)=2` and
   `F_theta(U_2)=h(1/3)=log_2 3−2/3=(27/4)^{1/3}<2`; exact log gap
   `1−h(1/3)=5/3−log_2 3=(1/3)log_2(32/27)>0`. The value on W follows from the CVZ
   support-functional sandwich and the W-class entanglement polytope
   (`x_i≤x_j+x_k`, `x_1+x_2+x_3≤1` for smaller eigenvalues) together with
   binary-entropy concavity and Jensen: average entropy `≤h(1/3)`.
4. On any 3-point metric `D_ab=p_a+p_b` (`p_a≥0`, half-perimeter
   `L=Σp_i`), the CVZ integration defines an admissible geometric price
   `P_theta(T;x)=delta_X(S) log_2 F_{theta|_S/e_S}(T_S)` with
   `delta_X(S)=L Σ_{i∈S}p_i/L`, satisfying declared GP1–GP8 axioms. On the
   unit equilateral triangle (`L=3/2`) it gives `P_theta(D_2)=3/2` and
   `P_theta(U_2)=(3/2)log_2 3−1`, price gap `(1/2)log_2(32/27)>0`.
   Consequently the universal statement "`B(T)=B(S)` implies equal price for
   every admissible geometric price, placement and geometry" is refuted
   unconditionally within the finite-metric GP1–GP8 axiom class. This price
   `P_theta` is distinct from the unverified source Euclidean spectral-flat
   price `P_E`; values of `P_E` at `d=2,3` remain open. Moreover `D_2` is
   locally `GL`-equivalent to `GHZ_3`, so this finite-metric counterexample
   does **not** eliminate the local-filtering loophole; balanced/intrinsic
   geometric-price separators remain open. The separation is extensive under
   tensor powers: `B(D_2^{\otimes t})=B(U_2^{\otimes t})` and
   `P_theta(D_2^{\otimes t})-P_theta(U_2^{\otimes t})=
   t(1/2)log_2(32/27)>0` for all `t>=1` by GP5 multiplicativity.

**Normalization and realizability obstructions.** For a spectral point `F`
on `J` and `S⊂J`, `G_S=F∘iota_S` is monotone/multiplicative/subadditive and
`G_S(Δ_S(q))=q^e`, `e=δ_F(S)∈[0,1]`. The normalized `F_S=G_S^{1/e}` is a
spectral point iff the power identity `G_S(X⊕Y)=(G_S(X)^{1/e}+G_S(Y)^{1/e})^e`
holds; it is not a consequence of the scalar axioms (exact free-semiring
countermodel with `e=1/2`, `F(u)=F(v)=2`, `F(z)=3`, giving `2√2<3`). CVZ
quantum functionals satisfy it exactly for every subset. Every normalized
2-party spectral point equals matrix rank; a 3-party spectral point `F` is
realizable on the pseudometric `d_F(a,b)=δ_F({a,b})` iff normalized pair
restrictions are matrix rank, and Euclidean mean-width compatibility adds the
perimeter identity `δ_F(01)+δ_F(02)+δ_F(12)=2`. All CVZ, flattening-rank and
gauge points satisfy these; free scalar models show independence. Every
3-point metric is a star metric, while the 4-point 3-leg star is not
Euclidean-planar (Cayley–Menger determinant `−32≠0`). A 3-qubit `B`-fiber
dichotomy (conditional on called published three-qubit classification) shows
same-class fibers are equivalent and mixed fibers separate; balanced
tripartite tensors remain invisible to all CVZ quantum functionals. For
`D_d/U_d`, the uniform quantum functional gives `F_theta(D_d)=d` and
`F_theta(U_d)=3((d−1)/2)^{2/3}`, which separate unconditionally for every
`d≥2, d≠3` because `4d^3−27(d−1)^2=(d−3)^2(4d−3)` and equal only at `d=3`.

## 4ter. Spectral-point realization and balanced reductions

**Theorem 4.3 (3-party spectral-point realization, `round17_realize`).** Let
`F` be a universal spectral point on 3 parties and define
`e_ab=log2 F(iota_ab Delta_ab(2)) in [0,1]`. Then for every two-party tensor
`M`, `F(iota_ab M)=rank(M)^{e_ab}` (rank normal form + padding Proposition
1(3)), and `d_ab=e_ab` is a pseudometric on `X={0,1,2}` with
`e_ab+e_bc>=1` and positive full diameter. Conversely, every 3-party spectral
point `F` induces an admissible GP1–GP7 finite-metric geometric price on `X`
with `delta_X(J)=1`, `delta_X({a,b})=e_ab`, full-set `F_J=F` and pair
`F_{ab}=rank`: `H(T;phi_J)=log2 F(T)`. GP1–GP7 follow from padding
compatibility `F(iota_ab M)=rank(M)^{e_ab}`, spectral additivity and the
transport lemma; the optional GP8 Euclidean mean-width refinement holds iff
`e_01+e_02+e_12=2`. Hence for two 3-party tensors, existence of a GP1–GP7
finite-metric price separator is equivalent to existence of a universal
spectral point separating them.

**Corollary 4.4 (balanced `Delta_4/M_2`).** Given `Q~(M_2)=4`,
`R~(M_2)=2^omega`, `F(Delta_4)=4`, an admissible GP1–GP7 finite-metric
balanced matched-`B` geometric-price separator for `Delta_4,M_2` exists iff
`omega>2` (open). Any such GP1–GP7 price yields a full-set spectral point
`F_J` with `F_J(M_2)!=4`, hence `2^omega>4`; conversely `omega>2` supplies
`F` with `F(M_2)>4`, and Theorem 4.3 realizes the price. Optional GP8 requires
the additional perimeter identity.

**Corollary 4.5 (balanced `Y_3/U_3`, conditional).** Since open
`R~(cw_2)=3` implies `omega=2` (CW90/Alman-Li Theorem 1.2),
`omega>2` forces `R~(U_3)>3`. Strassen duality (`R~=max_F F`) then supplies
a universal spectral point `F` with `F(U_3)>3=F(Y_3)`, and Theorem 4.3 gives
a GP1–GP7 finite-metric balanced matched-`B` geometric-price separator. No
unconditioning is claimed; `R~(U_3)` is open in `[3,3.931)` (not `4`; the
CHL square border rank `16` is not a lower bound on the asymptotic-rank
limit).

## 4quater. Four-party connected rank family, `M^∞`, and spectral-point obstructions

**Theorem 4.6 (connected balanced all-`n` rank separation; `round17_fourparty`).**
For every `m≥1`, `n=m+3≥4`, let
`T1_m=M2(A1,B,C)⊗Bell(A2,D1)⊗...⊗Bell(A_{m+1},D_m)` and
`T2_m=Δ4(A1,B,C)⊗same Bells`, grouping `A=A1⊗...⊗A_{m+1}` with local dims
`(4·2^m,4,4,2,...,2)`. Both tensors are balanced and concise; all 7 labelled
cuts are flat and matched with rank formula `r0·2^{# separated Bell edges}`
(`r0=1` if `A,B,C` same side else4), all cut ranks >1 (connected). Exact
tensor ranks: `R(T2_m)=4·2^m=2^{n−1}` (support=flattening rank) and
`R(T1_m)≥4·2^m+1=2^{n−1}+1` (upper `8·2^m=2^n`) by the generalized row-space
obstruction: at every `D`-sector `q∈{0,1}^m` the `B-C` block is `diag(C_q,C_q)`,
rank 0/2/4, so no nonzero rank-one element lies in the row space and a
rank-`4·2^m` decomposition is impossible. Thus the pair is restriction-
incomparable and `GL`/`LU`-inequivalent for every `n≥4`, and both lie in the
laminar-quantum-robust semiring `T_lq` (T1_m is a graph tensor; T2_m is a
product of embedded `U_4^3` and `U_2^2`), so every laminar quantum functional
on `T_lq` evaluates to `∏_cuts R_cut^{θ_cut}`, identical on T1_m/T2_m.
Honest caveat: the construction is a controlled shared-party Bell-lift of the
3-party `M2/Δ4` seed (`A` splits into seed and Bell subsystems); no geometric-
price or spectral-point separator is constructed from it.

**Regularized regions and spectral obstructions (`round17_regular`,
`round17_spectral`).** `M^∞(T)=closure ∪_t r_t(M(T^{⊗t}))` is compact,
GL-invariant, monotone under single-copy restriction, determines all
regularized quantum values and CVZ quantum functionals; the bipartite case is
classified by `M^∞(T)=M^∞(S) iff rank(T)=rank(S)`, and `M^∞` strictly
enlarges `M` (rooted `t=2` spectrum `(1/9,4/9,4/9)` gives
`(1/9)δ_{1/3}+(8/9)δ_{2/3} ∈ M^∞(Δ_2)\M(Δ_2)`). General `n≥3` all-spectral-
point determination remains open. Every CVZ quantum functional is constant on
balanced tripartite tensors; SDW Theorem I.1 identifies Strassen upper
support functionals with the quantum simplex over C, and edge rigidity forces
any balanced separator to have `γ_i(F)<1`. A diagonal-pair separator exists
iff `Q̃(T)<d` or `R̃(T)>d`, giving Δ4/M2 iff `ω>2` and Δ3/U3 iff
`R̃(U3)>3` (open; `ω>2` implies it via Alman–Li Thm 1.2). `D4/Q8` group
tensors are exactly LU-equivalent over `Q(√2,i)` (explicit unitary map on all
512 entries); OA/AME(4,4) has rank/border 16 and uniform quantum value 20/7
bits; additive-CA quantum functionals are λ-determined, and Rule-150 `N=5`
matches all 1022 cuts with minimal radius-one depths 1 vs 2 (causal depth
separation only, no static-to-causal bridge). Direct primary-source audit of
the OpenAI artifacts (`round17_openai`) records source `P_E` as
existential/non-canonical, flat law conditional on unverified Theorem 1.2,
`d=2` interval `[1,2]`, `d=3` straddling bounds and `d≥25` as the conditional
ordinary-sum threshold only.

## 4quinque. Wave-3: flat quantum evaluation, M∞ monotonicity and CA Level V

**Scoped flat quantum evaluation and refuted crossing-upper formula
(`round17_balanced_adv`, `round17_spectral_adv2`).** For nonzero complex
n-party tensors T,S with matched complete profile and every bipartition
marginal flat rank `r_b`: every CVZ lower functional equals
`E_theta=Σθ_b log2 r_b` for all θ including crossing; every upper functional
equals the same for laminar/noncrossing θ (BCFLN Prop 3.2 + CVZ Thm 3.24) and
for maximal-rank flat tensors for all θ including crossing (spectral_adv2
Thm 2). The unqualified all-theta upper formula is **refuted** by
`T=<2>_4=U_2^4`, `θ=(1/2,1/2)` on `AB|CD,BC|AD`: the ordered product
`P^AB_(2,1,1)P^BC_(2,2)T^{⊗4}` is nonzero (support 16→36→384, norm² 1/4) and
reverse is zero, so `E^θ≥5/4>1=Σθ_b log2 r_b` (R17BALADV-12; repaired
R17BALADV-01). Constructive class K (cut ranks/gauge, lower quantum,
groupings, singleton support, laminar T_lq points) is blind on matched flat
pairs; OA/AME is maximal-rank flat so blind at all θ; D4/Q8 equal by exact
LU; Δ4/M2 separator iff ω>2; Y3/U3 iff R~(U3)>3; T1_m/T2_m obeys
`ξ(T1_m)/ξ(T2_m)=η_ξ(M2)/4^{a_ξ}`, hence ω=2 gives total spectral blindness.

**Regularized regions (`round17_minfty_adv`).** `M∞` satisfies rank mass bound
`μ_A([0,b])≤r_A b`; `U_d≲U_D ⇔ d≤D ⇔ M∞(U_d)⊆M∞(U_D)`;
`M∞(U_2^{⊗2})=M∞(U_4)⊋M∞(U_2)` (tensor-power non-invariance, exact ε-filtered
U4 charpolys vs mass bound); entropy-point transfer under S≲T; every
`R_θ(T)=sup_{M∞}H_θ=sup_t (1/t)E_θ(T^{⊗t})` is asymptotically monotone;
single-copy/degeneration monotonicity holds; set inclusion under asymptotic
restriction remains open with a conditional reduction via
arXiv:2503.22633v1 Thm 1.4/1.9 and ε_*∈M∞(M2) open; M∞ determines all R_θ
(non-singleton included), equals CVZ singleton E_θ, all flat pairs have
`R_θ=E_θ=Σθ_b log2 r_b`; n≥3 full determination remains conditional on
quantum-simplex equality.

**CA Level V (`round17_ca_level5`).** Declared L5 model on Z_N with axioms
A1–A7 and exact costs; all-N additive spread/wire theorem
`ρ(p_C)≤ΣR_s`, `Wire≥2N(ρ+τ)`, `τR≥ρ` uniform; causal bridge functional
`C(T)=(D_1,V_1,K_1,W)` satisfies B1–B5 with exact Rule-150 separations
(N=5 T1 vs2: (1,5,1,20) vs (2,10,4,30); N=7 T1 vs6: (1,7,1,28) vs
(6,42,36,56)) and honest ties (N=7 T2 vs5 W=42 both). B-factorizable and
cut-determined/CVZ prices are matched on matched-profile CA pairs (scoped
no-go); circulant census N≤7 (class counts 4,8,16,27,58,107; all size-2
classes code-duality pairs) and nonlinear scans N≤3/N≤4 are bounded exact
certificates; no non-cut-det price separator or static-to-causal bridge is
claimed.

**Independent Wave-3 audit (`round17_wave3_audit`).** 12 claims, 32 checks
0 failures, 11 primary sources; 46 target claims post-remediation = 29
replicated, 16 qualified, 1 historical refuted (R17BALADV-12), 0
underdetermined at claim level; exact recomputation of U2^4 projector
witness (traces 45/40), catalogue/ranks/support/grouping/D4Q8/M∞/CA tables.
Open: distinct-pair crossing-theta blindness underdetermined, asymptotic M∞
set monotonicity, exotic spectral points, source P_E, non-B-factorizable CA
price, irreducible 4-party separator.


## 4sexies. Wave-4 connected four-party pairs and spectral-exotic obstructions

**Twisted cocycles (`round17_fourparty_nonflat`).** On `G=Z2×Z2`, the
alternating cocycle `(-1)^(a1 b2+a2 b1)` is a coboundary
`f(a)f(b)f(a+b)` with `f(a)=(-1)^(a1 a2)`, so its tensor is LU-equivalent to
the trivial-cocycle tensor (both algebra `C^4`, correcting the prior
`M_2(C)` label). The genuine Pauli cocycle `omega=(-1)^(a1 b2)` gives
`M_2(C)`; `T_trivial/T_pauli` share all 14 labeled cut spectra (all flat;
1|3 rank4, aligned 2|2 rank4, crossing 2|2 rank16), are balanced, concise,
connected, exact rank=border=16, and are non-LU via partial-transpose rank
4 vs16 of `rho_01`; the 1-uniform rigidity lemma upgrades this to non-GL and
restriction-incomparability. Exact 16-cocycle enumeration gives 8 gauge
classes of size2, PT split 8/8. The non-flat balanced conjugate pair
`T=(1+i,1,1,1+i)` vs `conj(T)` on the rectangle support is matched-B with
nonflat 2|2 ranks2,4,4 (charpolys `x²−6x+5`, `x⁴−6x³+13x²−12x+4`), rank4
both, and non-LU/non-GL via `I_33=42±4i`; class K is conjugation-invariant
and blind. Bounded Gaussian rectangle (4096/1024/6/4/4) and symmetric
(242/38/6/5/0) scans are finite certificates only. Twisted Pauli and
non-flat conjugate pairs are all-flat/nonflat connected balanced matched-B
with exact restriction separation but no spectral-point/price separator.

**Rank-only spectral points and operations (`round17_spectral_exotic`).**
Every universal spectral point depending only on flattening ranks is a
cut-rank/gauge point for k=3,4 (constraint ranks 3/3 and 21/21 over 14
profiles, 66 nonzero rows of C(14,2)=91); k≥4 general classification remains
open. Cut-rank/gauge points satisfy all axioms and equal singleton CVZ
quantum functionals. Pointwise geometric mean fails additivity
(`48>(4^{1/3}+2)^3`), max/min fail multiplicativity (max also additivity),
sum/product fail normalization, convex fails multiplicativity, inverse fails
monotonicity on `<2>_3≤M_2`; algebra block-degree t fails monotonicity and
Alder-Strassen sum fails multiplicativity on `M_2⊗M_2=M_4`. Exact values:
`U_2^4` all spectral values 2; `W` interval `[3·2^{-2/3},2]` with `R~(W)=2`;
smaller ALP witness `T_{36,25}` has `25>22` and `674<1586`. Six declared
balanced matched-B pairs (Delta4/M2, OA/AME, D4/Q8, T1/T2 m=1,2, alternating
twisted) are QG4/collapse-class blind; D4/Q8 LU re-certified on 512 entries;
real-vs-complex and interval criteria recorded. No explicit exotic separator
is constructed; conditional `Δ4/M2 iff ω>2`, `T1/T2` one-way, `Y3/U3 iff
R~(U3)>3` preserved.

**Independent Wave-4 audit (`round17_wave4_audit`).** 12 claims, 33 checks
0 failures; 30 claims 20 replicated/10 qualified/0 refuted/0 underdetermined
+ corrected isospectral note; all exact certificates independently
recomputed; documentation/metadata findings repaired; bounded novelty verdict
and primary sources recorded; no unconditional balanced geometric-price
separator or new spectral point separating declared pairs.


## 4septies. Wave-5 regularized quantum values and interval subrank/rank

**Flat evaluation and regularizations (`round17_exotic_regularized`).** For
every all-cuts-flat tensor T and every θ, `E_theta=R_theta=M^theta=Σθ_b log2
R_b` (upper E^θ too for laminar θ); regularized lower `F~_theta` is a Fekete
limit, monotone/normalized/supermultiplicative/superadditive with
`F_theta<=F~_theta<=M^theta` and equals CVZ spectral points on singleton/T_lq,
its additivity outside T_lq open; laminar upper regularization is the
existing VZ spectral point; max-rank/slice/asymptotic-slice/partition
regularizations fail multiplicativity/submultiplicativity; rank-pair rigidity
phi=r_a or r_c; convex/geometric interpolation, max/min/sum/product/inverse/
powers/RMS, support-size and entropy-filtration candidates fail an axiom;
exact S15 entropy `17/10<H_AB<9/5<2` gives `F_theta(S)<=F~_theta(S)<=4` and
`F_theta(S)<4` (strict middle open). Six declared balanced pairs are blind.

**Interval subrank/rank (`round17_interval_subrank`).** VZ interval duality
`{phi(T)}=[Q~(T),R~(T)]` reduces endpoint separation to Q~ or R~. Exact:
`R~(Delta3)=3`, `R~(Delta4)=4`, `R~(OA±)=16`, `R~(twisted)=16`,
`R~(rect)=4`, `R~(T2_m)=4·2^m`; bounds `R~(D4/Q8)∈[20,512]`,
`R~(T1_m)∈[4·2^m,2^{ω+m}]`; `Q~(Delta3)=3`, `Q~(Delta4)=4`,
`Q~(T1_m)=Q~(T2_m)=2`, `Q~(A_trivial)=4`, `Q~(rect)=1`;
`Q~(OA±),Q~(twisted)∈[2,4]` (the D→C contraction to embedded A_alpha only
gives Q~≥1 because the trivial-leg cut has rank1, so [2,4] stands);
`Q~(D4/Q8)∈[2,8]`; box restrictions `<2>_3<=M2`, `<2>_4<=OA±/twisted/D4Q8`,
`<2>_{m+3}<=T1_m/T2_m`; algebra `A_trivial~<4>_3` vs `A_pauli~M2` distinguish
3-party rank 4/7 but copied 4-party tensors both rank16 R~16 Q~∈[2,4];
tensor-power rank multiplicativity exact; no pair has disjoint intervals;
3-party endpoint difference yields GP1–GP7 price (GP8 iff perimeter), k≥4 no
realization theorem; Δ4/M2 iff ω>2, Y3/U3 iff R~(U3)>3.

**Independent Wave-5 audit (`round17_wave5_audit`).** 12 claims, 21 checks
0 failures, 294/294 cross-checks; 27 claims pre-remediation = 11 replicated,
15 qualified, 1 historical partially-refuted R17INTV-11 (laminar-upper
non-spectral wording; corrected), 0 refuted/underdetermined; critical D7
validates [2,4]; documentation/sign/scope repairs D1-D6 applied.


## 4octies. Wave-6 endpoint exactness and regularized spectral status

**Endpoint exactness (`round17_endpoint_exact`).** From wedge decomposition
`phi(T_G)=4+phi(K4)` for G∈{D4,Q8} (K4_trace4 profile `[4,4,16,4,4,4,4]`,
support16, R~=16, Q~∈[2,4]), exact `R~(D4)=R~(Q8)=20` and
`Q~(D4)=Q~(Q8)=4+Q~(K4)∈[6,8]`. OA± have exact `<3>_4` boxes so single-copy
`Q=3` and `Q~∈[3,4]`; R~=16 both. Rectangle pair: Q=1, R~=4, exact
degeneration to W4 and CGZ `Q~(W4)=4/3^{3/4}` bracket `7/4<...<9/5`, so
`Q~∈[4/3^{3/4},2]`. For twisted T_trivial/T_pauli, n=1 monomial max is2, but
n=2 exact box `<5>_4` (X=[0,1,2,4,8],Y=[0,6,9,14,13],W=[0,7,11,10,5]) refutes
the earlier packing bound `r≤2^n` and yields `Q(T²)≥5`, `Q~∈[sqrt(5),4]`,
R~=16; exact Q~ and equality remain open. GIT polystability blocks balanced
degenerations; K4 `<2>_4` box included; no pair has provably disjoint
endpoints; omega>2 and R~(U3)>3 reductions preserved.

**Regularized spectral status (`round17_spectral_status`).** `F~_theta`
(`R_theta=sup_n E_theta(T^n)/n`) is Fekete well-defined, restriction-monotone,
normalized, power-homogeneous, supermultiplicative/superadditive with
`F_theta≤F~_theta≤M^theta` (and ≤F^θ laminar), equals CVZ singular spectral
point; only multiplicativity/additivity remain open for k≥4 laminar
non-singleton (k=3 all θ positive). Choi-family T_M has flat marginal in
SL-orbit closure only under full-rank-flat condition `rank(M^{∘2})^n=1`;
S_{1/5} and Q_{12/13} exact determinant bounds (`1/625`, `64/13^4 <1/256`)
give finite-power strictness `E(T^n)<nE^θ(T)` every n, limit strictness open.
Operation/interpolation/regularized-upper/support/slice candidates no-go;
declared pairs blind; no new spectral point or separator.

**Independent Wave-6 audit (`round17_wave6_audit`).** 9 claims, 14 checks
0 failures; 26 claims pre-remediation 16 replicated/9 qualified/1 historical
partially-refuted R17EXACT-06 (packing refuted as above; corrected post-audit)/
0 refuted/0 underdetermined; small exact certificates and sources independently
recomputed; D1-D8 fixes applied.


## 4nonies. Wave-7 F~-axioms and K4/D4/Q8 endpoint exactness

**F~_theta (`round17_ftilde_axioms`).** Fekete well-definedness, restriction
monotonicity, normalization, power homogeneity, supermultiplicativity and
sandwich `F_theta<=F~<=M^theta` (and <=F^theta laminar) hold; single-copy
`E_theta(S⊗T)>=E_theta(S)+E_theta(T)` and
`E_theta(A⊕B)>=log2(2^{E_theta(A)}+2^{E_theta(B)})` hold. F~ superadditivity
is retracted (nth-root/sup gives max not sum). Deficit `Delta_n` subadditive,
`epsilon=inf Delta_n/n`, `F~=F^theta iff Delta_n=o(n)`; multiplicative iff
epsilon additive on products; additive criterion corrected to
`2^{R(A⊕B)}=2^{R(A)}+2^{R(B)}`, refuted R-additive version by `<2>_4,<3>_4`
(F~ additive 5=2+3, R sum log2 5 vs log2 6). `Psi<=F~<=F^theta`,
`Psi=F^theta` on `T_theta`; `(star)`/`T_theta`-decomposability implies
equality (existing VZ point; SDW zeta^theta=F_theta singleton only);
converse/equivalences open. Multiplicativity/additivity of F~ remain open.

**K4/D4/Q8 endpoints (`round17_k4_subrank`).** `K4=T2(C4)` up to local bit
swap at party0 (CVZ parties vertices), `K4^n=K^(2^n)` tensor of tr(X1X2X3X4)
on M_N; `Q~(K4)=4` exact via VC17 graph min-cut lambda(C4)=2, `R~=16`;
`phi(T_G)=4+phi(K4)` gives exact `Q~(D4)=Q~(Q8)=8`, `R~=20`, intervals
`[8,20]`. `Q(K4)=2` via slice bound `Q(K^(2))<=2` + `<2>_4` box (product-
pairing d_B=3 gap recorded); `Q(Ttrivial)=2`, `Q(Tpauli)∈[2,3]`;
`Q(K^(N))<=N²−N`; D4/Q8 single-copy in `{6,7}`; boxes/circle identities,
tightness/stabilizer, non-tightness accessible bases, Kempf-Ness
polystability, OA `Q~∈[3,4]`, twisted `Q~∈[sqrt5,4]`, no disjoint endpoints.

**Independent Wave-7 audit (`round17_wave7_audit`).** 8 claims, 14 checks
0 failures; 30 claims pre-remediation 16 replicated/10 qualified/3
not_established/1 partially_refuted (all target statements corrected
post-audit, 0 underdetermined). Open: F~ mult/add, exact Q~ OA/twisted,
R~(T1_m), exotic ALP points, omega>2, R~(U3)>3, P_E.


## 4decies. Wave-8 F~-status and OA/twisted subrank sharpenings

**F~_theta status (`round17_ftilde_status`).** Minimal spectral envelope:
`F~_theta <= inf_{F in X(F_theta)} F <= F^theta`; if spectral it is least in
`X(F_theta)`, strict witnesses `F(T)<F^theta(T)` force `epsilon_theta(T)>0`
and `F~(T)<F^theta(T)`. `F~` equals `F_theta=F^theta` on `T_lq`, so any
counterexample to multiplicity/additivity needs an input outside `T_lq`;
spectrality dichotomy `F~=F^theta` or genuinely new point. Deficit criteria
sharpened (power-additivity; `2^{R(A+B)}` additive); exact S/Q catalogues/
spectra/entropies; diagonal filter `diag(1,2)` on A,B raises S entropy to
`log2 21−8/3`, giving `E_theta(S) in [log2 21−8/3,2)`; toy axiom
insufficiency; `g_n/n` decays exponentially while only `eps_n`
double-exponentially; all six declared pairs blind conditionally. Multiplicity/
additivity of `F~_theta` remain open.

**OA/twisted subrank (`round17_oa_subrank`).** `T_trivial^{⊗2}=T(G_1)^{⊗2}`
with `T(G_1)` locally equivalent to 4-qubit path P4 via `H_1H_3`; exact n=2
`<6>_4` boxes on `T_trivial^{⊗2}` and `T_pauli^{⊗2}` sharpen
`Q~(T_trivial),Q~(T_pauli)∈[sqrt6,4]`; exact n=2 monomial maxima twisted6/OA9.
Exact H4 Fourier/permutation structures; all 46 hypergraph profiles on
4 vertices/alphabet{2,4}/support16 exclude OA/twisted (C4 unique balanced
all-positive); F2-linear quotient no-go (OA no shared scalar; twisted couples
only C,D leaving A,B isolated mincut0); singleton/laminar quantum/slice/gauge
only yield upper4; tightness systems rank13/10 and polystability block
standard-basis degeneration; `T1_m=T2(G_m)` graph tensor has min-cut1 so
`Q~(T1_m)=2` exact with `R~(T1_m)∈[4·2^m,2^{ω+m}]` (exact if ω=2).
Endpoint ledger: OA `[3,4]`, twisted `[sqrt6,4]`, K4/D4/Q8 exact, no disjoint
pair; secondary `Q~OA=4` refuted.

**Independent Wave-8 audit (`round17_wave8_audit`).** 6 claims, 20 checks
0 failures; 26 claims 18 replicated/7 qualified/1 historical partially_refuted
R17FSTAT-10 (rate corrected)/0 not_established/refuted; D1-D7 repaired.


## 4undecies. Wave-9 tri-colored sum-free / Kleinberg frontier

**Exact monomial endpoint and coherent interval (`round17_tcsf`,
`round17_coherent`, `round17_pauli`).** For
`T_trivial=sum_{a,b in F_2^2}|a,b,a+b,a+b>` and
`T_pauli=sum_{a,b}(-1)^{a_1b_2}|a,b,a+b,a+b>`, tensor power `n` has support
`{(A,B,A+B,A+B):A,B in F_2^{2n}}` with local dimension `4^n=2^{2n}` normalizing
Kleinberg's `m=2n`. Coordinate boxes are exactly Kleinberg tri-colored
sum-free families, so Kleinberg arXiv:1605.08416v1 (Def.1/2, Thm.1, Sec.3;
KSS arXiv:1607.00047v3, BCCGNU arXiv:1605.06702v4, Pebody arXiv:1608.05740v3
cross-checks) yields the exact displayed-basis asymptotic monomial subrank
`Q_M~(T_trivial)=Q_M~(T_pauli)=2^{2H_2(1/3)}=9/2^{4/3}=(729/16)^{1/3}=3.571652...`
and hence coherent `Q~(T_trivial), Q~(T_pauli) in [3.571652...,4]`,
strictly improving `[sqrt6,4]`. Upper 4 comes independently from singleton
flattening/gauge/quantum spectral points, not from Kleinberg; monomial upper
bounds do not upper-bound coherent `Q~`. Pauli signs are removed on each
selected diagonal matching by party-0 scaling (distinct `a_i`, broader) or
D-leg scaling (distinct `c_i`); a repeated-`c` pair is not a matching and
obstructs only D-leg scaling. Thus `T_trivial` and `T_pauli` have identical
monomial box maxima at all powers, while coherent invariants differ (PT rank
4 vs16 with integral charpolys, twisted algebras `C^4` vs `M_2(C)`, Fourier
supports 16 vs64; 96 support-preserving permutations gauge 0/96 Pauli vs 96/96
alternating).

**Coherent/monomial theorem and counterexample (`round17_coherent`).** For
every `k`-tensor `Q(T)=max_{B_i in GL(V_i)} Q_M((tensor B_i)T)`: any `<r>_k`
restriction factors through an invertible local basis and becomes a matching
box. Thus `Q,Q~` are GL-invariant and already maximize over coherent bases at
each power, while `Q_M` is only monomial-invariant. The exact rational
counterexample `A=[[1,1],[1,2]]`, `T=(A^{tensor 3})<2>_3` has full support 8,
`Q_M(T)=1` in the standard basis, yet `(A^{-1})^{tensor 3}T=<2>_3` and `Q=2`.
Exact n=1: `Q_M(T_trivial)=Q_M(T_pauli)=2`, `Q_M(OA±)=3`, `Q_M(T(G_1))=1`,
`Q(OA±)=3`, `Q(T(G_1))=1`, `Q(T_trivial)=2` (imported R17K4-08), and
`Q(T_pauli) in {2,3}` with `<3>_4 <= T_pauli` open. `T_trivial=T(G_1)^{tensor 2}`
and `H_1H_3 P4=4T(G_1)` (0-indexed parties 1,3) give
`Q~(P4)=Q~(T(G_1)) in [3/2^{2/3},2]`, strictly above `6^{1/4}` and below 2.
`Q_M` and `Q_M~` fail restriction monotonicity/GL-invariance and
multiplicativity (`<4>_3 ~ A_trivial`, `K_4^2` box 5>4, `M_2` factorization and
7-term rank), so they are not universal spectral points.

**Balanced-pair consequences (`round17_balcon`).** Exact 22-tensor master
table and 8-pair endpoint ledger; exact `Q_M(T^{tensor n})=tcsf(F_2^{2n})`;
conditional-on-external-Kleinberg `Q~_M=(729/16)^{1/3}` and
`Q~(T_trivial/T_pauli) in [(729/16)^{1/3},4]`; exact power identity
`Q~(S^{tensor k})=Q~(S)^k`; class-K rank-log averages 18/7, 10/3, 2
(twisted) and 20/7, 4, 2 (OA); no disjoint endpoint interval, no GP1–GP7
price advance, no universal spectral-point separator; cross-pair threshold
observation conditional. Open problems `omega>2`, `R~(U_3)>3`,
`R~(T1_m)>4·2^m`, exact coherent `Q~`, `Q~(P4)=2`, exotic points preserved.

**Independent Wave-9 audit (`round17_tcsf_audit`, `round17_wave9_audit`).**
tcsf audit 7 checks 0 failures: 12-component verdict, 0 core refuted, 3
qualified (source status/wording, Pauli gauge scope, upper-4 attribution).
Main audit 31 checks 0 failures over 72 target claims: 52 confirmed,
14 qualified, 6 open, 0 refuted; D1-D12/Q1-Q12/R1-R8; all actionable
discrepancies repaired post-audit (typo, geometric-rank subclaim, party-0 vs
D-leg gauge, ordered r=6 triples, field semantics, padding/0-index/conditional
wording, coherent single-copy consistency), historical verdict ledger retained.


## 5. Cut-incidence determination and `n=3` duality

For shared-label products `T_w=⊗_S Δ_S(2)^{⊗w_S}` and cuts
`∅≠U⊊[n]`, the flat spectrum has log-rank `(Mw)_U` where `M` is the cut
incidence matrix. **Theorem 5.1.** `rank M=2^{n−1}−1`, `dim ker M=2^{n−1}−n`
(`1,4,11,26` for `n=3..6`); the reflection operator fixes a subspace `L_C` of
dimension `2^{n−1}−1`; an additive shared-label price `H_f(T_w)=Σ_S w_S f(S)`
is determined by `B` iff `f∈L_C` (equivalently `f` is cut-determined), leaving
a `2^{n−1}−n`-dimensional undetermined quotient with explicit `n=3` witnesses.
At `n=3`, the Euclidean mean-width cone equals the nonnegative cut cone, the
triangle-inequality cone and the cone of planar-realizable triples, strictly
inside the positive cut-determined cone; the Farkas witness
`f_0=(1,1,10,6)` has `ℓ(f_0)=−8<0` while `ℓ(c_U)≥0` for cut indicators.
Exponentiated prices must satisfy the direct-sum log-sum-exp law; the
cut-integral `F=2^{C/W}` fails (`36≠32`) and the entropy-exponential candidate
fails (`27/2<27`). `Δ_4` and `M_2` have identical complete flat spectra
`(1/4×4)` rank 4, but `R(Δ_4)=4<5≤R(M_2)`, `M_2≰Δ_4` and bus costs differ;
a spectral point separates them iff `ω>2` (conditional/open).

## 6. Stabilizer cut-collapse theorem

**Theorem 6.1.** For every binary linear-code tensor
`T_C=Σ_{x∈C}|x>` (equivalently qubit stabilizer/CSS tensor), every flattening
has flat nonzero spectrum `2^{−λ_M(A)}` with multiplicity `2^{λ_M(A)}`, where
`λ_M(A)=r_M(A)+r_M(A^c)−k` is the labeled binary-matroid connectivity
function. For qubit stabilizer tensors, `B(T)=B(S)` iff `T,S` are
local-Clifford equivalent; consequently `B` equality implies local-unitary
equivalence and equality of tensor rank, border rank, flattening ranks, orbit
closures, restriction relations and tensor-network realization costs.

*Proof.* Flatness comes from the linear-code Gram identity
`M M^T=2^{λ}I` on the support after row reduction. The cut-rank function
determines the Lagrangian matroid up to local Clifford by the cited
Bouchet/Van den Nest results; the n≤6 exhaustive graph-state computation
(46,032 labeled graphs; 0 profile/orbit exceptions; B-class counts
`2,5,18,93,760`) supports the finite cases. Repetition and even-weight codes
have identical `B` (λ≡1) yet different codes/matroids, but
`H^{⊗n}T_even=2^{n−1}T_rep` is local-unitary, so no price contradiction.
Perfect/AME/holographic tensors have constant `B`
(`λ(A)=min(|A|,n−|A|)`); restriction between perfect tensors forces
invertible local maps; LU nonuniqueness of AME(5,2) is conditional on a 2025
preprint. No stabilizer or perfect-tensor geometric-price separator is
established.

## 7. Connected four-party isospectral families

For a finite group `G` of order 8, `T_G=Σ_{abcd=e}|abcd>` is a connected
four-party tensor. **Theorem 7.1.** `T_{D_4}` and `T_{Q_8}` have identical
complete labeled spectra on all 14 cuts: `1|3` and aligned `2|2` cuts flat
`1/8` rank 8; the crossing cut `{0,2}|{1,3}` non-flat rank 20. No product
padding is used. An `OA/AME(4,4)` phase pair `T_±` has all cuts maximally mixed
and identical spectra but a degree-4 LU invariant with exact values `256` vs
`208` (normalized `1/256` vs `13/4096`), proving non-LU and
restriction-incomparability. Twisted group-basis cocycles retain
phase-independent spectra. Naive abelian-vs-nonabelian rank separation is
refuted (`Z_8` is not isospectral with `D_4/Q_8`). A 1-uniform restriction
rigidity lemma is proved. No geometric-price separation is established for
these four-party families.

## 8. Additive cellular-automaton spacetime

**Theorem 8.1.** For an additive radius-one CA over `GF(2)` with ring size
`N`, depth `T`, and transfer matrix `P`, every spacetime flattening has flat
nonzero spectrum with log-rank equal to the labeled binary-matroid
connectivity `λ(A)=r(A)+r(A^c)−r(E)=rank_GF2 P[J,I^c]+rank_GF2 P[J^c,I]`.
Affine rules have the same spectra as their linear parts. Code duality
`λ_{C^⊥}=λ_C` yields an infinite matching-spectrum family. For Rule 150 and
all `N` with `3∤N`, `B(T_{150,N,T})=B(T_{150,N,d(N)−T})` for all `T`, while
the minimal radius-one CA depth differs (`T` vs `d(N)−T`; unwrapped regime
`N>2(d−T)` and exhaustive `N=5,7,8` certificates). Frobenius decimation gives
`T_{R,N,2^k}=⊗_a T_{R,m,1}`, and the frame-depth identity
`P_{90}^{(2^k)}=S^{2^k}P_{102}^{(2^{k+1})}` holds for all `N,k`.

**Obstruction (scoped).** In the additive ring-CA class `B` is equivalent to
`λ`; every price factoring through the labeled cut-rank profile (in particular
cut-collapse prices on shared-label products, all reversible CA tensors
included) is matched on matched-spectrum pairs. This does not assert the same
for every admissible additive geometric price; that remains open. No CA pair with matched complete spectra and different
geometric price exists in this lane; the Rule-150 family separates realization
geometry/depth only. The GF(2)/Q field-rank witnesses (Rule 110 causal cone
`T=2`: `rank_Q=5`, `rank_GF2=4`; Rule 22 ring `N=4,T=2`: `rank_Q=9`,
`rank_GF2=8`) are non-flat and show that rational/field effects lie outside
the additive flat regime.

## 9. Inverse geometry and resource bounds

Network cut theorem: `rank_{A(S)}(T)≤∏_{e∈δ(S)}D_e` for every vertex cut
(1,132 exact checks, 0 violations, 6 tight all on trees). Cut-LP lower bounds
are exact for declared path/star/cycle/complete shapes; path equality uses
prefix flattening ranks, star equality uses single-party ranks, and 4-party
double-star equality uses induced cut ranks. Bus/broadcast cost is
`⌈log_2 R(T)⌉`; two-party one-way cost is `⌈log_2 rank⌉`. The cut bound is not
tight: `W_3` has `max_A rank_A=2` but `R(W_3)=3`. `B(Δ_4)=B(M_2)` while
`R(Δ_4)=4<5≤R(M_2)` and bus costs differ (`2` vs `3` bits). In the declared
1D circuit model `τ≥⌈log_q rank_A/(2R)⌉`; the natural prefix-layout identity
is refuted (`code6_a`: `λ_max=3`, natural prefix max `2`). Rank-normalized
cut-rank submodularity fails on boundary pairs, while log-normalized
submodularity has no counterexample in bounded scans (general statement open).
`B` determines cut-rank/path/star/double-star/chain-memory/cut-LP quantities
but not exact rank, bus cost or restriction order. No static-to-causal bridge
is claimed.

## 10. Dependencies and open problems

- **Conditional/external dependencies:** OpenAI Euclidean tensor-geometry
  Theorem 1.1/1.2/4.3/5.3/6.1 and ordinary-sum bound; tripod contact `8/3`
  and `ω≥9/4` (unverified preprint chain, kept symbolic); `ω>2` equivalence;
  CHL/CGLV border-rank theorems; 2025 GIT/pencil/minrank witness `p_4`;
  AME(5,2) LU classification; classical convex valuation/support-function
  machinery; Botero et al. arXiv:2604.18283v2 previews on laminar quantum
  functionals (cited, not reproved); SDW26/ALP edge statements (cited).
- **Open:** unconditional source-Euclidean `P_E` determination and its actual
  `Y_d/U_d` threshold below 25 including `d=3`; balanced/intrinsic `d=3` and
  four-party geometric-price separators (the D_2/W finite-metric counterexample
  still uses a `GL`-filtered GHZ representative); full `M(T)` and regularized
  `M^∞(T)` determination beyond moment polytopes; non-additive CA family with
  price separation; exact CW ranks `q≥3`, `Q̃` `d≥4`; cyclic cut-LP
  attainability; general-n stabilizer/rank-width rigidity; source-preprint
  lower-bound verification.

## 11. Reproducible artifacts

`experiments/round17_foundations` (F1–F6, correction matrix, tetrahedral
obstruction), `round17_diagonal` (D_d/U_d, GL, threshold), `round17_balanced`
(balanced/GIT/M(T), ω), `round17_cw` (CW ranks/functionals), `round17_stabilizer`
(flat spectra/cut-collapse/n≤6 graphs), `round17_isospectral` (D4/Q8, OA/AME),
`round17_functionals` (cut kernel/duality/hierarchy), `round17_inverse`
(cut-LP/geometry/resources), `round17_ca` (CA spectra/duality/depth),
`sources/round17_*` (primary-source/priority audit), `proofs/lean/Round17.lean`
(43 public kernel-checked theorems incl. `support_union_min_identity` and
`square_split_support_identity`, no sorry/admit), `round17_adv` (94 checks,
0 failures), `round17_spec_adv` (243 checks, 0 failures), `round17_geoexist`
(15 tests, CVZ finite-metric geometric price/unconditional D2/W separation)
and `round17_uncond` (22 tests, 41 checks, CVZ functional separation and
determination dichotomy), `round17_higherdim` (6 tests, 7 exact checks,
all-dimensional Conjecture F), `round17_realize` (5 tests, 7 exact checks,
3-party spectral-point realization/conditional balanced reductions), and
`round17_openai` (15 claims, direct primary-source proof audit),
`round17_spectral` (11 claims/14 tests, spectral/edge obstructions),
`round17_regular` (13 claims/19 tests, M^∞/D4Q8 LU/OA/CA),
`round17_fourparty` (7 claims/8 tests, all-n connected balanced rank family),
`round17_fourparty_audit` (10 claims/20 tests, 16 exact checks, 0 failures;
all-n/laminar audit, D1-D4 resolved, D5 wording fixed),
`round17_research_audit` (14 claims/19 tests, 63 checks, 0 failures; 26/26
artifact refetch, nine qualifications fixed, post-remediation 38 confirmed +
5 qualified, 0 refuted), `round17_balanced_adv` (12 claims/17 checks;
scoped flat quantum evaluation + U2^4 refutation, class K, reductions,
T1_m/T2_m ratio), `round17_spectral_adv2` (10 claims/12 checks; maximal-rank
all-theta, non-laminar upper no-go, support/grouping/D4Q8/T_lq),
`round17_minfty_adv` (13 claims/21 checks; M∞ monotonicity/non-invariance/
determination), `round17_ca_level5` (11 claims; L5 spread/wire, causal bridge,
Rule150 table, bounded censuses), `round17_wave3_audit` (12 claims, 32 checks
0 failures; 46-claim post-remediation ledger 29/16/1/0),
`round17_fourparty_nonflat` (18 claims/34 checks; twisted Pauli/nonflat
conjugate non-GL pairs, scans), `round17_spectral_exotic` (12 claims/12
checks; rank-only classification/operations/intervals/ALP), and
`round17_wave4_audit` (12 claims, 33 checks 0 failures; 30-claim ledger
20/10/0/0 + corrected isospectral note), `round17_exotic_regularized` (12
claims/12 checks), `round17_interval_subrank` (15 claims/12 checks),
`round17_wave5_audit` (12 claims, 21 checks 0 failures; 27-claim ledger
11/15/1 historical/0/0), `round17_endpoint_exact` (16 claims/14 checks),
`round17_spectral_status` (10 claims/10 checks), `round17_wave6_audit` (9
claims, 14 checks 0 failures; 26-claim ledger 16/9/1 historical/0/0),
`round17_ftilde_axioms` (12 claims/9 checks), `round17_k4_subrank` (18
claims/33 checks), `round17_wave7_audit` (8 claims, 14 checks 0 failures;
30-claim ledger 16/10/3 historical not_established/1 historical
partially_refuted/0 underdetermined), `round17_ftilde_status` (12 claims/
8 checks), `round17_oa_subrank` (14 claims/13 checks), `round17_wave8_audit`
(6 claims, 20 checks 0 failures; 26-claim ledger 18/7/1 historical
partially_refuted/0/0), plus `round17_audit2` (fresh independent
adversarial/spec audit; see report §6). Full exact characteristic polynomials
are committed for all 14 D4/Q8 cuts. Final verification:
`bash tools/reproduce.sh --quick` 3,196 tests passed / 255 files, 0
failures, Lake 65 jobs, 70 Round-16 + 373 Round-17 manifest hashes across 48
manifests; claims 4010 total / 735 Round-17 (570 proved, 94 independently
reproduced, 54 conjectural, 17 refuted).
