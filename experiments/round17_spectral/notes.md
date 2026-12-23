# Round-17 lane `spectral` — edge rigidity, support/quantum identification, and balanced-pair separation obstructions

Owner: `round17-spectral` · round 17 · prefix `R17SPECTRAL-` · lane directory
`experiments/round17_spectral/` · test file `tests/test_round17_spectral.py`.

Commands:

```bash
python3 -m experiments.round17_spectral.run_all
python3 -m pytest -q tests/test_round17_spectral.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact (`int`, `fractions.Fraction`). No floating
point, randomness, wall clock, or sibling-lane import enters `core.py`,
`data/results.json`, or `manifest.json`. Bounded finite computations support
proofs only and never prove an unbounded or asymptotic statement.

**Startup web-search verification.** A `web_search` call was executed before
any file edit in this worktree. Recorded response id:
`my08xr0nkbmq4s` (query: "quantum functionals tensor rank asymptotic spectrum
support functionals Christandl Vrana Zuiddam"). Additional primary-literature
search response ids used for positioning: `my08yhcrr25btr`,
`my08ybbs98a5w9`. Full URLs and theorem numbers are in Section 12.

Status labels: **proved** (symbolic proof in this file plus exact certificates),
**cited/independently reproduced** (named external theorem with exact version
and theorem number, not reproved here), **conditional** (implication proved
under an explicitly open hypothesis), **open** (not resolved), **refuted**
(explicit counterexample; none in this lane). No broad novelty claim over the
2026 literature is made.

---

## 0. Short verdict

This lane attacks unconditional balanced/intrinsic spectral-point separation
by two genuinely different routes: (i) the **edge/support** route
(Strassen/CVZ support functionals, edge functionals, HN filtrations), and
(ii) **higher-mode / tensor-network** spectral points (non-crossing upper
quantum functionals, laminar-quantum-robust sub-semiring `T_lq`, graph
tensors). It proves sharp obstructions and exact determination results and
constructs **no new universal spectral point** and **no unconditional
balanced separator**. Main results:

1. **Balanced evaluation theorem (Theorem 1).** Every CVZ quantum functional
   is constant on the balanced tripartite locus with fixed local dimensions:
   `F_theta(T) = prod_i d_i^{theta_i}`. Exact certificates cover
   `Delta_3, U_3, A_3 (value 3)`, `Delta_4, M_2 (value 4)`, `Delta_2 (2)`.
2. **Rectangular matrix multiplication is balanced (Theorem 2).** Every
   `<n,m,p>` is balanced with local dimensions `(nm, mp, pn)` and
   `gamma(F_theta) = (theta1+theta3, theta1+theta2, theta2+theta3)`; this
   derives the monomial matrix-multiplication values of quantum/support
   functionals from balanced constancy.
3. **No upper support functional beyond the moment polytope over C (Theorem 3).**
   SDW Theorem I.1 (`zeta^theta = F_theta`) collapses Strassen's upper support
   functionals onto the CVZ quantum simplex. Combined with Theorem 1, all
   support and edge functionals are blind on complex balanced tripartite
   pairs. The edge family is a genuine spectral family over every field
   (ALP Theorem 1.1/Corollary 8.7), but over C adds no separating power.
4. **Edge-rigidity obstruction (Theorem 4).** For any universal spectral point
   `F`, write `gamma(F)=(gamma1,gamma2,gamma3)` with
   `F(<n,m,p>)=n^{gamma1}m^{gamma2}p^{gamma3}` (ALP Proposition 2.3). If any
   `gamma_i(F)=1`, then `F` is an edge support functional (ALP Corollary 8.10
   with Proposition 8.1), hence over C is blind on balanced tripartite pairs.
   Therefore any balanced tripartite separator must satisfy `gamma_i(F)<1` for
   all three `i`, equivalently `F(<n,1,1>), F(<1,n,1>), F(<1,1,n>) < n`. This
   is necessary but not sufficient: all interior quantum functionals also have
   `gamma_i<1` and are still blind.
5. **Sharp diagonal-pair separation criterion (Theorem 5).** For any complex
   3-tensor `T` and `d>=1`, a spectral point separates `T` from `Delta_d` iff
   `Q_tilde(T)<d` or `R_tilde(T)>d`. Hence:
   - `Delta_4` vs `M_2`: spectral separator exists iff `2^omega>4` iff
     `omega>2` (open).
   - `Delta_3` vs `U_3`: every spectral point has value `>=3` since
     `Q_tilde(U_3)=3`; a separator exists iff `R_tilde(U_3)>3`. If
     `R_tilde(U_3)=3` there is no separator; `omega>2` implies
     `R_tilde(U_3)>3` by Alman–Li Theorem 1.2, but the converse
     `R_tilde(U_3)>3 => omega>2` is **not established**. This refines the
     Round-17 `realize` summary wording "Y_3/U_3 only if omega>2".
6. **Interpolation stability (Theorem 6).** Any spectral point `F_t` produced
   by Zuiddam's Theorem 1.3 path interpolation between `f0,f1` satisfies
   `F_t(s) <= f0(s)^{1-t}f1(s)^t`. If `f0(T)=f1(T)=d` and `Q_tilde(T)=d`
   (M_2 with endpoints quantum/gauge value 4; U_3 with value 3), then
   `F_t(T)=d`. The connectedness/interpolation construction cannot yield a
   balanced separator at these tensors.
7. **Boundary-balance rigidity (Theorem 7).** If `d_3=d_1 d_2` (equality in
   the dominant-chamber condition), the balanced locus of dimensions
   `(d1,d2,d3)` is a single local-unitary orbit (canonical tensor
   `sum_{i,j} e_i tensor e_j tensor e_{i,j}`). No B-matched pair exists on the
   boundary chamber.
8. **Graph-tensor reconstruction and higher-mode negatives (Theorem 8).** The
   labelled cut-rank function of a graph tensor determines the weighted graph
   by `log n_{ij} = (log r({i}) + log r({j}) - log r({i,j}))/2`; every graph
   tensor is balanced. Hence no B-matched pair of distinct graph tensors
   exists, so the laminar quantum functionals on the `T_lq` sub-semiring
   (Botero et al.) cannot separate a graph-tensor B-matched pair. For `k=3`,
   non-crossing upper quantum functionals collapse to CVZ quantum functionals
   (blind). For `d>=4` modes genuinely new spectral points provably exist
   (ALP Proposition 1.9/Theorem 3.22; Botero et al. Theorems 3.1/3.14), but no
   balanced B-matched separator is obtained from them here.
9. **Conditional quantum-simplex determination.** If every universal spectral
   point on complex 3-tensors is a CVZ quantum functional `F_theta`, then all
   balanced tripartite pairs with equal local dims are unseparated,
   `omega=2`, and `R_tilde(U_3)=3`. Conversely, any balanced tripartite
   spectral separator refutes the quantum-simplex conjecture.

All open problems are preserved in Section 11 and in claim `R17SPECTRAL-10`.

---

## 1. Definitions and exact encoding

Let `k>=2` and `T in V_1 tensor ... tensor V_k`. For a rational real tensor,
`P_A(T) = Tr_{A^c}|T><T|` and `rho_A(T) = P_A(T)/<T,T>`, where `A` is a
nonempty proper subset of `[k]`; for a pure state `rho_{A^c}` has the same
nonzero spectrum as `rho_A`.

- **Balanced.** `T != 0` is balanced when `rho_i(T) = I_{d_i}/d_i` for every
  single party `i = 1..k`. It is necessary that `d_i <= prod_{j != i} d_j`.
- **Complete labelled bipartition profile `B(T)`.** Exact spectra of `rho_A`
  for every nonempty proper cut `A` (including multiplicities, zeros and
  labels). For rational tensors the exact encoding is the normalized
  characteristic polynomial of the Gram matrix `G_A = M_A M_A^T` of the
  flattening across `A`.
- **Diagonal unit tensor.** `Delta_d = <d> = sum_{i=1}^d e_i tensor e_i tensor e_i`.
- **Rectangular matrix multiplication tensor (ALP Sec. 2.3).**
  `<n,m,p> = sum_{i=1}^n sum_{j=1}^m sum_{k=1}^p x_{ij} y_{jk} z_{ki}` with
  local dimensions `(n*m, m*p, p*n)`.
- **Spectral point (Strassen; CVZ Sec. 1.2).** Nonnegative functional
  `F` with `F(<n>) = n`, monotone under restriction, multiplicative under
  tensor product, additive under direct sum. In particular `F(Delta_d)=d` and
  `F(cT)=F(T)` for nonzero scalars `c`.
- **CVZ quantum functionals.** For a probability distribution `theta` on
  bipartitions, `H_theta(psi) = sum_{b} theta(b) H(Tr_b |psi><psi|/<psi|psi|>)`
  (CVZ Definition 3.15), `E_theta(t) = sup_{g in GL} H_theta(g t)`
  (CVZ Definition 3.16), `F_theta(t)=2^{E_theta(t)}`. For `theta` supported on
  singleton cuts, `F^theta=F_theta` is a universal spectral point (CVZ
  Theorem 3.30, Corollary 3.31). For `k=3` every bipartition is a singleton
  cut, so `P_s^3 = P_lam^3 = P^3`.
- **Strassen upper support functional.**
  `zeta^theta(t) = min_g max_{p in Omega(g t)} 2^{sum_i theta_i H(p_i)}`
  (ALP eq. (3); CVZ Sec. 2). Over C, `zeta^theta = F_theta` for all tensors and
  all `theta` (SDW Theorem I.1).
- **Matrix-multiplication exponent vector.** For any spectral point `F` there
  are unique `gamma_i = gamma_i(F) in [0,1]` with
  `F(<n,m,p>) = n^{gamma1} m^{gamma2} p^{gamma3}` for all `n,m,p>=1`
  (Strassen Proposition 4.3 as in ALP Proposition 2.3 and Fact 2.5).
- **Asymptotic rank/subrank.** `R_tilde(T)=lim R(T^{otimes n})^{1/n}`,
  `Q_tilde(T)=lim Q(T^{otimes n})^{1/n}`; over universal spectral points
  `Q_tilde = min_F F` and `R_tilde = max_F F` (CVZ Proposition 1.6).

---

## 2. Theorem 1 — balanced evaluation of the CVZ quantum simplex

**Theorem 1.** Let `T` be a complex balanced tripartite tensor with local
dimensions `d=(d0,d1,d2)` (so `d_i <= d_j d_k` for each `i`). Then for every
probability distribution `theta` on bipartitions of `[3]`:

```
E_theta(T) = E^theta(T) = sum_{i=0}^2 theta_i log_2 d_i,
F_theta(T) = 2^{E_theta(T)} = prod_i d_i^{theta_i}.
```

*Proof.* For `k=3` every bipartition is `{j}|{k,l}`, and for a pure tensor the
two sides have equal nonzero spectra, so all three cut-marginal entropies at
the identity filter equal `H(rho_j(T)) = log_2 d_j` because `rho_j=I_{d_j}/d_j`.
This gives the lower bound `E_theta(T) >= sum_i theta_i log_2 d_i`. CVZ
Theorem 3.19(5) gives the upper bound
`F_theta(T) <= prod_i min{d_i, d_j d_k}^{theta_i} = prod_i d_i^{theta_i}`
by the dominant-chamber inequalities. CVZ Theorem 3.30 gives `E^theta=E_theta`
for singleton-supported `theta` (all of `P^3`). ∎

*Exact certificates (`results.json: definitions.balanced_quantum_constancy,
tensor_catalog, profile_equalities`).*

- `Delta_3, U_3, A_3`: dims `(3,3,3)`; norms `3,6,6`; one-party Grams
  `3 I_3, 2 I_3, 2 I_3` (normalized `I_3/3`); all 6 cuts flat rank 3 with
  normalized eigenvalue `1/3`; normalized singleton characteristic polynomial
  `t^3 - t^2 + t/3 - 1/27`. All three have identical complete labelled
  bipartition profile, and every `F_theta` takes value `3`.
- `Delta_4, M_2`: dims `(4,4,4)`; norms `4,8`; one-party Grams `4 I_4, 2 I_4`
  (normalized `I_4/4`); all 6 cuts flat rank 4 with normalized eigenvalue
  `1/4`; normalized singleton characteristic polynomial
  `t^4 - t^3 + 3t^2/8 - t/16 + 1/256`; every `F_theta` takes value `4`.
- `Delta_2`: value `2`.
- All rational `theta` samples (denominator 3/6, including edge and interior)
  have exact exponent sum `1`; the balanced value is independent of the tensor
  within fixed local dimensions.

**Consequence.** Every `F_theta` is constant on the entire balanced tripartite
locus at fixed local dims; no CVZ quantum functional separates any B-matched
balanced tripartite pair. In particular `Delta_3/U_3/A_3` and `Delta_4/M_2`
are invisible to the whole quantum simplex.

---

## 3. Theorem 2 — rectangular matrix multiplication is balanced; `gamma(F_theta)`

**Theorem 2.** For all `n,m,p >= 1`, the tensor `<n,m,p>` is balanced with
local dimensions `(nm, mp, pn)`; its one-party Gram scalar coefficients are
`p, n, m`. Consequently every CVZ quantum functional (and, via SDW Theorem
I.1, every Strassen upper support functional over C) satisfies

```
F_theta(<n,m,p>) = (nm)^{theta1}(mp)^{theta2}(pn)^{theta3}
                 = n^{theta1+theta3} m^{theta1+theta2} p^{theta2+theta3}.
