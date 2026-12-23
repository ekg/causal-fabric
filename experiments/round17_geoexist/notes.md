# Round-17 remediation lane `geoexist`

Owner: `round17-geoexist` · prefix `R17GEO-` · round 17 ·
directory `experiments/round17_geoexist/` ·
command `python3 -m experiments.round17_geoexist.run_all` ·
test command `python3 -m pytest -q tests/test_round17_geoexist.py`.

This lane resolves the existence/construction side of the geometric-price
question: whether a spectral point `F` on a finite party set `J` can be
realized as an admissible spectral space / geometric tensor price on a
declared finite metric space, checking every axiom; the exact meaning of the
normalization `F^{1/e}` and whether it preserves direct-sum additivity; and
the consequence for a `B`-matched pair.

All central arithmetic is exact: `fractions.Fraction`, the real quadratic
field `Q(sqrt(2))` for the coefficients of `D_2`, exact Gaussian elimination
over `Q(sqrt(2))`, and exact symbolic comparisons of linear forms in
`log_2(rational)` against rational numbers (clearing denominators and
comparing exact integer powers). Floating point appears only inside fields
named `decimal_support_only` and is never used for a claim. Bounded scans
(rational triangles, integer triples 1..6) are supporting certificates only.
Status labels: **proved**, **independently reproduced**, **numerically
supported** (unused), **conjectural**, **refuted**.

---

## 0. Summary of mathematical outcome

1. **Normalization `F^{1/e}` does not preserve direct-sum additivity in
   general; it is an extra power-identity condition.** For any spectral point
   `F` on `J` and `S subset J`, the padded raw functional
   `G_S(T)=F(iota_S T)` is monotone and tensor-multiplicative, satisfies
   `G_S(Delta_S(q))=q^e` with `e=delta_F(S)=log_2 G_S(Delta_S(2)) in [0,1]`,
   and is only *subadditive* under the direct sum `oplus_S` on `S`:
   `max(G_S(X),G_S(Y)) <= G_S(X oplus_S Y) <= G_S(X)+G_S(Y)`.  The normalized
   functional `F_S^norm:=G_S^{1/e}` (`e>0`) is monotone, multiplicative and
   normalized (`F_S^norm(Delta_S(2))=2`), but is additive under direct sums
   **if and only if** the power identity
   ```
   (*)   G_S(X oplus_S Y) = ( G_S(X)^{1/e} + G_S(Y)^{1/e} )^e
   ```
   holds for all `X,Y`.  For `e in (0,1)`, `G_S` itself cannot be additive
   (additivity would force `2^e=G_S(Delta_S(2))=G_S(1)+G_S(1)=2`).  The
   identity `(*)` is not a consequence of the four spectral-point axioms: an
   exact free commutative semiring model (a constructed free/join functional)
   with `e=1/2`, `a=F(u)=2`, `b=F(v)=2`, `c=F(z)=3` satisfies every base
   monotonicity inequality yet violates additivity: the predicted value is
   `(2^2+2^2)^{1/2}=2 sqrt(2)` whereas `c=3`, and `3^2=9>8`.  For `e=0`,
   `G_S^{1/e}` is undefined; this occurs exactly on zero-diameter placements
   where GP3 does not apply and all prices collapse to `0` (verified on
   flattening-rank, gauge, and boundary CVZ points).

2. **For every CVZ quantum functional the normalization works exactly.**
   On 3 complex parties every unordered bipartition is a singleton cut, so
   every probability distribution `theta` on the three cuts lies in the
   singleton regime of CVZ (Theorem 3.30), and the lower quantum functional
   `F_theta=2^{E_theta}` is a genuine universal spectral point (axioms
   (a)–(d)).  For every `S subset J` and every tensor `T` on `S`,
   ```
   E_theta(iota_S T) = (sum_{i in S} theta_i) E_{theta|_S / e_S}(T),
   e_S = sum_{i in S} theta_i,
   ```
   because parties outside `S` have 1-dimensional pure marginals (entropy
   `0` for every local filter) and the weights on `S` factor linearly.  Thus
   `delta_F(S)=e_S`, `G_S(T)=F_S(T)^{e_S}`, and
   `F_S:=G_S^{1/e_S}=F_{theta|_S/e_S}` is a genuine spectral point on `S`
   (for `|S|=2` it is the unique 2-party spectral point, matrix rank).  So
   `G_S^{1/e}` *does* yield a spectral point on every proper subset for the
   whole CVZ family, even though `G_S` itself is strictly subadditive for
   `0<e_S<1`.  This is the positive resolution of the normalization question
   for the constructed family.

3. **Unconditional construction on every 3-point metric (tripod/star
   metric).** Every 3-point metric `D` is a star/tripod metric:
   `D_ab=p_a+p_b` with `p_a=(D_ab+D_ac-D_bc)/2 >= 0` and half-perimeter
   `L=p_a+p_b+p_c`.  For `theta=p/L` the CVZ integration above defines an
   admissible geometric price
   ```
   delta_X(S) = L * sum_{i in S} theta_i = sum_{i in S} p_i,
   H(T;x) = delta_X(S) log_2 F_{theta|_S/e_S}(T_S)
   ```
   with `delta_X({a,b})=D_ab` (wire price `D_ab log_2 q`),
   `delta_X(J)=L=W(conv X)` (planar triangle half-perimeter), every
   `F_S(Delta_S(2))=2`, and GP1–GP8 satisfied (wire, trivial slots,
   placement compatibility, direct-sum, multiplicative, monotone,
   tensor-power, ordinary-sum equality, transport inequality).  The same
   CVZ integration with a zero weight at a center realizes the 4-point star
   metric with center `o` and legs `p_i` (`d(o,i)=p_i`, `d(i,j)=p_i+p_j`);
   the 4-point star with three positive legs is not Euclidean-planar
   embeddable (exact Cayley–Menger determinant `-32 != 0`; triangle
   inequalities hold), so Euclidean Theorem 1.1 cannot be applied to it as a
   planar chart.  Two-point spaces have the unique matrix-rank price; a
   degenerate zero-distance pair has all prices `0`; the degenerate
   3-point pseudometric with `delta=(1,1,0)` is realized by the boundary
   CVZ point `theta=(1,0,0)` and by the flattening/gauge points.

4. **Two-party uniqueness.** Every normalized spectral point on 2-party
   tensors over any field equals matrix rank (`= flattening rank`): any
   matrix of rank `r` is locally equivalent to the diagonal unit tensor
   `<r>` (exact rank normal form), so monotonicity gives both
   `F(M)<=r` and `F(M)>=r`.  Consequently any 2-point spectral space has the
   unique factorization `H(T;x)=d log_2 rank(T)` and every 2-point geometric
   price is determined by `B`.

5. **Realizability criterion and perimeter identity.** For a spectral point
   `F` on `J={0,1,2}` with `delta_F(ab)=log_2 F(E_ab(2)) in [0,1]`, the
   values `d_F(a,b)=delta_F(ab)` form a pseudometric (triangle inequality
   from `E_ab(2) <= E_ac(2) tensor E_cb(2)`).  `F` is the full-set
   factorization of a spectral space on the pseudometric `d_F` iff for every
   pair `{a,b}` with `delta_F(ab)>0` the normalized restriction
   `F(iota_ab .)^{1/delta_F(ab)}` is a spectral point on 2 parties, hence
   equal to matrix rank.  For an **Euclidean mean-width** price (GP8) on the
   triangle with wire distances `d_ab`, compatibility additionally forces
   ```
   d_ab = L delta_F(ab),  L = (d_ab+d_bc+d_ca)/2,
   ```
   and hence the **perimeter identity**
   `delta_F(01)+delta_F(02)+delta_F(12)=2`.  This identity is not forced by
   the scalar axioms: an exact free semiring model with
   `delta_pairs=(1,1,1)` (values `F(E_ij(2))=2`, `F(Delta_J(2))=2`) satisfies
   all tree-contraction inequalities `Delta_J(2) <= E_ij(2) tensor E_jk(2)`
   yet has sum `3 != 2` and is not Euclidean-realizable.  The scalar
   feasible polytope `0<=x,y,z<=1`, `x+y,y+z,z+x>=1` has exact vertices
   `(1,1,1)` (sum 3), permutations of `(1,1,0)` (sum 2), and
   `(1/2,1/2,1/2)` (sum 3/2).  CVZ quantum functionals, flattening ranks
   and gauge points all lie in the sum-2 plane.  Thus the minimal extra
   hypotheses for the 3-point Euclidean realization of a general spectral
   point are: `(H1)` the pair-normalization identity `(*)` / matrix-rank
   condition, and `(H2)` the perimeter identity `sum delta_pairs=2`.

6. **Unconditional `B`-matched separation at `d=2` for the CVZ-induced
   admissible price.** Let
   ```
   D_2 = |000> + sqrt(2)|111>,     U_2 = W = |001>+|010>+|100>
   ```
   in `C^2 tensor C^2 tensor C^2`.  Exact Gram arithmetic gives
   `B(D_2)=B(U_2)`: all three labeled one-party marginal spectra equal
   `(2/3,1/3)`, same local dimensions `(2,2,2)`.  `D_2` is locally
   `GL`-equivalent to `GHZ_3` via `diag(1,sqrt(2))` at party 0, so every
   spectral point takes the same value on `D_2` and `GHZ_3`; `D_2` has
   tensor rank 2 while `W` has tensor rank 3 (self-contained slice-space
   obstruction: `det(alpha M_0+beta M_1)=-alpha^2`, so the rank-one locus of
   the slice space is the 1-dimensional span of `M_1`, contradicting a
   2-term decomposition), and tensor rank is local-`GL` invariant.  Hence
   `D_2` and `U_2` are not locally `GL`-equivalent.  For every CVZ quantum
   functional with uniform cut weights `theta=(1/3,1/3,1/3)`:
   `E_theta(GHZ_3)=1` (balanced, identity marginals attain the CVZ upper
   bound) and `E_theta(W)=h(1/3)=log_2 3 - 2/3` (free tensor support
   functional sandwich, CVZ Theorem 4.20 + Propositions 2.6/2.14 +
   Theorem 2.15).  On the declared unit equilateral Euclidean triangle
   `L=3/2`, the admissible geometric price `P_theta` gives
   `P_theta(D_2)=3/2` and
   `P_theta(U_2)=(3/2)log_2 3 - 1`, with exact gap
   `P_theta(D_2)-P_theta(U_2) = (1/2)log_2(32/27) = 5/2 - (3/2)log_2 3 > 0`
   iff `27<32`.  **Therefore, within the declared finite-metric axiom class
   GP1–GP8, the universal determination statement
   "`B(T)=B(S)` implies `P_X(T)=P_X(S)` for every admissible geometric price,
   placement and geometry" is refuted.**  This does **not** eliminate the
   local-filtering loophole: `D_2` is locally `GL`-equivalent to `GHZ_3`
   (`diag(1,sqrt2) x I x I`), so the matched-`B` pair still uses a locally
   filtered GHZ representative on one side (even though `D_2` and `U_2` are
   proved `GL`-inequivalent and the separating price is `GL`-invariant).
   Balanced/intrinsic geometric-price separation remains a separate open
   target.

7. **Honest limits preserved.** (i) `P_theta` is an explicitly constructed
   admissible geometric price on the declared finite triangle, not the
   particular Euclidean spectral-flat price `P_E` of the unverified OpenAI
   Theorem 1.1; the value of `P_E` on `D_d/U_d` for `2<=d<=24` remains open
   and the `d>=25` separation remains conditional on that source.  (ii) No
   balanced separation follows: CVZ quantum functionals are constant on
   balanced tripartite tensors, so `Y_3/U_3`, `Delta_4/M_2`, `2GHZ/3EPR`
   receive equal prices (exactly checked).  (iii) The free semiring models
   are exact scalar axiom-independence models; whether a universal spectral
   point on all complex 3-tensors realizes their values is open.  (iv)
   General finite metric spaces that are not 3-point / star metrics and the
   extension to a whole Euclidean flat / real Hilbert space are open.  (v)
   Round-16 cut-collapse is untouched: `D_2` is in the shared-label class
   but `W` is not, and `P_theta` is a different admissible price.

---

## 1. Definitions reconstructed and declared axiom class

### 1.1 Spectral point (CVZ/Strassen axioms)

A **spectral point** `F` on a fixed finite party set `J` (order `k=|J|`
tensors over a field `k_field`, complex numbers `C` for CVZ quantum
functionals) assigns a nonnegative real `F(T)` to every tensor and satisfies
(CVZ arXiv:1709.07851v3 §1.1(a)-(d), §1.2; Strassen 1986/1988/1991):