```

Hence `gamma(F_theta) = (theta1+theta3, theta1+theta2, theta2+theta3)`.

*Proof.* Fixing the first mode index `(i,j)` of `<n,m,p>`, as `k` varies over
`[p]` the nonzero entries have distinct columns `((j,k),(k,i))`, giving
`p` nonzeros per row and zero overlap between distinct rows; thus
`P_0 = p I_{nm}` and `Tr P_0 = nmp = ||T||^2`, so `rho_0 = I_{nm}/(nm)`.
Similarly `P_1 = n I_{mp}`, `P_2 = m I_{pn}`. The value formula is Theorem 1
with `d_0=nm, d_1=mp, d_2=pn`. ∎

*Exact certificates (`mm_balanced_gamma`).* Eight triples
`(2,2,2),(2,1,1),(1,2,1),(1,1,2),(2,2,1),(2,1,2),(1,2,2),(2,3,2)` verified
balanced with exact Gram coefficients; all exact `gamma` matches hold.
Special cases `<n,1,1>` (dims `(n,1,n)`), `<1,n,1>` (dims `(n,n,1)`),
`<1,1,n>` (dims `(1,n,n)`) are balanced boundary tensors with values
`n^{gamma1}`, `n^{gamma2}`, `n^{gamma3}`.

This derives (for quantum/support points) the edge formula
`zeta^(rho,1-rho,0)(<E,H,L>) = E^rho H L^{1-rho}` stated in ALP eq. (2) /
Theorem 1.2 and Corollary 8.7, without needing the HN formula.

---

## 4. Theorem 3 — support/edge functionals and no support beyond moment polytopes over C

**Theorem 3.**

1. (SDW Theorem I.1) For every complex tensor `t` and every `theta in Theta`,
   `zeta^theta(t) = F_theta(t)`. Hence Strassen's upper support functionals
   are universal spectral points over C and coincide with the quantum
   simplex.
2. (ALP Theorem 1.1/Corollary 8.7) Over every field and every edge parameter
   `theta in Theta_(kappa)` (`theta_kappa=0`), `zeta^theta` is a universal
   spectral point; on `theta=(rho,1-rho,0)` its value is
   `sum_u n_u^rho m_u^{1-rho}` from the HN filtration (ALP Theorem 1.2 /
   Corollary 8.8), and it is characterized by
   `zeta^theta(T) = sup{ zeta^theta(<E,H,L>)^{1/N} : T^{otimes N} >= <E,H,L> }`
   (ALP Theorem 1.5 / Corollary 8.9).
3. Over C, combining (1) and Theorem 1: every upper support functional and
   every edge support functional is constant on the balanced tripartite locus
   at fixed local dimensions; none separates a balanced tripartite pair. In
   particular, there is no "upper support functional beyond the moment polytope"
   inside Strassen's `theta`-family over C. For `Delta_3/U_3/A_3` all values
   are `3`; for `Delta_4/M_2` all values are `4`.
4. For `k>=4` modes, SDW's theorem applies to the singleton-supported support
   functionals; non-singleton bipartition upper quantum functionals are a
   different construction (Section 9) and are not Strassen support
   functionals.

*Honest eligibility note.* Statement 1 relies on the 2026 preprint SDW
Theorem I.1 (FOCS 2026); before it, `zeta^theta=F_theta` was known only for
oblique/free tensors (CVZ). Statement 2 is ALP's algebraic theorem and holds
over any field. No balanced blindness over positive-characteristic fields is
claimed.

*Exact checks (`gamma_edge`).* Rational simplex grid denominator 6: 28
points, 0 violations of `0<=gamma_i<=1`, `sum gamma=2`, and the equivalences
`gamma1=1 <=> theta2=0`, `gamma2=1 <=> theta3=0`, `gamma3=1 <=> theta1=0`.
There are 18 boundary grid points and 10 strictly interior points; every
strictly interior point has all `gamma_i<1`. Exact integer comparisons
`n^p < n^q` hold for all strict interior samples (`n=2..5`).

---

## 5. Theorem 4 — edge-rigidity obstruction for balanced separators

**Theorem 4.** Let `F` be a universal spectral point on 3-tensors over a
field, with `gamma(F)=(gamma1,gamma2,gamma3) in [0,1]^3` from ALP Proposition
2.3. If `gamma_i(F)=1` for some `i`, then `F` is an edge support functional
`zeta^theta` for some `theta` on the corresponding edge (coordinate
permutation of ALP Proposition 8.1 + Corollary 8.10/Theorem 1.6). Over `C`,
Theorem 3 then makes `F` constant on the balanced tripartite locus at fixed
local dims. Therefore:

> If `F` separates two complex balanced tripartite tensors with the same local
> dimensions, then `gamma_i(F) < 1` for all `i=1,2,3`, equivalently
> `F(<n,1,1>), F(<1,n,1>), F(<1,1,n>) < n` for every `n>=2`.

*Proof.* By ALP Proposition 2.3 and Fact 2.5, `gamma(F)` is unique and lies in
`[0,1]^3`; monotonicity gives `F(<n,1,1>) = n^{gamma1} <= F(<n>) = n`, so
`F(<n,1,1>)<n` for `n>=2` iff `gamma1<1`. If `gamma2=1`, then
`F(<1,n,1>) = n^{gamma2} = n` for all `n>=1`, so ALP Corollary 8.10 yields
`rho in [0,1]` with `F = zeta^(rho,1-rho,0)`; over C this equals
`F_(rho,1-rho,0)` (SDW Theorem I.1), and Theorem 1 evaluates it as
`d_0^rho d_1^{1-rho}`, independent of the balanced tensor `T` with those dims.
The other coordinates follow by permuting legs. ∎

*Why this is sharp but not sufficient.* The condition `gamma_i(F)<1` is
necessary for separation but not sufficient. For example, every strictly
interior CVZ quantum functional `F_theta` has all `gamma_i<1` and nevertheless
is blind on balanced pairs (Theorem 1). The theorem rules out the entire
edge/support approach and any spectral point with an edge-normalized
coordinate; it does not rule out interior non-quantum points (which is the
open problem).

---

## 6. Theorem 5 — diagonal-pair separation criterion; `omega` and `R_tilde(U_3)`

**Theorem 5.** Let `T` be a complex 3-tensor and `d>=1`. Then:

1. `F(Delta_d)=d` for every universal spectral point `F`.
2. There exists a universal spectral point `F` with `F(T) != d` iff
   `Q_tilde(T) < d` or `R_tilde(T) > d`.
3. Consequently no universal spectral point separates `T` and `Delta_d` iff
   `Q_tilde(T) = R_tilde(T) = d` (when the min and max are attained).

*Proof.* (1) is the normalization axiom. (2) follows from Strassen/CVZ
Proposition 1.6: `Q_tilde(T)=min_F F(T)` and `R_tilde(T)=max_F F(T)` over
universal spectral points, with compactness of the spectrum ensuring the extrema
are attained; if `Q_tilde<d` the minimizer differs from `d`, if
`R_tilde>d` the maximizer differs; conversely if all `F(T)=d` then min=max=d.
∎

**Specialization A (`Delta_4` vs `M_2`).** `Q_tilde(M_2)=4` (Strassen 1987
Theorem 6.6, `Q_tilde(<n,n,n>)=n^2`, as cited in ALP Fact 2.5) and
`R_tilde(M_2)=2^omega` (Strassen 1988). Every spectral point satisfies
`F(M_2)>=4=F(Delta_4)`. By Theorem 5(2), a spectral separator exists iff
`R_tilde(M_2)>4` iff `2^omega>4` iff **`omega>2`** (open). Exact arithmetic:
`2^2=4`.

**Specialization B (`Delta_3` vs `U_3`).** `Q_tilde(U_3)=3` (tight `D_(1,1,1)`
model; Strassen 1991 / CVZ Theorem 4.4, Corollary 4.5; Round-17 `cw` claim
CW07). `R_tilde(U_3)` is open in `[3, 3931/1000)` (flattening lower 3;
Alman–Li Theorem 1.3 upper `<3.931`, sharpenable from Table 1 to `3.930872`).
Exact arithmetic: `3000<3931<4000`. `Q_tilde(U_3)=3` is imported from the
`round17_cw` lane's verified `U_3 ~ D_{(1,1,1)}` isomorphism and tightness
argument (`U_3`'s standard support is not tight); it is not reproved here.
Every spectral point has `F(U_3)>=3=F(Delta_3)`, so a spectral separator
exists iff **`R_tilde(U_3)>3`**.

- If `R_tilde(U_3)=3`, no separator exists.
- `omega>2` implies `R_tilde(U_3)>3`: Alman–Li Theorem 1.2 (Coppersmith–
  Winograd §11) proves `R_tilde(cw_2)=3 => omega=2`; its contrapositive is
  `omega>2 => R_tilde(cw_2)!=3`, and since `R_tilde>=3`, `R_tilde>3`.
- **Converse not established.** An implication `R_tilde(U_3)>3 => omega>2` is
  not known from the cited literature. Thus "Y_3/U_3 only if omega>2" in the
  Round-17 `realize` summary should be read as "the currently known sufficient
  condition is `omega>2`"; the exact separator condition is
  `R_tilde(U_3)>3`. We do not claim `omega>2` or any implication beyond
  Alman–Li Theorem 1.2.

*Exact certificates (`diagonal_pair_separation`).* Flattening ranks: `M_2` all
4, `Delta_4` all 4, `U_3` all 3, `Delta_3` all 3. All integer comparisons
hold.

---

## 7. Theorem 6 — interpolation stability of balanced blindness

**Theorem 6.** Let `f0,f1` be universal spectral points on complex 3-tensors.
Let `A` be multiplicatively closed, containing all positive integers, such that
the semiring is `A`-decomposable and the pair `(f0,f1)` has the `A`-cover
property of Zuiddam Theorem 1.3. For `t in [0,1]`, let `F_t` be the
interpolating spectral point

```
F_t(s) = sup{ (f0(a)^{1-t} f1(a)^t)^{1/n} : n>=1, a in A, a <= s^{otimes n} }.
```

Then:

1. `F_t(s) <= f0(s)^{1-t} f1(s)^t` for every tensor `s`.
2. If `T` is a complex balanced tripartite tensor with equal local dims `d`,
   `f0(T)=f1(T)=d`, and `Q_tilde(T)=d`, then `F_t(T)=d` for every `t`.

*Proof.* (1) Monotonicity gives `f0(a) <= f0(s^{otimes n}) = f0(s)^n` and
`f1(a) <= f1(s)^n`; taking roots and supremum yields the inequality. (2)
`F_t` is a spectral point (Zuiddam Theorem 1.3), so
`F_t(T) >= Q_tilde(T)=d` by CVZ Proposition 1.6. From (1),
`F_t(T) <= d^{1-t} d^t = d`. Hence equality. ∎

**Applications.**

- `T=M_2`: `Q_tilde(M_2)=4`. Every CVZ quantum functional `F_theta` and every
  flattening rank takes value 4 at `M_2` (Theorem 1 and exact catalog). Hence
  every interpolation path from any such endpoint pair has value 4 at `M_2`:
  it cannot separate `M_2` from `Delta_4`.
- `T=U_3`: `Q_tilde(U_3)=3`. Same endpoints give value 3 at `U_3`; no
  interpolation-path spectral point separates `U_3` from `Delta_3`.
- More generally, any finite chain of interpolations starting from spectral
  points all taking value `d` at a tensor `T` with `Q_tilde(T)=d` stays at
  value `d`.

Exact rational checks (`interpolation_stability`): for
`t in {0,1/4,1/3,1/2,2/3,3/4,1}`, `2(1-t)+2t=2` and `(1-t)+t=1`.

*Scope.* This theorem covers the interpolation construction only; it does not
classify arbitrary spectral points and does not prove that no balanced
separator exists.

---

## 8. Theorem 7 — boundary balance rigidity (single LU orbit)

**Theorem 7.** Let `T` be a balanced tripartite tensor with local dimensions
`d=(d1,d2,d3)` and suppose equality holds in a dominant-chamber inequality,
say `d3 = d1 d2`. Then `T` is local-unitary (up to nonzero scalar) equivalent
to the canonical tensor

```
T_can = sum_{a=0}^{d1-1} sum_{b=0}^{d2-1} e_a tensor e_b tensor e_{a*d2+b}.
```

In particular, the balanced locus of dimensions `(d1,d2,d1 d2)` is a single
local-unitary orbit; all such tensors have the same complete labelled
bipartition profile, and no B-matched separation exists there.

*Proof.* The third flattening `M_3: C^{d3} -> C^{d1} tensor C^{d2}` of a
balanced `T` satisfies
`M_3^dagger M_3 = P_3(T) = (||T||^2/d3) I_{d3}` (equivalently `M_3 M_3^dagger` for square `M_3`). Since `d3=d1 d2`, `M_3` is
square and `M_3` is `sqrt(||T||^2/d3)` times a unitary `U`. Applying the
scaled unitary `U^dagger` on party 3 gives `(d3/||T||^2)^{1/2} M_3 M_3^dagger
= I`, i.e. the canonical tensor up to scalar. The first two party marginals are
then forced to be maximally mixed. ∎

*Exact certificates (`boundary_rigidity`).* Canonical boundary tensors with
dims `(2,2,4),(2,3,6),(3,2,6),(3,3,9)` are balanced. For `(2,2,4)`, the
rational Hadamard matrix
`H=[[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]]` has `det H=-16` and
`H H^T = H^2 = 4I`; applying `I tensor I tensor H` maps the canonical tensor to
another balanced tensor, and applying `I tensor I tensor (H/4)` returns the
canonical tensor exactly.

**Interpretation.** Balanced tripartite pairs can only exist in the strict
interior `d_i < d_j d_k` for all `i` (e.g. `(3,3,3)` and `(4,4,4)`). The
boundary `(2,2,4)` family mentioned in exploratory work is degenerate and
cannot provide a counterexample.

---

## 9. Theorem 8 — graph tensors, laminar `T_lq` negative, non-crossing collapse, higher modes

### 9.1 Graph-tensor reconstruction and balancedness

For a weighted simple graph `G` on `[k]` with positive integer edge weights
`n_e` (weight 1 for absent edges), the graph tensor is the product over edges
of EPR pairs `sum_{x=1}^{n_e} e_x tensor e_x` with legs grouped at vertices;
vertex `i` has dimension `d_i = prod_{e incident i} n_e` and the tensor has
`prod_e n_e` unit entries.

**Theorem 8A.** (i) Every graph tensor is balanced:
`rho_i = I_{d_i}/d_i` because each incident EPR contributes a maximally mixed
factor and each non-incident edge traces out. (ii) The flattening rank across a
cut `S` is `r(S) = prod_{e in delta(S)} n_e`, and the cut marginal is flat with
normalized eigenvalue `1/r(S)`. (iii) For every pair `i<j`,

```
log n_{ij} = ( log r({i}) + log r({j}) - log r({i,j}) ) / 2.
```

Thus the labelled cut-rank function `r` determines the weighted graph and the
graph tensor. Consequently **no B-matched pair of distinct graph tensors
exists**.

*Proof of (iii).* In a cut `S`, an edge contributes to `r(S)` iff it crosses
`S`. In `log r({i}) + log r({j}) - log r({i,j})`, edge `ij` is counted twice
(in singleton cuts, not in the pair cut), every edge incident to exactly one
of `i,j` and to a vertex outside `{i,j}` is counted once in a singleton and
once in the `{i,j}` cut and cancels, and edges disjoint from `{i,j}` are absent
from all three terms. Hence the expression equals `2 log n_{ij}`. ∎

*Exact certificates (`graph_tensor_reconstruction`).* Reconstruction with
integer log-weights on the unit 4-cycle, a weighted `K4`, and a weighted `K5`
pattern: 0 violations, recomputed cut functions equal. Explicit 4-cycle graph
tensor (`n_e=2`): dims `(4,4,4,4)`, `norm_sq=16`, balanced; all 14 cut ranks
match the formula (singletons and aligned 2|2 cuts rank 4; crossing 2|2 cuts
`{0,2}|{1,3}` and `{1,3}|{0,2}` rank 16) and all cut spectra are flat.

**Negative consequence for `T_lq`.** Botero et al. prove that all graph tensors
lie in the laminar-quantum-robust sub-semiring `T_lq` and that laminar quantum
functionals are spectral points on `T_lq` different from singleton ones after
groupings. Since graph tensors form no B-matched pairs, these new spectral
points cannot produce an unconditional balanced graph-tensor B-matched
separation. This is an honest negative, not a claim that `T_lq` has no other
balanced pairs.

### 9.2 Non-crossing upper quantum functionals on tripartite tensors

Zuiddam Theorem 1.9 proves that for any pairwise non-crossing (laminar) family
`B` of bipartitions and every probability distribution `theta` on `B`, the
upper quantum functional `F^theta` is a spectral point of complex `k`-tensors,
and is the largest spectral point `<= prod_{b in B} R_b^{theta(b)}`.

For `k=3`, `P_s^3 = P_lam^3 = P^3` (all three bipartitions are singleton
cuts); hence **every non-crossing upper quantum functional on 3-tensors is a
CVZ quantum functional** `F_theta`, and Theorem 1 makes it blind on balanced
tripartite pairs. Exact enumeration (`noncrossing_counts`): for `k=3` there are
3 bipartitions, 0 crossing pairs, 8 laminar subsets; for `k=4` there are 7
bipartitions, 3 crossing pairs, 64 laminar subsets and 64 non-laminar subsets
(so laminarity is a genuine restriction only for `k>=4`).

### 9.3 Higher-mode spectral points beyond quantum

Over complex tensors of order `d>=4`, genuinely new spectral points provably
exist:

- ALP Proposition 1.9/Theorem 3.22: asymptotic multilinear commutative rank is
  a minimization of spectral points (Corollary 1.8) and its minimization set is
  not contained in the quantum functionals even after grouping modes; hence
  there exists `phi in Z \ Q` needed for `CR~_{1,2}` on the 4-mode tensor
  `T_{p,q}`.
- Botero et al. Theorem 3.1/3.14: for every non-singleton laminar `theta`, the
  upper and lower quantum functionals disagree on some tensor, the lower is not
  universal, and upper functionals are spectral on `T_lq` and extend to
  universal spectral points by Strassen's extension theorem.

These are cited existences of non-quantum higher-mode points. In this lane
they do not produce a balanced B-matched separator: the known witness tensors
`T_{p,q}`, `Q_gamma`, `W_4` are not shown to belong to a B-matched balanced
pair, and non-crossing upper quantum functionals remain uncomputed on the
4-party balanced B-matched pairs `D4/Q8` and `OA/AME(4,4)`. This is recorded as
open, not as a no-go theorem.

---

## 10. Conditional Theorem 9 — quantum simplex determines balanced blindness

**Conditional Theorem 9 (quantum-simplex hypothesis QS).** Suppose every
universal spectral point on complex 3-tensors is a CVZ quantum functional
`F_theta` for some `theta in Theta`. Then:

1. Every complex balanced tripartite pair with equal local dimensions has equal
   value under every universal spectral point (Theorem 1); no spectral-point
   or GP1-GP7 finite-metric price separates such a pair.
2. `omega=2`: `R_tilde(M_2)=max_theta F_theta(M_2)=4=Q_tilde(M_2)`, hence
   `2^omega=4`.
3. `R_tilde(U_3)=max_theta F_theta(U_3)=3`, so no separator exists for
   `Delta_3/U_3`; in particular `R_tilde(U_3)=3`.
4. Conversely, any balanced tripartite pair separated by a universal spectral
   point refutes QS.

*Proof.* All items follow from Theorems 1 and 5 and CVZ Proposition 1.6. ∎

This is a conditional determination theorem, not a proof of QS. It isolates the
exact logical cost of the balanced/separation programme: a balanced
tripartite separator is equivalent to a refutation of the quantum-simplex
hypothesis; for the specific pair `Delta_4/M_2` it is equivalent to `omega>2`.

---

## 11. Attempts, honest negatives, and open problems

**Approaches investigated and their outcomes.**

- *Edge functionals (CVZ/Strassen).* Completely rigid over C: support =
  quantum (SDW Theorem I.1), edge support functionals are a subfamily of the
  quantum simplex over C (ALP Theorem 1.1/Corollary 8.7), hence blind on
  balanced pairs. Edge-normalized spectral points are characterized by
  `gamma_i=1` and cannot separate balanced pairs (Theorem 4). Negative result
  established.
- *Upper support functionals beyond moment polytopes.* Over C no such functions
  exist inside Strassen's `theta`-family because `zeta^theta=F_theta` (SDW
  Theorem I.1). Over arbitrary fields edge support functionals are new
  algebraic points (ALP), but they are not used here for balanced separation
  over C; balanced blindness over positive characteristic is not claimed.
- *Interpolation/path constructions (Zuiddam).* Any interpolated spectral
  point is bounded by `f0^{1-t}f1^t` and is forced to equal `d` at tensors with
  `Q_tilde=d` and endpoint value `d` (Theorem 6). The connectedness proof does
  not yield a balanced separator at `M_2` or `U_3`.
- *Boundary dimensions.* Numerically tempting `(2,2,4)` balanced families
  collapse to a single LU orbit (Theorem 7); only strict interior dims can host
  B-matched pairs.
- *Higher-mode / non-crossing / graph-tensor points.* Non-crossing collapses to
  CVZ for `k=3`; graph tensors are determined by `B` so no graph-tensor pair
  exists; higher-mode non-quantum points exist but no balanced B-matched
  separator is obtained.
- *New universal spectral point.* None constructed. Any such point separating
  a balanced tripartite pair would imply `Q_tilde(T)<d` or `R_tilde(T)>d`; for
  `Delta_4/M_2` it would prove `omega>2`, and for `Delta_3/U_3` it would prove
  `R_tilde(U_3)>3`. Neither is proved.

**Open problems (preserved).**

1. `omega>2` (equivalently by Theorem 5 a spectral separator for
   `Delta_4/M_2`).
2. Exact `R_tilde(U_3)` in `[3, 3931/1000)` and whether `R_tilde(U_3)>3`
   (equivalently a spectral separator for `Delta_3/U_3`). Whether
   `R_tilde(U_3)>3 => omega>2` is open.
3. The quantum-simplex conjecture: does the CVZ quantum simplex exhaust the
   asymptotic spectrum of complex 3-tensors? Equivalent to no balanced
   tripartite separator existing at all (Conditional Theorem 9).
4. Existence of a non-quantum spectral point on the 4-party balanced
   B-matched pairs `D4/Q8` and `OA/AME(4,4)`; whether non-crossing upper
   quantum functionals (or laminar `T_lq` points) separate them.
5. Whether the Round-16/Euclidean continuum spectral point can be extended
   from the finite 3-point metric prices of round17_realize, and whether its
   value on `M_2` or `U_3` would force `omega>2`.
6. Exact non-crossing/laminar upper quantum functional values on balanced
   4-party tensors with non-flat crossing cuts (e.g. 4-cycle graph tensor has
   crossing pair rank 16; no comparisons attempted).

**Honest scope.** Finite checks (local dims <= 4, theta grid denominator 6,
`t` grid, graph tensors `k<=5`, tensor support <= 16) are certificates and
samples only. They do not prove any all-`n`, asymptotic, or spectral-point
classification statement, and they do not resolve items 1–6.

---

## 12. Sources with exact versions, URLs, theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (2018-05-26); J. Amer.
   Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996. URL
   <https://arxiv.org/abs/1709.07851> (read via
   <https://ar5iv.labs.arxiv.org/html/1709.07851>). Used: Definition 3.3,
   Definition 3.15, Definition 3.16, Theorem 3.19(5), Theorem 3.30,
   Corollary 3.31, Proposition 1.6, Example 3.18, Theorem 4.4/Corollary 4.5
   (tight tensor `Q_tilde` formula, cited via Round-17 `cw` CW07).
2. **K. Sakabe, M. L. Doğan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2026-10-02),
   FOCS 2026.
   URL <https://arxiv.org/abs/2601.21553>. Used: **Theorem I.1**
   (`F_theta(t)=zeta^theta(t)` for every tensor and `theta in Theta`).
   Unrefereed preprint; theorem statement read from the arXiv HTML.
3. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (2026-09-27), FOCS 2026. URL
   <https://arxiv.org/abs/2604.01386>. Used: **Theorem 1.1** (see
   Corollary 8.7: edge support functionals universal over any field);
   **Theorem 1.2** (see Corollary 8.8: HN formula
   `zeta^(rho,1-rho,0)(T)=sum_u n_u^rho m_u^{1-rho}`); **Theorem 1.5** (see
   Corollary 8.9: matrix multiplication extraction characterization);
   **Theorem 1.6** (see Corollary 8.10: `phi(<1,n,1>)=n` for all `n>=1`
   implies `phi=zeta^(rho,1-rho,0)`); **Proposition 2.3** (unique `gamma(phi)`
   with `phi(<n,m,p>)=n^{gamma1}m^{gamma2}p^{gamma3}`; cites Strassen 1988
   Proposition 4.3); **Fact 2.5** (`Delta_MM subset [0,1]^3`, min
   `gamma1+gamma2+gamma3=2`, max `omega`); **Proposition 8.1**
   (`gamma2=1 => gamma1+gamma3=1`); **Proposition 1.9/Theorem 3.22**
   (higher-mode spectral points beyond quantum functionals exist for `d>=4`).
   Primary source for edge formulas and rigidity used in Theorems 3–5.
4. **P. Vrana and J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (2026-11-25; 25 November 2026). URL <https://arxiv.org/abs/2611.34664>.
   Used: **Theorem 1.1** (path-connectedness/contractibility), **Theorem 1.3**
   (interpolation spectral point `F_t^{f0}`), **Theorem 1.8** (quantum
   functional uniqueness on jointly irreducible tensors), **Theorem 1.9**
   (non-crossing upper quantum functionals are spectral points), footnote 5 /
   Section 1.4 (`P_s^3 = P_lam^3 = P^3`).
5. **N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**,
   *On quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (2026-09-18). URL <https://arxiv.org/abs/2604.18283>. Used: **Theorem 3.1**
   (upper/lower quantum functionals disagree for `theta in P_lam \ P_s`),
   **Theorem 3.14** (lower quantum functional not universal for non-singleton
   `theta`), **Section 1.2 / Proposition 4.2** (`T_lq` includes graph tensors
   and `W_4`; laminar quantum functionals are spectral on `T_lq` and differ
   from singleton ones even after groupings), footnote 5 (`P_s^3=P_lam^3=P^3`).
6. **J. Alman, B. Li**, *Asymptotic Rank Speedup Theorems, Revisited*,
   arXiv:2605.21738v2 (2026-09-23), CCC 2026, LIPIcs vol. 383 art. 36,
   DOI 10.4230/LIPIcs.CCC.2026.36. URL <https://arxiv.org/abs/2605.21738>.
   Used: **Theorem 1.2** (`R_tilde(cw_2)=3 => omega=2`), **Theorem 1.3**
   (`R_tilde(cw_2)<3.931`).
7. **V. Strassen**, *Relative bilinear complexity and matrix multiplication*,
   J. Reine Angew. Math. 375/376 (1987) 406–443; *The asymptotic spectrum of
   tensors*, J. Reine Angew. Math. 384 (1988) 102–152; *Degeneration and
   complexity of bilinear maps*, J. Reine Angew. Math. 413 (1991) 127–180.
   DOI 10.1515/crll.1988.384.102. Used via ALP/CVZ/Round-17 source audit:
   Strassen 1987 Theorem 6.6 (`Q_tilde(<n,n,n>)=n^2`), Strassen 1988
   Proposition 4.3 (`gamma(phi)`), `2^omega=R_tilde(<2,2,2>)`, support
   functionals (1991).
8. **A. Wigderson, J. Zuiddam**, *Asymptotic spectra: theory, applications and
   extensions* (2025 draft / Bull. AMS 2026, DOI 10.1090/bull/1880). URL
   <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>.
   Used only as secondary context for `Q_tilde(M_2)=4` and
   `R_tilde(M_2)=2^omega`; primary attribution remains Strassen 1987/1988.
9. **Round-17 sibling context (parsed as committed claims only, no imports)**:
   `experiments/round17_balanced/claims.tsv` (claims 05,07,11),
   `experiments/round17_functionals/claims.tsv` (claims 04,05,13),
   `experiments/round17_cw/claims.tsv` (CW06, CW07),
   `experiments/round17_realize/claims.tsv` (claims 01–07).

---

## 13. Reproduction and test coverage

```bash
python3 -m experiments.round17_spectral.run_all
python3 -m pytest -q tests/test_round17_spectral.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic `data/results.json` and `manifest.json`
(SHA-256 of results and all owned source files, including `notes.md`,
`claims.tsv`, and `tests/test_round17_spectral.py`). The test suite checks
schema, hashes, deterministic rerun, no-float/no-RNG/no-sibling-import
hygiene, claims ledger format, and every exact certificate above.

Caps: local dims <= 4 for tripartite tensors; theta grid denominator 6;
interpolation `t` grid of 7 rational points; graph tensors `k<=5` with support
<= 16; rectangular MM triples listed in Section 3. These are declared in
`manifest.json: parameters.caps` and in `data/results.json: parameters`.