- (a) monotone under restriction: `S <= T` (there are local linear maps
  `A_i` with `S=(tensor_i A_i)T`) implies `F(S) <= F(T)`;
- (b) multiplicative under tensor product: `F(X tensor Y)=F(X)F(Y)`;
- (c) additive under direct sum: `F(X direct-sum Y)=F(X)+F(Y)`;
- (d) normalized: `F(<n>)=n` (the diagonal unit tensor `<n>=sum_{j<n} |j...j>`
  is the `n`-fold direct sum of `<1>`); in particular `F(1)=1` and
  `F(Delta_J(q))=q`.

Nonnegativity is built in; `F(0)=0`.  Every nonzero tensor has `F(T)>=1`
because it restricts to a nonzero rank-one tensor and `F` equals `1` on
rank-one tensors.

**Placement / padding notation.** `iota_S T` pads a tensor on party set `S`
by 1-dimensional trivial local spaces at `J\S`.  `Delta_S(q)` is the
diagonal sharing a `q`-valued label among parties in `S` with trivial factors
outside; `E_ab(q)=Delta_{\{a,b\}}(q)` is a wire of dimension `q`.  Define
```
delta_F(S) := log_2 F(iota_S Delta_S(2)) in [0,1],
G_S(T)     := F(iota_S T)                       (T on party set S).
```
`delta_F(singleton)=0`, `delta_F(J)=log_2 F(Delta_J(2))=1`.

**Normalization on subsets (source record, not assumed as a theorem).**
OpenAI `prices.tex` paragraph "Normalization on subsets" (as reconstructed in
`experiments/round16_tensor_foundations/notes.md` lines 94–99 and
`experiments/round17_functionals/notes.md` lines 158–162) states:
`G(Delta_S(q))=q^e` with `e=delta(S)` and claims `G^{1/e}` is a spectral
point on `S`; the proof is said to pass through `(U direct-sum V)^{tensor n}`
grouped by the number of `U`-factors and `n -> infinity`.  We reconstruct
exactly what is true, what extra identity is needed, and when it holds.

### 1.2 Declared admissible spectral space / geometric price axioms (GP1–GP8)

A **spectral space on a finite pseudometric space `(X,d)`** over field
`k_field` is data assigning a number `H(T;phi)>=0` to every finite tensor `T`
and placement `phi` of its legs into `X`, satisfying:

- **GP1 (binary wire).** For sites `a,b in X` and `q>=1`,
  `H(E_ab(q);phi)=d(a,b) log_2 q`; in particular `H(E_ab(2))=d(a,b)`.
- **GP2 (trivial slots / placement compatibility).** Adding local
  dimension-1 legs at sites, or grouping legs at the same site, leaves `H`
  unchanged; `H` depends only on the used site set `S=phi(legs)` and the
  grouped tensor `T_S` (one party per used site, local dimension the product
  of the dimensions of the legs grouped there).
- **GP3 (site factorization).** For every finite `S subset X` with
  `diam(S)>0` there is a spectral point `F_S` on the party set `S` such that
  for all tensors placed with used site set `S`,
  `H(T;phi)=delta_X(S) log_2 F_S(T_S)` with
  `delta_X(S):=H(Delta_S(2);phi_S)`.  Compatibility under enlarging `S`:
  `delta_X(S') log_2 F_{S'}(iota_{S'<-S} T_S) = delta_X(S) log_2 F_S(T_S)`.
- **GP4 (spectral-point axioms on each `F_S`).** Each `F_S` satisfies (a)–(d)
  of §1.1; in particular `F_S(Delta_S(2))=2`.
- **GP5 (tensor-power compatibility and homothety).**
  `F_S(T_S^{tensor m})=F_S(T_S)^m` and hence
  `H(T^{tensor m};phi)=m H(T;phi)`; replacing `(d,H)` by `(t d, t H)`,
  `t>0`, preserves the axioms.
- **GP6 (ordinary-sum bound).**
  `H(sum_i T_i;phi) <= delta_X(S) log_2 sum_i 2^{H(T_i;phi)/delta_X(S)}`.
- **GP7 (transport inequality).**
  `|H(T;phi)-H(T;phi')| <= sum_i d(phi(i),phi'(i)) log_2 q_i`.
- **GP8 (Euclidean mean-width refinement, optional geometry axiom).** For a
  Euclidean placement, `delta_X(S)=W(S)`, the normalized mean width
  (`W(singleton)=0`, `W(segment)=length`, `W(planar triangle)=half
  perimeter`); equivalently on a 3-point triangle,
  `delta_X({a,b})=d(a,b)` and
  `delta_X(J)=(d_ab+d_bc+d_ca)/2`.  This is the law stated in the
  unverified source `Theorem 1.1`; we use it only as the declared
  refinement GP8 and never assume the source theorem.

GP1–GP7 are satisfied by our construction; GP8 is additionally verified on
3-point Euclidean triangles.  Stronger source-specific properties (CAT(0),
crossing, joint convexity) are not audited here and are listed as open.

---

## 2. Padding identities and the exact normalization `F^{1/e}`

### 2.1 Basic facts for `G_S`

**Proposition 1 (padding facts).** Let `F` be a spectral point on `J`.
For every nonempty `S subset J`:
1. `G_S` is restriction-monotone on `S` and tensor-multiplicative on `S`.
2. `delta_F(S) in [0,1]`, `delta_F({i})=0`, `delta_F(J)=1`.
3. For every integer `q>=1`: `G_S(Delta_S(q))=q^{delta_F(S)}`.
4. For nonzero tensors `X,Y` on `S`:
   `max(G_S(X),G_S(Y)) <= G_S(X oplus_S Y) <= G_S(X)+G_S(Y)`.

*Proof.* (1) monotone/multiplicative inherited from `F` under padding by
1-dimensional factors (tensor product with trivial factors preserves it).
(2) `1 <= G_S(Delta_S(2)) <= G_J(Delta_J(2))=2` by nonnegative values and
restriction monotonicity (`Delta_S(2) <= Delta_J(2)` using local projections
at `J\S`; `1 <= .` because every nonzero tensor restricts to a nonzero
rank-one tensor of value `1`).  Singleton: `Delta_{\{i\}}(2)` is a rank-one
vector, value `1`, `log_2 1=0`.
(3) `G_S(Delta_S(2^m))=G_S(Delta_S(2))^m=2^{m delta_F(S)}` by
multiplicativity, since `Delta_S(2^m)=Delta_S(2)^{tensor m}`.  For general
`q`, choose integers `a,b` with `2^a <= q^b <= 2^{a+1}`; monotonicity of the
diagonal dimensions (`Delta_S(2^a) <= Delta_S(q^b) <= Delta_S(2^{a+1})`,
where `Delta_S(q^b)=Delta_S(q)^{tensor b}`) gives
`2^{a delta} <= G_S(Delta_S(q))^b <= 2^{(a+1)delta}`; taking `b`-th roots
with `a/b -> log_2 q` gives the result (for `delta=0` the squeeze yields
`G_S(Delta_S(q))=1`).
(4) `X` and `Y` are restrictions of `X oplus_S Y` (project onto a block), so
monotonicity gives `<=` from `max`.  For the upper bound observe that
`iota_S(X oplus_S Y)` is obtained from `iota_S X oplus_J iota_S Y` by the
local maps at parties in `J\S` collapsing both basis vectors to the trivial
one (in the `J`-direct sum the outside local spaces are 2-dimensional, in
the padded tensor they are 1-dimensional).  By monotonicity and additivity
of `F` on `J`, `G_S(X oplus_S Y) <= F(iota_S X oplus_J iota_S Y)=G_S(X)+G_S(Y)`.
∎

Exact code checks: 84 subset/degree tests over four rational `theta` choices
(`2,3,4`) verify `G_S(Delta_S(q))=q^{delta}` symbolically and the boundary
degenerate `e=0` cases; see `padding_normalization_audit` in
`data/results.json`.

### 2.2 The normalization obstruction and positive CVZ resolution

**Theorem 2 (normalization `F^{1/e}`).** Let `e=delta_F(S)>0` and
`F_S^norm:=G_S^{1/e}`.
1. `F_S^norm(0)=0`, `F_S^norm(1)=1`, it is restriction-monotone,
   tensor-multiplicative, and `F_S^norm(Delta_S(2))=2`,
   `F_S^norm(Delta_S(q))=q`.
2. `F_S^norm` is direct-sum additive on all nonzero `X,Y` on `S` **iff** the
   power identity
   ```
   (*)   G_S(X oplus_S Y) = ( G_S(X)^{1/e} + G_S(Y)^{1/e} )^e
   ```
   holds.  Equivalently, `G_S(X oplus_S Y)^{1/e}=G_S(X)^{1/e}+G_S(Y)^{1/e}`.
3. If `e in (0,1)`, `G_S` itself is not additive under `oplus_S`: if it were,
   applying it to `Delta_S(2)=1 oplus_S 1` would give
   `2^e=G_S(Delta_S(2))=G_S(1)+G_S(1)=2`, contradiction.
4. `(*)` is an extra condition, not a consequence of the four spectral-point
   axioms.  Exact counterexample in a constructed **free/join** commutative
   semiring model: generators `u,v,z,d` with values `F(u)=F(v)=2`, `F(z)=3`,
   `F(d)=sqrt(2)` (`e=log_2 sqrt(2)=1/2`); base monotonicity inequalities
   `1<=u,v,z,d`, `u,v<=z`, `z<=u+v`, `d<=1+1` (representing nonzero
   tensors, projections, `iota_S(U oplus_S V) <= iota_S U oplus_J iota_S V`,
   and padded diagonal `<=` full diagonal) all hold exactly (8/8 base,
   40/40 derived multiplication/addition checks).  The predicted normalized
   additive value is `(2^2+2^2)^{1/2}=2 sqrt(2)` while `F(z)=3`; exact
   comparison `3^2=9>8`.
5. For `e=0`, `G_S^{1/e}` is undefined.  In our verified families
   (flattening rank, gauge point, CVZ boundary) `G_S(T)=1` for all nonzero
   `T` on `S`; GP3 is not triggered because `S` then has zero diameter in
   the induced pseudometric.  (We do not claim this constancy for arbitrary
   spectral points; the source's "`e=0` forces `G(T)=1`" is recorded as a
   source statement and verified where used.)
6. **CVZ positive case.** For every CVZ quantum functional `F_theta` on 3
   complex parties (every bipartition is a singleton cut, so all `theta` lie
   in CVZ's singleton regime) and every `S subset J`:
   `E_theta(iota_S T)=e_S E_{theta|_S/e_S}(T)` with `e_S=sum_{i in S}
   theta_i` for every `|S|>=2`; hence `delta_F(S)=e_S`, `G_S=F_S^{e_S}` and
   `F_S^norm=F_{theta|_S/e_S}` is a genuine spectral point on `S`.  For a
   singleton `S={i}`, `Delta_S(q)` is a nonzero rank-one vector, so
   `F=1`, `delta_F(S)=0` (as in Proposition 1) and no positive-diameter
   factorization is involved.  Thus `(*)` holds identically for the entire
   CVZ family on every positive-diameter subset, despite `G_S` being
   strictly subadditive for `0<e_S<1`.

*Proof of (6).* CVZ Definition 3.16:
`E_theta(t)=sup_{A_i in GL} sum_{i in [3]} theta_i H(rho_i(A.t))`, where
`rho_i` is the normalized marginal of the pure state `A.t`.  For
`t=iota_S T`, each party `j not in S` has 1-dimensional local space, so
`rho_j` is the unique pure state and `H=0` for every invertible `A_j`; the
invertible `A_j` on 1-dim spaces are scalars and do not affect the state.
For `i in S`, the marginal depends only on `{A_i}_{i in S}`.  Hence
```
E_theta(iota_S T)
 = sup_{A_i, i in S} sum_{i in S} theta_i H(rho_i((tensor_{i in S} A_i)T))
 = e_S * sup_{A_i, i in S} sum_{i in S} (theta_i/e_S) H(rho_i(...))
 = e_S E_{theta|_S/e_S}(T).
```
For `|S|=2`, CVZ's lower quantum functional has the single bipartition
weight `1` and equals `log_2` matrix rank (see §3); for `|S|=1`, the padded
diagonal is rank-one so `E_theta=0` and `delta_F(S)=0` (and the induced
metric has zero diameter on a singleton).  CVZ Theorem 3.30 plus §3.4 then makes
`F_{theta|_S/e_S}` a universal spectral point on `S`.  Exact symbolic
checks on 3 `q`-values and all 7 subsets for 4 rational `theta` cases pass
in `data/results.json`. ∎

The gap in the source's "normalization on subsets" paragraph is therefore
precisely (2): `G^{1/e}` is not automatically additive; the asymptotic
`(U oplus V)^{tensor n}` argument can at most recover the inequalities of
Proposition 1(4), not the equality `(*)`.  For the CVZ family `(*)` happens
to hold because `G_S` is exactly the `e_S`-th power of a spectral point.

### 2.3 Free/join functional models: scope

The two exact free semiring models in `data/results.json` are **scalar
presented commutative-semiring models** with a nonnegative semiring
homomorphism `F` that is monotone on the presented preorder.  They prove
independence of the scalar conditions from the four axioms.  We do **not**
claim that these models extend to universal spectral points on all complex
3-tensors (that is an open existence question); in particular the known
universal points on 3 parties (CVZ, flattening, gauge) all satisfy `(*)` and
the perimeter identity.

---

## 3. Two-party uniqueness, pseudometric and perimeter identity

### 3.1 Unique spectral point on 2-party tensors

**Theorem 3 (proved).** Over any field, every normalized spectral point on
2-party tensors equals matrix rank (equivalently flattening rank).  Every
2-party tensor `M` of rank `r` is `GL x GL`-locally equivalent to the
diagonal unit tensor `<r>` (row/column reduction to `diag(I_r,0)`); local
invertible maps give restriction both ways, so monotonicity and
normalization give `r <= F(M) <= r`.  In particular any two-point spectral
space (`GP1`–`GP4` on `X={a,b}` with `d>0`) has unique factorization
`H(T;x)=d log_2 rank(T)`; `B` determines rank as the number of nonzero
marginal eigenvalues, so all 2-point geometric prices are determined by
`B`.  For `d=0` all prices are `0`.  Exact checks: 7 rank
additivity/multiplicativity/monotonicity/diagonal-normalization checks on 6
rational matrices.

### 3.2 Pseudometric and feasible pair-delta polytope

**Theorem 4 (proved).** For a spectral point `F` on `J={0,1,2}` put
`d_F(a,b)=delta_F({a,b})=log_2 F(E_ab(2))`.  Then:
1. `0 <= d_F(a,b) <= 1`, `d_F(a,a)=0` (set by definition), symmetry holds
   because `E_ab(2)=E_ba(2)` is the same tensor;
2. `d_F(a,b) <= d_F(a,c)+d_F(c,b)` by the row/column facts in
   Proposition 1 applied to `E_ab(2) <= E_ac(2) tensor E_cb(2)`; thus
   `d_F` is a pseudometric;
3. every pair of values satisfies `d_F(a,b)+d_F(b,c) >= 1`, because
   `Delta_J(2)` is a restriction of `E_ab(2) tensor E_bc(2)` via a local
   label-equality map at the shared party `b`;
4. the scalar feasible polytope `{0<=x,y,z<=1, x+y,y+z,z+x>=1}` has exact
   vertices `(1,1,1)` (sum 3), permutations of `(1,1,0)` (sum 2), and
   `(1/2,1/2,1/2)` (sum 3/2); the pair-delta sum lies in `[3/2,3]`.

### 3.3 Perimeter identity for Euclidean mean-width prices

**Theorem 5 (proved).** Let `F` be a spectral point on `J={0,1,2}` realized
as the full-set factorization `F_J=F` of an admissible Euclidean price
(GP1–GP8) on a nondegenerate 3-point triangle with wire distances `d_ab`.
Compatibility on each pair gives `H(E_ab(q))=d_ab log_2 q` and, via the
full-set factorization applied to the padded wire,
`H(iota_ab E_ab(q))=L log_2 F(iota_ab E_ab(q)) = L log_2(q^{delta_F(ab)}) = L delta_F(ab) log_2 q`.
Comparing with GP1/GP3 forces `d_ab = L delta_F(ab)` where
`L=delta_X(J)=W(triangle)=(d_ab+d_bc+d_ca)/2`.  Summing over the three
pairs gives
```
delta_F(01)+delta_F(02)+delta_F(12) = (d_01+d_02+d_12)/L = 2.
```
Conversely, if `(H1)` the pair normalized restrictions are spectral points
(equivalently matrix rank on 2 parties) and `(H2)` the perimeter identity
holds, then the CVZ-style formula `delta_X(S)=L sum_{i in S} theta_i` with
`theta_i=delta_F(pair sum expressions)` realizes `F_J=F` as an admissible
Euclidean 3-point geometric price.  Exact counter-model: the free semiring
model B with `delta_pairs=(1,1,1)` has sum `3`, `F(Delta_J(2))=2`, hence
`delta_X(J)=1 != 3/2 = W(units)` and cannot be Euclidean-realized; model C
with `delta_pairs=(1/2,1/2,1/2)` (sum `3/2`) is algebraically consistent as a
scalar model but no universal tensor realization is claimed.

### 3.4 Realizability criterion and minimal extra hypotheses

**Theorem 6 (realizability criterion, proved).** Let `F` be a spectral
point on `J={0,1,2}` and `d_F` as above.  `F` is the full-set
factorization of a spectral space on the 3-point pseudometric `(J,d_F)`
with `H(T;x)=log_2 F(T)` for the full placement iff for each pair `{a,b}`
with `delta_F(ab)>0` the normalized restriction
`F_{ab}(T)=F(iota_{ab}T)^{1/delta_F(ab)}` is a spectral point on 2
parties, equivalently equals matrix rank on every 2-party tensor; for
`delta_F(ab)=0` the pair is a zero-diameter pair (all prices `0`; the padded
value condition `F(iota_{ab}T)=1` for nonzero `T` is satisfied by the known
degenerate families).  In that case the spectral space is unique on the
3-point set via `H(T;x)=delta_X(S) log_2 G_S(T_S)^{1/delta_F(S)}` with
`delta_X(S)=L delta_F(S)`.  Adding GP8 (Euclidean mean width on the
nondegenerate triangle) is equivalent to the additional perimeter identity
`sum delta_F(pairs)=2`.  Thus `(H1)+(H2)` are the minimal extra hypotheses
for the 3-point Euclidean realization of a general `F`; both hold for all
CVZ quantum functionals, flattening-rank points, and gauge points, and fail
in the stated free models.

---

## 4. Positive construction and exact `B`-matched separation

### 4.1 Construction on every 3-point metric / star metric

**Theorem 7 (proved, unconditional).** Every 3-point metric `(D_ij)`
satisfies the triangle inequalities; setting
`p_a=(D_ab+D_ac-D_bc)/2` and cyclically gives `p_i>=0`,
`D_ab=p_a+p_b`, and half-perimeter `L=p_a+p_b+p_c`.  If `L>0`, let
`theta_i=p_i/L`.  Define `delta_X({i})=0` for singletons and, for
`|S|>=2`, let `e_S=sum_{i in S} theta_i` and `delta_X(S)=L e_S`.  Define
for tensors placed with used site set `S`:
```
H(T;x) = 0                                            if |S|=1,
H(T;x) = delta_X(S) log_2 F_{theta|_S/e_S}(T_S)       if |S|>=2,
```
where `F_{theta|_S/e_S}` is the CVZ lower quantum functional on the party
set `S` with normalized weights on the eligible cuts (for `|S|=2` it is
matrix rank; for `|S|=3` it is the CVZ universal spectral point for
singleton `theta`).

Then GP1–GP8 hold:
- **GP1**: `H(E_ab(q))=D_ab log_2 q` because `F_{ab}(Delta_ab(q))=q`
  (CVZ Example 3.18; 2-party rank).
- **GP2/trivial slots**: follows from the padding identity Theorem 2(6):
  `delta_X(S') log_2 F_{S'}(iota T_S)=L e_{S'} · (e_S/e_{S'}) log_2
  F_{theta|_S/e_S}(T_S)=L e_S log_2 F_S(T_S)=H(T_S;x)`.
- **GP3/GP4**: each `F_S` is a universal CVZ spectral point on `S`
  (monotone, multiplicative, additive, normalized `F_S(Delta_S(2))=2`).
- **GP5**: multiplicativity gives `F_S(T^{tensor m})=F_S(T)^m`, hence
  `H(T^{tensor m})=m H(T)`; homothety scales all `D_ij` and `L`.
- **GP6**: for CVZ factorization additivity gives equality
  `H(sum_i T_i)=delta_X(S) log_2 F_S(sum_i T_i)
  =delta_X(S) log_2 sum_i 2^{H(T_i)/delta_X(S)}`.
- **GP7 (transport)**: general proof in §5 below; exact instances checked
  for wires, `GHZ_3`, `W`, `Y_3`, `D_2`.
- **GP8**: `delta_X({a,b})=L(theta_a+theta_b)=p_a+p_b=D_ab` and
  `delta_X(J)=L=(D_01+D_02+D_12)/2=W(triangle)`.

On the unit equilateral triangle `D_ij=1`, `p=(1/2,1/2,1/2)`,
`theta=(1/3,1/3,1/3)`, `L=3/2`.  On the equilateral triangle of side `2/3`,
`theta` is again uniform and `L=1`.  The bounded integer scan (1..6, 156
triangle triples) finds 0 failures as a supporting check; the general proof
is the algebraic solve for `p`.

A **4-point star** with center `o` and leaves `0,1,2`, distances
`d(o,i)=p_i`, `d(i,j)=p_i+p_j`, is realized by the 4-party CVZ quantum
functional with weights `(0, p_0/L, p_1/L, p_2/L)` (`delta_X({i})=0` on
singletons and `delta_X(S)=sum_{i in S}p_i` for `|S|>=2`, in particular
`delta_X({o,i})=p_i`); all pair distances and the pseudometric triangle
inequalities hold exactly.  For three positive legs this 4-point metric is
not planar Euclidean: the Cayley–Menger determinant for legs `1`
(`d(o,i)=1`, `d(i,j)=2`) is `-32 != 0`, while all triangle inequalities hold.
So GP8 is a planar Euclidean statement and cannot be imposed on such a star;
the CVZ spectral-space construction still exists.  Degenerate `p_i=0`
reduces to collinear/coincident sites; `D_ab=0` pairs become zero-diameter
pairs with all prices `0`, consistent with GP1–GP4.

### 4.2 Exact CVZ values on `GHZ_3` and `W`

Let `theta=(1/3,1/3,1/3)`.

- **`GHZ_3=|000>+|111>`.** All three one-party normalized marginal spectra
  are `(1/2,1/2)`, entropy `1`.  Identity filters give
  `E_theta(GHZ_3)>=1`.  CVZ Theorem 3.19(5) gives
  `F_theta(GHZ_3) <= prod_{cuts} min{dim V_S,dim V_{S^c}}^{1/3}=2`, so
  `E_theta(GHZ_3)=1`, `F_theta(GHZ_3)=2` (exact, no numerical step).
- **`W=|001>+|010>+|100>`.** Its standard support `{001,010,100}` is free
  (CVZ Definition 4.17: any two points differ in exactly two coordinates).
  By CVZ Theorem 4.20 (`free` + singleton `theta`),
  `rho^theta(W)=E^theta(W)=E_theta(W)`, where `rho^theta` is Strassen's
  logarithmic upper support functional.
  Proposition 2.6: `rho^theta(W)=min_F H_theta(supp_F W)`, with
  `H_theta(Phi)=max_{P in P(Phi)} sum_i theta_i H(P_i)` (Definition 2.2).
  Choosing the standard complete flag gives the downward closure
  `supp_F W = {(0,0,0),(0,0,1),(0,1,0),(1,0,0)}` of the antichain support
  (CVZ Lemma 2.13).  A distribution `P` on it with weights `p_0` at `(0,0,0)`
  and `p_1,p_2,p_3` at the three support points has coordinate marginals
  Bernoulli with parameters `p_3` (party 0), `p_2` (party 1), `p_1`
  (party 2); `p_0` does not enter the marginals.  Hence for uniform `theta`,
  `H_theta(P)=(1/3)(H(p_1)+H(p_2)+H(p_3))` with `p_1+p_2+p_3=1-p_0<=1`.
  Concavity and monotonicity of binary entropy on `[0,1/3]` give
  `H_theta(P) <= h(1/3)=log_2 3 - 2/3`, with equality at uniform `P` on the
  three support points (`p_0=0`).  Hence `rho^theta(W) <= h(1/3)`.
  Proposition 2.14 (lower support functional over flags) and the same
  standard flag maximal-point set `M_F W={001,010,100}` (all three points are
  maximal in the product order; H_theta of the three-point set is `h(1/3)`
  by the same concavity argument) give `rho_theta(W) >= h(1/3)`.  Theorem 2.15 (`rho^theta >= rho_theta`) forces equality
  `E_theta(W)=h(1/3)=log_2 3 - 2/3`.  Exact integer comparison:
  `h(1/3) < 1` iff `log_2 3 - 2/3 < 1` iff `3^3=27 < 32=2^5`.
- **`D_2=1|000>+sqrt(2)|111>`.** `D_2=(diag(1,sqrt(2)) tensor I tensor I)
  GHZ_3`; the local map is invertible over `C`/`R`, giving restriction both
  ways, so every spectral point is `GL`-invariant and
  `F_theta(D_2)=F_theta(GHZ_3)=2`, `E_theta(D_2)=1`.  Exact `Q(sqrt(2))`
  check of the local map passes.

### 4.3 The `B`-matched pair and unconditional separation

For `D_2` and `U_2=W`:
- local dimensions `(2,2,2)`;
- exact one-party marginal spectra `(1/3,2/3)` for `D_2` and `(2/3,1/3)`
  for `U_2` at every party (raw diagonal `(1,2)` and `(2,1)`, trace `3`);
- hence complete labeled bipartition profiles are equal (`B(D_2)=B(U_2)`),
  including all labels, multiplicities and zero eigenvalues (no zeros);
- `D_2` is locally `GL`-equivalent to `GHZ_3`, `U_2` is not: tensor rank
  `R(D_2)=2` (two terms and flattening rank 2), `R(U_2)=3` (upper bound 3
  terms; slice space along party 0 spanned by `M_0=[[0,1],[1,0]]` and
  `M_1=[[1,0],[0,0]]`; `det(alpha M_0+beta M_1)=-alpha^2`, so the rank-one
  elements are exactly the scalar multiples of `M_1`, a 1-dimensional
  locus; a rank-2 decomposition with independent party-0 vectors would span
  the 2-dimensional slice space by two rank-one matrices, contradiction).
  Tensor rank is invariant under invertible local maps.  Local filtering is
  nevertheless still present at the orbit level: `D_2` lies in the `GL`
  orbit of `GHZ_3`; the construction refutes the universal `B -> P_X`
  statement but does not eliminate the local-filtering loophole.

On the unit equilateral Euclidean triangle, `P_theta` from Theorem 7:
```
P_theta(D_2) = L E_theta(D_2) = (3/2)*1 = 3/2,
P_theta(U_2) = L E_theta(W)   = (3/2)*(log_2 3 - 2/3) = (3/2)log_2 3 - 1,
P_theta(D_2)-P_theta(U_2) = 5/2 - (3/2)log_2 3 = (1/2) log_2(32/27) > 0.
```
The sign is exactly `27<32` (no floating point).  On the side-`2/3`
triangle (`L=1`) the values are `1` and `log_2 3 - 2/3`.  Thus `B` does not
determine this admissible geometric price.

**Scope of the refutation.** The statement refuted is the universal
determination assertion within the declared finite-metric axiom class
GP1–GP8: "for every admissible geometric tensor price `P_X`, placement and
geometry, `B(T)=B(S)` implies `P_X(T;x)=P_X(S;x)`".  Our `P_theta` is an
explicit admissible price on a declared finite 3-point Euclidean triangle
satisfying GP1–GP8, including the Euclidean mean-width law on that triangle.
We do **not** claim `P_theta` equals the particular Euclidean spectral-flat
assignment `P_E` of the unverified source Theorem 1.1, nor do we resolve the
actual threshold/value of `P_E` on `D_d/U_d` for `2<=d<=24`.

### 4.4 Balanced blindness (honest negative)

**Theorem 8 (proved).** If `T` is a balanced tripartite complex tensor
(`rho_i(T)=I_{d_i}/d_i` for all parties), then for every cut-probability
`theta`, CVZ's upper bound `F_theta(T) <= prod_i d_i^{theta_i}` is attained
by the identity marginals, so `E_theta(T)=sum_i theta_i log_2 d_i` and
`F_theta(T)=prod_i d_i^{theta_i}`.  Hence every CVZ-induced geometric price
gives the same value to every balanced `B`-matched pair.  Exact checks:
`Y_3=Delta_3` and `U_3=cw_2` both have flat `(1/3,1/3,1/3)` spectra and
`E_theta=log_2 3`; `Delta_4`, `M_2`, `2GHZ`, `3EPR` all have flat
`(1/4,1/4,1/4,1/4)` spectra and `E_theta=2`.  No balanced separation follows.

---

## 5. Transport inequality and ordinary-sum equality

**Theorem 9 (proved).** Every spectral space satisfying GP2–GP4 and tensor
multiplicativity across placements satisfies the transport inequality GP7.
Proof: take `T` placed by `phi` and a diagonal wire `E_{x_i y_i}(q_i)` at
the old and new site of the `i`-th leg; `H(T tensor E)=H(T;phi)+
d(x_i,y_i)log_2 q_i` by tensor multiplicativity and GP1.  Local linear maps
at `x_i` and `y_i` contract the wire with the `q_i`-dimensional leg
(`v_a tensor e_r -> delta_{ar}` and `e_r -> v_r`), producing `T` placed
with the `i`-th leg at `y_i`; monotonicity gives
`H(T;phi') <= H(T;phi)+d log_2 q_i`, and symmetry gives the absolute
value.  Exact checks in `data/results.json`: 7 transport rows (wires
`q=2,3,4`, `GHZ_3`, `W`, `Y_3`, `D_2`) all pass.

**Ordinary-sum equality.** For CVZ factorization, `F_S` is additive, so
`H(sum_i T_i)=delta_X(S) log_2 F_S(sum_i T_i)=delta_X(S) log_2 sum_i
2^{H(T_i)/delta_X(S)}`.  Exact diagonal example: `Delta_J(2) direct-sum 1 =
Delta_J(3)`, both sides `(3/2)log_2 3`; rank direct sums checked for small
matrices.

---

## 6. Prior results preserved and relation to Round 16/17

- **Round-17 balanced lane:** balanced tripartite pairs `Y_3/U_3`,
  `Delta_4/M_2`, `2GHZ/3EPR` matched complete spectra and CVZ blindness are
  independently reproduced exactly; no balanced separation is claimed.
- **Round-17 foundations:** the Euclidean source price separation for
  `D_d/U_d` is conditional and certified only for `d>=25` by the wire-bound
  inequality `d^3>27(d-1)^2`; actual threshold for `P_E` is open in
  `2..24` including `d=3`.  This lane separates `D_2/U_2` at `d=2` only for
  the CVZ-induced admissible price `P_theta`, not for `P_E`; no contradiction.
- **Round-16 cut-collapse / matched-cut obstruction:** for tensors locally
  equivalent to products of shared labels, the Euclidean price is a
  nonnegative linear combination of all-bipartition flattening log-ranks;
  `D_2` is in the shared-label class (locally `GHZ_3`), `W` is not, and
  `P_theta` uses a different spectral point (CVZ, not the source Euclidean
  `F_S`).  The obstruction is unaffected.
- **Round-17 functionals:** the cut-span/reflection dichotomy and
  `M_2`/`Delta_4`, `omega>2` equivalences are untouched; our separation
  pair is non-balanced and non-shared-label-product.
- **Round-17 report open map:** P1 is refined: the universal "every
  admissible geometric price" determination statement is refuted within
  GP1–GP8 by `P_theta`; the source `P_E` determination, balanced versions,
  general non-star finite metrics and whole-Hilbert-space extension remain
  open.  P2 (actual threshold for `P_E`) remains open.

---

## 7. Source audit (exact versions, URLs, theorems)

1. **Christandl–Vrana–Zuiddam, *Universal points in the asymptotic spectrum
   of tensors*,** arXiv:1709.07851v3 (26 May 2018),
   https://arxiv.org/abs/1709.07851v3 and
   https://arxiv.org/html/1709.07851v3 ; J. Amer. Math. Soc. 36(1) (2023)
   31–79, DOI 10.1090/jams/996.  Fetched HTML (26 May 2018 v3) and read:
   - §1.1 items (a)–(d), §1.2: spectral point axioms and the semiring
     `T` of tensor equivalence classes;
   - Introduction & §3: quantum functionals
     `F_theta=2^{E_theta}`, `E_theta=sup_{g_i in GL} sum_i theta(i)
     H(Tr_i(g_1,...,g_k)t)`; lower quantum functional Definition 3.16;
     Example 3.18 `F_theta(<r>)=r`; Lemma 3.22 superadditivity, Lemma 3.23
     supermultiplicativity; Theorem 3.19 properties (monotonicity, bounds);
     Theorem 3.30 `E^theta=E_theta` for singleton `theta`; §3.4 universal
     spectral points;
   - §2.1 Definition 2.2 `H_theta(P)`, `H_theta(Phi)`; Definition 2.5
     complete flags; Proposition 2.6
     `rho^theta(f)=min_F H_theta(supp_F f)`; Theorem 2.4 upper support
     functional properties; §2.2 Definition 2.9, Proposition 2.14
     `rho_theta(f)=max_F H_theta(M_F f)`; Theorem 2.10; Theorem 2.15
     `rho^theta>=rho_theta`;
   - §4.3 Definition 4.17 free support; Theorem 4.20 for free `t` and
     singleton `theta`, `rho^theta(t)=E^theta(t)=E_theta(t)`.
2. **Strassen**, *The asymptotic spectrum of tensors* (1986/1988) and
   *Degeneration and complexity of bilinear maps* (1991): spectral point
   axioms, support functionals, asymptotic spectrum; used via the CVZ
   reconstructions above.
3. **OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors*,**
   November 24, 2026 edition (community-revised citation-only Dec 10, 2026)
   — **unverified preprint; source record only, not assumed as a theorem.**
   Used only for the reconstructed definitions of placement, spectral space,
   normalization on subsets, and the Euclidean mean-width law `W(S)` as the
   declared GP8/open comparison target (see `sources/round17_sources.md`
   R17-S01 and `report_round16.md`).
4. **Repository prior results:** `report_round16.md`,
   `report_round17.md`, `ROUND17_BRIEF.md`, `GOAL_SPEC.md` G12,
   `sources/round17_findings.md`, `sources/round17_sources.md`,
   `experiments/round16_tensor_foundations/notes.md` §1.1,
   `experiments/round17_functionals/notes.md` §1.2/§7,
   `experiments/round17_foundations/notes.md`,
   `experiments/round17_balanced/notes.md` §2–§3.

No broad novelty is claimed for the CVZ axioms/quantum functionals (prior,
peer-reviewed) or for the OpenAI definitions (unverified source record).
The lane's original statements are the exact normalization obstruction and
free models, the realizability criterion/perimeter identity, the explicit
3-point/4-point CVZ construction, the unconditional `D_2/U_2` separation for
`P_theta`, and the exact negative/limited results.

---

## 8. Reproduction, tests, limitations and open gaps

Commands:
```
python3 -m experiments.round17_geoexist.run_all
python3 -m pytest -q tests/test_round17_geoexist.py
```
`run_all.py` writes canonical `data/results.json` and `manifest.json` with
matching SHA-256 hashes of results and lane source files.  The test file
checks schema, manifest hashes, claim table shape, exact `B(D_2)=B(U_2)`,
exact separation sign, exact normalization/entropy identities, free model
inequalities, balanced blindness, realizability/perimeter claims, star
metric/4-point non-planarity, two-party rank checks, transport rows, and
deterministic results hash.

**Open/limiting items (preserved honestly).**
- `P_E` (source Euclidean spectral-flat price) values at `d=2,3` and the
  actual threshold `2..24` remain open/conditional; `P_theta` is not claimed
  to equal `P_E`.
- Extension to every placement in a real Hilbert space / whole Euclidean
  flat and to arbitrary non-star finite metric spaces is open.
- Free semiring models with `sum delta_pairs != 2` or failing `(*)` are
  exact scalar axiom-independence models; realization by a universal
  spectral point on all complex 3-tensors is open.
- Balanced pairs remain unseparated by CVZ quantum functionals.
- Stronger source-specific axioms (CAT(0), crossing, joint convexity) are not
  audited; the unverified OpenAI preprints remain conditional.
