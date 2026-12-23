# Round-17 Wave-3 lane `balanced_adv` — notes

Owner: `round17-balanced-adv` · prefix `R17BALADV-` · round 17 ·
directory `experiments/round17_balanced_adv/` ·
command `python3 -m experiments.round17_balanced_adv.run_all` ·
test command `python3 -m pytest -q tests/test_round17_balanced_adv.py`.

Charge: attack the remaining balanced/intrinsic geometric-price separation
target.  Prior facts taken as data (no sibling imports): `round17_balanced`
(balanced matched-spectrum families; CVZ blindness on the balanced tripartite
locus; `(Delta_4,M_2)` iff `omega>2`; `(Y_3,U_3)` iff `R~(U_3)>3`),
`round17_uncond` and `round17_geoexist` (exact `D_2/U_2` separation; GP1–GP8
axiom class), `round17_fourparty` and `round17_fourparty_audit` (connected
`n>=4` balanced matched-`B` family `T1_m/T2_m`; `T_lq`; laminar blindness),
`round17_spectral`, `round17_cw`, `round17_regular`, `round17_isospectral`.

All arithmetic is exact: Python integers, `fractions.Fraction`, and the
totally real field `Q(sqrt2,sqrt3)` (`Quad`) used only for the `P'_4`
balancing certificate.  No floating point, no randomness, no wall clock, no
sibling imports.  Bounded exact computations support proofs only; they never
prove an all-`n` or asymptotic statement.

---

## 0. Headline results

1. **Theorem 1 (scoped flat quantum evaluation; repaired after audit
   R17W3AUD-04).**  If `T,S` are nonzero complex `n`-party tensors with matched
   complete labelled bipartition profile and every bipartition marginal is
   flat (`rho_b = Pi_b / r_b`), then:
   - for **every** weighting `theta in P(B)` (crossing included), the CVZ
     **lower** quantum functional satisfies
     `E_theta(T)=E_theta(S)=sum_b theta_b log_2 r_b`;
   - for every **laminar/noncrossing** `theta`, the upper functional satisfies
     `E^theta(T)=E^theta(S)=sum_b theta_b log_2 r_b`;
   - if all cuts are **maximal-rank** (`r_b=min(dim V_b,dim V_{b^c})`), the
     upper equality holds for **all** `theta`, crossing included (round17_spectral_adv2
     Theorem 2).
   Crossing/non-laminar upper functionals are order-dependent and not spectral;
   the earlier unqualified all-`theta` upper claim is **refuted** by the exact
   `U_2^4=<2>_4` witness `E^theta >= (1/2)(3/2)+(1/2)(1)=5/4 > 1=log_2 2`
   (`round17_spectral_adv2` R17SPEC2-03, BCFLN Claim D.3; audit R17W3AUD-04).
   For `n=3` every bipartition is a singleton cut, so balanced tripartite
   tensors are all-cuts-flat and the laminar/upper equality recovers the known
   tripartite blindness as a special case.
2. **Theorem 2 (blindness of the constructive class `K`).**  The least class
   containing all cut-flat ranks/gauge points, all CVZ **lower** quantum
   functionals (all `theta`), all compositions `eta o pi` with `pi` any
   grouping of the parties, all Strassen support functionals over `C` for
   singleton leg weightings (equal to `F_theta` there by Sakabe–Doğan–Walter
   Theorem I.1), and the Botero et al. laminar spectral points on `T_lq`, is
   blind on every matched all-cuts-flat pair. Crossing/non-laminar upper
   quantum functionals are NOT in `K` (non-spectral/order-dependent).
3. **Theorem 3 (exact reductions; all open facts preserved).**
   - `(Delta_4, M_2)`: a universal spectral point separates iff `omega > 2`
     (gap factor `2^{omega-2}`); any GP1–GP8 price separates only if
     `omega > 2`.
   - `(Y_3, U_3)`: iff `R~(U_3) > 3`; `omega>2` is sufficient (Alman–Li
     Theorem 1.2); the converse is **not** established.
   - Lifted connected family `(T1_m, T2_m)`, `n=m+3`: for every universal
     spectral point `xi` on `n` parties,
     `xi(T1_m)/xi(T2_m) = eta_xi(M_2) / 4^{a_xi}` with
     `4^{a_xi} <= eta_xi(M_2) <= 2^{omega a_xi}`; hence **`omega=2` implies
     `xi(T1_m)=xi(T2_m)` for every universal spectral point `xi` and every
     `m`**, and a separating point exists only if `omega>2`.  Exact
     `R~_n(T2_m)=4*2^m`, `4*2^m <= R~_n(T1_m) <= min(2^omega,7)*2^m`,
     `Q~_n in [1,2]`.
4. **Theorem 4 (GL invariance, balanced gauge, sharp flatness boundary).**
   Spectral points are `GL`-invariant, so separations are orbit properties
   unchanged by invertible local filters; balanced representatives in an
   orbit are unique up to local unitaries; the flatness hypothesis of
   Theorem 1 is sharp: the non-flat `B`-matched pair `(D_2,U_2)` is separated
   by the uniform CVZ functional with exact `32 > 27`.
5. **Theorem 5 (orbit-regularised determination).**  `M(T)=M(S)` (equal
   closures of `B(GL·T)`, `B(GL·S)`) implies equality of every orbit-supremum
   functional `sup_g phi(B(gT))` with `phi` continuous, in particular all
   `E_theta`; but `B(T)=B(S)` does **not** imply `M(T)=M(S)` — certified for
   the balanced matched-flat pair `(Delta_4,M_2)`.
6. **Exact certificates and a bounded negative scan.**  Gram/charpoly/rank/
   functional certificates for `(Y_3,U_3)`, `(Delta_4,M_2)`, `(T1_m,T2_m)`
   (`m=1,2,3`), the `OA/AME(4,4)` phase pair, the 4-qubit diagonal family
   (80 balanced tensors, 5 matched classes, all single local orbits), the
   moment-polytope finite ingredients and the `D_2/U_2` boundary.
7. **No unconditional balanced/intrinsic geometric-price separation is
   proved in this lane.**  Positive cuts are proved only where the separating
   point is known for non-flat pairs; on balanced matched-flat pairs every
   known constructive point is blind and the remaining target is exactly the
   open reductions above.

---

## 1. Definitions and exact encoding

For a tensor `T in V_1 (x) ... (x) V_n` (nonzero, complex) let
`rho_b(T) = Tr_{b^c}|T><T| / <T,T>` be the normalised marginal of the
unordered bipartition `b = {S, S^c}` and `r_b = rank(rho_b) = rank(flatten_S T)`
the cut rank.

* **Flat cut.** `b` is *flat* when `rho_b = Pi_b / r_b` with `Pi_b` the
  orthogonal projector onto the support (all nonzero eigenvalues equal
  `1/r_b`).  Exact Gram certificate: with `G = M_S M_S^T` (flattening Gram on
  the smaller side), `G^2 * r = tr(G) * G` entrywise and `rank(G) = r`.
* **All-cuts-flat (ACF).**  Every bipartition is flat.
* **Matched-flat pair.**  `B(T) = B(S)` (complete labelled profiles including
  multiplicities and zeros) and every cut of `T` (hence of `S`) is flat;
  equivalently the cut ranks `r_b(T)=r_b(S)` for every `b` and every cut is
  flat.
* **Balanced.**  `rho_i(T) = I_{d_i}/d_i` for every party; equivalently every
  singleton cut is flat with rank `d_i`.  For `n=3` balanced `<=>` ACF.
* **Concise / connected.**  Flattening rank `= d_i` at each party / every cut
  rank `> 1`.
* **`B(T)`.**  For every canonical cut (the side containing party `0`) we
  store `(mask, dims_S, dims_comp, rank, flat, normalised charpoly,
  flat eigenvalue)`.  The normalised charpoly of `rho_b` is derived from
  `charpoly(G)` by scaling the `k`-th coefficient by `tr^{-k}` (exact);
  for Gram dimension `> 16` the spectrum is *determined* only through the
  flatness identity (then the spectrum is `x^{d-r}(x-1/r)^r`), which is
  recorded in `spectrum_determined`.
* **Weightings.**  `B` is the set of unordered bipartitions; `P(B)` all
  probability distributions;
  `P_s(B)` = supported on singleton bipartitions `{ {j}, j^c }`;
  `P_nc(B)` = supported on pairwise noncrossing bipartitions
  (`S⊆T` or `T⊆S` or `S∩T=∅` for a choice of representatives).
  For `n=4` there are `7` bipartitions: the `4` singletons (pairwise
  noncrossing with everything) and the `3` two-two cuts which pairwise
  **cross**.  Exact enumeration: `64` laminar (noncrossing) subsets and `64`
  non-laminar subsets out of `2^7 = 128`; implicitly `P_s(B) ⊊ P_nc(B) ⊊ P(B)`.
* **Spectrum of `(T1_m, T2_m)`.**  `n = m+3`, dims
  `(4*2^m, 4, 4, 2, ..., 2)` (party `A` groups `A_1 (x) ... (x) A_{m+1}`):
  ```
  T1_m = M_2(A_1,B,C) (x) Bell(A_2,D_1) (x) ... (x) Bell(A_{m+1},D_m),
  T2_m = Delta_4(A_1,B,C) (x) Bell(A_2,D_1) (x) ... (x) Bell(A_{m+1},D_m),
  ```
  In the `n`-party semiring this is exactly
  `T1_m = (iota_{ABC} M_2) (x) prod_r w_r` and
  `T2_m = (iota_{ABC} Delta_4) (x) prod_r w_r` with the Bell embeddings
  `w_r = iota_{A,D_r} Delta_{A,D_r}(2)` (exact factorisation certificates for
  `m=1,2,3`; the direct amplitude formulas agree).
* **Cut ranks of `(T1_m,T2_m)`** (`m=1`, canonical masks
  `1,3,5,7,9,11,13`): `[8,8,8,2,4,4,4]`; for `m=3` (31 cuts) matched lists are
  recorded in `data/results.json`; every cut flat, balanced, concise,
  connected.

---

## 2. Theorem 1 — scoped flat quantum evaluation (repaired after audit)

**Statement (corrected).**  Let `T,S` be nonzero complex `n`-party tensors
with `B(T)=B(S)`, every bipartition marginal flat with cut ranks `r_b`.

1. **Lower functional (all theta).**  For every `theta in P(B)`, crossing
   included, `E_theta(T)=E_theta(S)=sum_b theta_b log_2 r_b`.
2. **Upper functional (laminar theta).**  For every laminar/noncrossing
   `theta`, `E^theta(T)=E^theta(S)=sum_b theta_b log_2 r_b` (BCFLN Prop. 3.2
   plus CVZ Thm 3.24).
3. **Maximal-rank flat (all theta).**  If `r_b=min(dim V_b,dim V_{b^c})`
   for every cut, the same upper equality holds for all `theta` including
   crossing (proved separately in `round17_spectral_adv2` Theorem 2).

**Proof of (1).**  For an invertible local filter `A=(x A_i)`, the
flattening satisfies `flatten_b(A t)=A_b flatten_b(t) A_{b^c}^T`, so
`rank rho_b(A t)=r_b` and `H(rho_b(A t))<=log_2 r_b`; the identity filter
attains equality because `t` is flat.  Hence `E_theta(t)=sum_b theta_b log_2 r_b`.

**Proof of (2).**  For pairwise noncrossing `theta`, the relevant
isotypic projections commute (CVZ Lemma 3.2); each individual factor is
nonzero, so `Tr(P_lambda^{V_b} rho_b(t)^{otimes N})>0`.  By the Schur–Weyl
character identity this trace equals `s_lambda` evaluated at the eigenvalues
of `rho_b(t)`, which vanishes if `ell(lambda)>r_b`.  Thus
`ell(lambda^{(b)})<=r_b`, each entropy is `<=log_2 r_b`, and
`E^theta(t)<=sum_b theta_b log_2 r_b`; CVZ Theorem 3.24 (`E^theta>=E_theta`)
gives equality.  Matched `B` gives equality for `T,S`.  ∎

**Refuted unqualified version (preserved honestly).**  For crossing
non-laminar `theta`, the factors of `Q=prod_b P_{lambda^{(b)}}^{V_b}` do not
commute; the step `Q_{b^c}>=0` and `Tr(P_lambda rho_b^{otimes N})>0` is
invalid.  Explicit counterexample: `T=<2>_4=U_2^4` (all seven cuts flat
rank 2, balanced), `theta=(1/2,1/2)` on `AB|CD,BC|AD`; the ordered product
`P^{AB}_{(2,1,1)}P^{BC}_{(2,2)}T^{otimes 4}` is nonzero (support
`16→36→384`, norm² `1/4`), while the reverse order is zero, so
`E^theta(T)>=(1/2)(3/2)+(1/2)(1)=5/4>1=sum_b theta_b log_2 r_b`.  Hence the
all-`theta` upper value formula is **false**; crossing upper functionals are
order-dependent and not spectral points (CVZ Remark 3.4; BCFLN Claim D.3 /
Remark D.4).  The all-`theta` scans in `core.py` evaluate only the rank sum
`M^theta=sum theta_b log_2 r_b`, not `E^theta` for crossing `theta`.

---

## 3. Theorem 2 — the constructive class `K` is blind

Define `K` recursively on finite party sets:
1. `F_{delta_b}(T) = rank(flatten_b T)` for every bipartition `b` (lower
   quantum functional at `theta = delta_b`, equivalently the 2-party matrix
   rank of the grouped flattening; includes the gauge points
   `zeta_{(i)} = rank(flatten_i)`);
2. every CVZ **lower** quantum functional `F_theta` for all `theta in P(B)`;
3. `eta o pi` for any grouping `pi` (a surjection of the party set onto
   blocks; `T_pi` the grouped tensor) and `eta in K` on the grouped system;
4. adjoined with citations: all Strassen support functionals
   `zeta^theta` over `C` for singleton leg weightings `theta in P([k])`
   (equal to `F_theta` there by Sakabe–Doğan–Walter Theorem I.1; SDW is not
   asserted for general bipartition distributions), and the admissible laminar
   spectral points of Botero et al. on `T_lq`.  Crossing/non-laminar upper
   quantum functionals are excluded (not spectral).

**Proof of blindness on matched ACF pairs.**
- (1),(2): Theorem 1 (lower all theta; upper for laminar/noncrossing or
  maximal-rank flat cuts).
- (3): grouping is a semiring homomorphism on `T` (additivity up to null
  summands, exact multiplicativity, `Delta(r) -> Delta(r)`), and the
  flattening matrix of `T_pi` across a cut of the grouped parties is, up to
  relabelling, the flattening matrix of `T` across the union cut.  Hence a
  grouping of an ACF tensor is ACF with the same multiset of cut ranks, and
  matched ACF pairs map to matched ACF pairs; Theorem 1 then gives blindness
  of `eta` on the grouped system.  Induction on the number of groups.
  Exact grouped-profile checks: `m=1,2,3` with grouping
  `{A_1,A_2}, {B}, {C}, {D_*}` give grouped dims `[32,4,2]`, `[64,4,2,2]`,
  `[128,4,2,2,2]`, all grouped cuts flat and matched (`grouping_points_blind_on_lifted_family`).
- (4): singleton support functionals over `C` coincide with `F_theta`
  (SDW Theorem I.1, scoped to singleton leg weightings), already covered by
  the lower functional statement.  Flat tensors lie in
  `T_lq` directly: Theorem 1 gives `E^theta = E_theta` for every laminar
  `theta`, i.e. Botero's Definition 4.1; laminar spectral points agree with
  laminar quantum functionals on `T_lq`, so they equal `sum_b theta_b log_2 r_b`
  there.  (Prior lanes also record graph-tensor membership of `T1_m`, unit
  tensor membership of `T2_m`; not needed here.) ∎

**Scope.**  `K` is constructive.  Exotic points of the asymptotic spectrum
outside `K` are not covered; their existence for `d>=4` modes is known
abstractly (Alman–Li–Pratt Proposition 1.9 / Theorem 3.22), with no explicit
values on our pairs.

---

## 4. Theorem 3 — exact reductions to open problems

### 4.1 `(Delta_4, M_2)` iff `omega > 2`

For every universal spectral point `F` on 3-party complex tensors:
`F(Delta_4) = 4` (`Delta_4 = <4>` is the unit tensor), and
`Q~(M_2) <= F(M_2) <= R~(M_2)` (CVZ Proposition 1.6 with
`Q~ = min`, `R~ = max`), where `Q~(M_2) = 4` (Strassen 1987) and
`R~(M_2) = 2^omega` (Strassen 1988).  Hence
`F(M_2) != F(Delta_4)` for some `F` iff `2^omega > 4` iff `omega > 2`; when
`omega>2` the maximiser `xi*` of `xi -> xi(M_2)` on the compact asymptotic
spectrum satisfies `xi*(M_2) = 2^omega` and `xi*(M_2)/xi*(Delta_4) = 2^{omega-2}`.
A GP1–GP8 price factors on each used-site set `S` as
`H(T;x) = delta_X(S) log_2 F_S(T_S)` with `F_S` a spectral point (GP3/GP4),
so a GP1–GP8 separation requires some `F_S` with differing values; if
`omega=2` no such `F_S` exists and every GP1–GP8 price agrees; if `omega>2`
and the maximiser `xi*` is delta-compatible (`delta_{xi*}(pairs)=2/3` and the
perimeter identity) then the Theorem-7 construction of `round17_geoexist`
turns `xi*` into an admissible price separating the pair.  (For our winners
`D_2/U_2` the price separation is already explicit in `round17_geoexist`.)

### 4.2 `(Y_3, U_3)` iff `R~(U_3) > 3`

`F(Delta_3) = 3` for every spectral point; `Q~(U_3) = 3` exactly (tight
isomorphism `U_3 ~ D_{(1,1,1)}` plus CVZ Theorem 4.4/Corollary 4.5, recorded
in `round17_cw`), so `F(U_3) >= 3` and a separator exists iff
`max_F F(U_3) = R~(U_3) > 3`.  Current state: `R~(U_3) in [3, 3.931)`
(Alman–Li CCC 2026 Theorem 1.3); `omega>2 => R~(U_3)>3` (Alman–Li Theorem
1.2: `R~(cw_2)=3` forces `omega=2`), so `omega>2` is sufficient; the converse
`R~(U_3)>3 => omega>2` is **not** established.

### 4.3 Lifted connected family `(T1_m, T2_m)`

Let `xi` be any universal spectral point on `n=m+3` parties and put
`eta_xi(U) = xi(iota_{ABC} U)` for 3-party tensors `U`.  Then:
- `eta_xi` is monotone under 3-party restriction (padding with the identity
  at `D_1..D_m`), multiplicative under the 3-party tensor product
  (`iota_{ABC}(U (x)_3 V) = iota_{ABC}U (x)_n iota_{ABC}V`), and
  `eta_xi(<1>_3) = 1`;
- with `a_xi := log_2 eta_xi(<2>_3) = log_2 xi(iota_{ABC} Delta_{ABC}(2))`,
  multiplicativity and monotonicity give `eta_xi(<r>_3) = r^{a_xi}` for all
  integers `r` (squeeze argument: `<2^m> <= <r^k> <= <2^{m+1}>`);
  `a_xi in [0,1]` because `iota_{ABC}Delta_{ABC}(2)` restricts to a rank-one
  tensor and is a restriction of the full diagonal `<2>_n` (collapse the
  `D`-basis to the trivial basis vector);
- since `T1_m = (iota_{ABC}M_2) (x) prod_r w_r` and
  `T2_m = (iota_{ABC}Delta_4) (x) prod_r w_r` in the `n`-party semiring,
  multiplicativity of `xi` gives
  ```
  xi(T1_m) = eta_xi(M_2) * prod_r xi(w_r),
  xi(T2_m) = eta_xi(Delta_4) * prod_r xi(w_r) = 4^{a_xi} * prod_r xi(w_r),
  ```
  hence `xi(T1_m)/xi(T2_m) = eta_xi(M_2)/4^{a_xi}`.  Exact verification at
  **every** cut-rank spectral point `xi_S` (all `2^{n-1}-1` cuts for
  `m=1,2,3`): `a_S = log_2 rank_S(iota_{ABC}Delta_{ABC}(2)) in {0,1}`,
  `eta_S(M_2) = rank_S(iota_{ABC}M_2) = 4^{a_S}` exactly, and
  `rank_S(T1_m) = eta_S(M_2) prod_r rank_S(w_r)`,
  `rank_S(T2_m) = 4^{a_S} prod_r rank_S(w_r)`, equal;
- bounds: `Q~(M_2)=4` and asymptotic monotonicity (`Delta_4^{otimes k} <=
  M_2^{otimes(k+o(k))}`) give `eta_xi(M_2) >= 4^{a_xi}` (use `<s_k> <=
  M_2^{otimes k}` with `s_k^{1/k} -> 4`); `M_2^{otimes k} <= <R(M_2^{otimes k})>`
  gives `eta_xi(M_2) <= R(M_2^{otimes k})^{a_xi/k} -> 2^{omega a_xi}`.

Consequences:
- if `omega = 2` then `4^{a} <= eta_xi(M_2) <= 4^{a}` for **every** universal
  spectral point `xi`, hence `xi(T1_m) = xi(T2_m)` for all `m >= 1`: total
  blindness of the whole asymptotic spectrum (conditional on `omega=2`);
- a separating universal spectral point exists only if `omega>2`
  (if `a_xi=0` then `eta_xi ≡ 1` on all 3-party tensors by the same squeeze,
  so `eta_xi(M_2)=1=4^{0}`; if `a_xi>0` then `2^{omega a_xi} >= eta_xi(M_2) >
  4^{a_xi}` forces `omega>2`);
- exact asymptotic ranks: `R~_n(T2_m) = 4*2^m` (lower: cut-rank point at
  `{A}|rest`; upper: `4^{a} 2^{sum_r b_r} <= 4*2^m` with
  `b_r = log_2 xi(w_r) in [0,1]`); `4*2^m <= R~_n(T1_m) <= min(2^omega,7)*2^m`
  (lower: same cut rank `rank_A(T1_m) = 4*2^m`; upper: the above bound and
  `R(T1_m) <= 7*2^m`); `Q~_n in [1,2]` (supermultiplicativity of `Q~`,
  `Q~(iota_{ABC}Delta_4)=Q~(w_r)=1`, and `xi_{D_1}(T2_m)=2`);
- single-copy ranks: `R(T2_m) = 4*2^m` (support and `A`-flattening),
  `4*2^m+1 <= R(T1_m) <= 7*2^m` (row-space no-rank-one obstruction and the
  explicit Strassen-7 `(x)` Bell-`m` decomposition, verified coefficientwise
  for `m=1,2,3`); distinct `GL` orbits and restriction incomparability.

**Honest gap.**  The implication is one-way.  `omega>2` does not
automatically produce an `n`-party spectral point separating `T1_m,T2_m`
(one would need to extend a 3-party spectral point to the `n`-party semiring;
extension of spectral points is not automatic).  On 3 parties the equivalence
is two-sided because the maximiser lives on that semiring.

---

## 5. Theorems 4 and 5 — GL invariance, balance, orbit regularisation

**Lemma (GL invariance).**  If `S = (x g_i) T` with `g_i in GL(V_i)` then
`S <= T` and `T <= S` in the restriction preorder, so `F(S)=F(T)` for every
spectral point and `H(S;x)=H(T;x)` for every price at a fixed placement.
Hence isolation of a pair is a property of `GL`-orbits, unchanged by any
invertible local filters (this is why the Round-16 `D_2/U_2` separation is
orbit-level: `D_2 ~_GL GHZ_3`, and why balanced pairs must be sought between
distinct `GL` orbits; our pairs are).

**Balanced gauge rigidity.**  Suppose `rho_i(T) = I/d_i` and
`A = (x A_j)` is invertible with `rho_i(A·T) = I/d_i`.  Then
`P_i(A·T) = A_i P_i(T) A_i^dagger = I/d_i` (up to scalar), i.e.
`A_i A_i^dagger ∝ I`, so by polar decomposition `A_i = c_i U_i` with `U_i`
unitary.  Hence local unitaries preserve `B` exactly and balanced
representatives in an orbit are unique up to local unitaries (Kempf–Ness).
Exact checks: rational orthogonal `Q = [[3/5,-4/5,0],[4/5,3/5,0],[0,0,1]]`
preserves `B(Delta_3)` and `B(U_3)`; `D = diag(1,2,3)` applied to all parties
changes `B` and destroys the matching; a single-party diagonal filter
preserves balance iff the squared diagonal entries are equal; a non-diagonal
invertible filter `[[1,1],[0,1]]` breaks balance of `GHZ_2`.

**Sharp flatness boundary.**  `D_2 = |000> + sqrt2 |111>` and
`U_2 = |001>+|010>+|100>` have one-party Grams `diag(1,2)` and `diag(2,1)`
(same spectrum `{1/3,2/3}` — `B` matched), are **not** flat, and the uniform
CVZ quantum functional gives `E(D_2)=1` (GHZ orbit) and
`E(U_2) = h(1/3) = log_2 3 - 2/3` (CVZ Theorem 4.20 + Propositions 2.6/2.14 +
Theorem 2.15), with exact gap `1 - (log_2 3 - 2/3) = 5/3 - log_2 3 > 0`
because `2^{5/3} > 3` iff `32 > 27`.  Thus non-flat matched pairs can be
separated by quantum functionals, while Theorem 1 shows all-cuts-flat
matched pairs are blind to all of them.  `D_2/U_2` is not balanced (the
balanced 3-qubit locus is a single GHZ local-unitary orbit), so this does not
answer the balanced target.

**Theorem 5.**  `M(T) = closure{B(g·T) : g in GL}` (locally filtered
spectral region).  If `M(T) = M(S)` then for every continuous `phi` one has
`sup_{g in GL} phi(B(g·T)) = max_{X in M(T)} phi(X) =
max_{X in M(S)} phi(X) = sup_{g in GL} phi(B(g·S))`.  Since
`H_theta` depends continuously on the marginal spectra,
`E_theta(T)=E_theta(S)` for all `theta in P(B)`.  Conversely `B(T)=B(S)` does
not force `M(T)=M(S)`: for `(Delta_4, M_2)` the moment polytope point
`p_4 = (u_2|u_3|u_4) in Delta(Delta_4)` satisfies `p_4 not in Delta(M_2)`
(arXiv:2503.22633v1 Theorem 1.4), verified finite ingredients: exact Lagrange
maps with `(A (x) B (x) C)Delta_4 = P_4`; `P'_4 = (I (x) D_B (x) D_C) P_4`
with `D_B = diag(sqrt3, sqrt6, sqrt3)`, `D_C = diag(1, 1/sqrt3, 1/sqrt3, 1)`
over `Q(sqrt2,sqrt3)` with Grams `6I_2, 4I_3, 3I_4` (balanced);
`minrank(P_4) = 3` (minors `beta_0^3`, `beta_1^3`); yet all quantum
functionals agree at every weighting (Theorem 1).  So quantum functionals
extract only an entropy maximum over `M(T)` and cannot detect
`M(Delta_4) != M(M_2)`.

---

## 6. Exact certificates (`data/results.json`, 17 checks, 0 failures)

1. `Y3_U3_B_matched_balanced_flat`: profiles equal, all 3 cuts flat rank 3,
   balanced, concise, connected; normalised charpoly `(x-1/3)^3` on
   singletons and `x^6(x-1/3)^3` on two-party cuts.
2. `Y3_U3_rank_separation_exact`: `R(Y_3)=3`; slice space of `U_3` along
   party 0 has dimension 3 and exact 2x2 minors `-beta^2, -gamma^2, alpha^2`
   (polynomial coefficient vectors verified), so no nonzero rank-one matrix
   lies in it and `R(U_3) >= 4`; support gives `R(U_3) <= 6`.
3. `Delta4_M2_B_matched_balanced_flat`: profiles equal, all cuts flat rank 4,
   balanced, concise; normalised charpoly `(x-1/4)^4`.
4. `Delta4_M2_rank_separation_exact`: `R(Delta_4)=4`; explicit integer
   Strassen 7-term decomposition of `M_2` verified coefficientwise
   (`R(M_2) <= 7`); slice space of `M_2` along party 0 has dimension 4 and
   every element has block form `diag(Lambda, Lambda)` (linear-form equality
   checked exactly), so every element has rank `2*rank(Lambda) in {0,2,4}`,
   no rank-one element, `R(M_2) >= 5`.
5. `T1_T2_m{1,2,3}_structural_certificates`: direct amplitude formulas equal
   the semiring tensor products; complete profiles equal; every cut flat,
   balanced, concise, connected; `R(T2_m) = 4*2^m = rank_A(T2_m)`;
   row-space obstruction (every element of the `A|rest` row space has, for
   each `D`-value `q`, the `B x C` block form `diag(Lambda_q, Lambda_q)`,
   verified on the exact linear forms) gives `R(T1_m) >= 4*2^m+1`;
   `7*2^m`-term Strassen-7 `(x)` Bell-`m` decomposition verified exactly.
6. `OA_AME44_pair_B_matched_flat_balanced`: `GF(4)` orthogonal array
   `(i, j, i+j, i+omega j)` (16 distinct rows, every column pair bijective);
   `T_+` (all `+1`) and `T_-` (sign `-1` at row `(0,0,0,0)`); support 16;
   all 14 labelled cuts flat matched (`1|3` rank 4 eigenvalue `1/4`, `2|2`
   rank 16 eigenvalue `1/16`), balanced, concise, connected.  LU-inequivalence
   of `T_+, T_-` is certified in the `round17_isospectral` lane and in
   Rather et al. arXiv:2212.06737v2 (degree-4 invariant 256 vs 208); cited
   as external/data, not reproved.  No separation known or claimed.
7. `reduction_ratio_identity_all_cut_rank_points`: for all `31` cuts of
   `m=3`, all `15` of `m=2`, all `7` of `m=1`: `a_S in {0,1}`,
   `eta_S(M_2) = 4^{a_S}`, `xi_S(T1_m)=xi_S(T2_m)` and both exact
   factorisations through the Bell ranks.
8. `reduction_algebraic_identities`: `iota_{ABC}Delta_4 =
   (iota_{ABC}Delta_2)^{x2}`, `Delta_2` has two support terms /
   `Delta_1` one, `iota_{ABC}Delta_2 != Delta_{[n]}(2)` (the two sides differ:
   this is why `a_xi` is not forced to be 1), and the factorisations of
   `T1_m,T2_m`.
9. `all_theta_quantum_blindness_scans`: exact `M^theta` equality for
   `Y3_U3` (14 weightings), `Delta4_M2` (14), `OA_AME44` (254 = all `127`
   nonempty subsets of the 7 bipartitions times uniform and skewed
   weightings), `T1_T2_m1` (254), `T1_T2_m2` (240, all subsets of size `<=2`),
   `T1_T2_m3` (992, all subsets of size `<=2`); zero mismatches.
10. `noncrossing_laminar_enumeration`: `n=4`: 7 bipartitions, 3 crossing
    pairs (the three two-two cuts), 64 laminar subsets, 64 non-laminar
    subsets, 128 total.  `n=5`: 832 laminar / 31936 non-laminar.
11. `sharp_flatness_boundary_D2_U2`: exact Grams, spectra `{1/3,2/3}`, not
    flat, exact log-gap `5/3 - log_2 3 > 0` (`32>27`).
12. `GL_unitary_filter_balance_checks`: see §5.
13. `moment_polytope_finite_certificates`: see §5.
14. `diagonal_4qubit_family_bounded_scan`: declared family
    `T(C) = sum_{x,y} C_xy |x,x,y,y>`, entries in `{-2,...,2}`, balanced
    (row and column norms equal): 80 balanced tensors, 5 complete-profile
    classes (each of size 16, all matched), 3 all-cuts-flat and 2 with
    non-flat two-two cuts; in every class all members are related by
    explicit invertible local `2x2` maps with exact scalar (constructed and
    verified).  Negative finding: in this family no balanced matched-`B`
    pair with non-flat cuts and distinct `GL` orbits occurs.
15. `grouping_points_blind_on_lifted_family`: grouped dims and cut ranks,
    all grouped cuts flat and matched for `m=1,2,3`; grouped quantum
    functionals blind.

---

## 7. Open problems (preserved honestly)

1. `omega > 2`: `(Delta_4,M_2)` (any universal spectral point, hence any
   GP1–GP8 price under delta-compatibility) and `(T1_m,T2_m)` (one-sided)
   reduce to it.  No spectral point separating these pairs is constructed and
   no proof of `omega=2` is given.
2. `R~(U_3) > 3`: equivalent to a spectral separator of `(Y_3,U_3)`; open in
   `[3, 3.931)`; `omega>2` sufficient, converse not established.
3. Exotic spectral points: existence for `d >= 4` modes is known abstractly
   (Alman–Li–Pratt Proposition 1.9/Theorem 3.22), and `T_+,T_-` (or the group
   tensors) would be an explicit target, but no values are known; every
   member of the constructive class `K` is blind.
4. Extension question: `omega>2` gives a 3-party separator; whether it lifts
   to an `n`-party separator for `(T1_m,T2_m)` is not established.
5. Non-flat balanced matched-`B` pairs at `n >= 4`: not covered by Theorem 1;
   crossing-`theta` lower quantum functionals are not spectral points
   (Botero et al. Theorem 3.14), so at most a one-sided monotone asymptotic
   obstruction is available there; our bounded 4-qubit scan found none.
6. Source Euclidean spectral-flat price `P_E` (unverified OpenAI preprint,
   GP8 refinement) and the CA bridge remain open; untouched here.
7. Bounded caps: `m <= 3`, Gram dimension `<= 32`, charpoly dimension
   `<= 16`, diagonal-family entries in `[-2,2]`; all are supporting only.

---

## 8. Source and novelty comparison (primary URLs, versions, theorem ids)

Used and fetched in this lane:

* **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
  asymptotic spectrum of tensors*, arXiv:**1709.07851v3** (26 May 2018),
  <https://arxiv.org/abs/1709.07851v3>,
  <https://ar5iv.labs.arxiv.org/html/1709.07851>; J. Amer. Math. Soc. 36(1)
  (2023) 31–79, DOI 10.1090/jams/996.  Used: Definition 3.3 (upper quantum
  functional `E^theta` via Young-diagram projections), Definition 3.15
  (`H_theta`) and 3.16 (`E_theta` for all `theta in P(B)`), noncrossing
  bipartitions (`P_s ⊆ P_nc ⊆ P`, equality iff `k<=3`), Theorem 3.5
  (noncrossing subadditivity/submultiplicativity), Theorem 3.19
  (`F_theta` monotone, superadditive, supermultiplicative, normalised),
  Theorem 3.24 (`E^theta >= E_theta`), Theorem 3.30 and Corollary 3.31
  (`F^theta=F_theta` universal spectral point for `theta in P_s`), Theorem
  3.34, Theorem 3.35, Theorem 4.20 (free tensors), Proposition 1.6
  (`Q~ = min`, `R~ = max`).
* **K. Sakabe, H. Doğan, M. Walter**, *Strassen's support functionals
  coincide with the quantum functionals*, arXiv:**2601.21553v2** (2 Oct
  2026; accepted FOCS 2026), <https://arxiv.org/abs/2601.21553>.
  Theorem I.1: `zeta^theta(t) = F_theta(t)` over `C`; used for the support
  functionals in class `K`.
* **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
  tensors*, arXiv:**2604.01386v2** (27 Sep 2026; to appear FOCS 2026),
  <https://arxiv.org/abs/2604.01386>.  Edge support functionals are spectral
  points over arbitrary fields; Proposition 1.9 / Theorem 3.22: for `d>=4`
  the asymptotic spectrum of `d`-mode tensors contains points beyond the
  quantum functionals (prior existence caution for any exotic-separator
  claim; we claim no novelty there).
* **H. Nieuwboer et al. (Botero et al.)**, *On quantum functionals for
  higher-order tensors*, arXiv:**2604.18283v2** (18 Sep 2026),
  <https://arxiv.org/abs/2604.18283>.  Definition 4.1 (`T_lq`), Proposition
  4.2 (`T_lq` sub-semiring / spectral restriction), Theorem 4.6, Theorem 3.1
  (upper vs lower separation for laminar non-singleton `theta`, `k>=4`),
  Theorem 3.14 (lower quantum functional not a spectral point for
  non-singleton `theta`).
* **M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter,
  J. Zuiddam**, *The moment polytope of matrix multiplication is not
  maximal*, arXiv:**2503.22633v1** (28 Mar 2025),
  <https://arxiv.org/abs/2503.22633>.  Definition 1.1, Theorem 1.4
  (`p_c in Delta(U_c) \ Delta(M_n)`), Theorem 1.9, Theorem 2.2
  (Kempf–Ness), Lemmas 3.1–3.12; used only for `p_4 not in Delta(M_2)`.
* **V. Strassen**, *Relative bilinear complexity and matrix multiplication*,
  J. reine angew. Math. 375/376 (1987) 406–443 (`Q~(MM_2) = 4`);
  *The asymptotic spectrum of tensors*, J. reine angew. Math. 384 (1988)
  102–152 (`R~(MM_2) = 2^omega`, gauge points Eq. 3.10);
  *Degeneration and complexity of bilinear maps*, J. reine angew. Math. 409
  (1991) 132–172 (support functionals, oblique multiplicativity);
  *Gaussian elimination is not optimal*, Numer. Math. 13 (1969) 354–356
  (7-term decomposition of `M_2`).
* **A. Wigderson, J. Zuiddam**, *Asymptotic spectra: theory, applications and
  extensions* (2025), <https://staff.fnwi.uva.nl/j.zuiddam/papers/convexity.pdf>,
  <https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf>:
  `R~(MM_2) = 2^omega`, `Q~(MM_2) = 4`.
* **D. Goyeneche, K. Życzkowski**, *Genuinely multipartite entangled states
  and orthogonal arrays*, arXiv:1404.3586, Phys. Rev. A 90, 022316:
  OA/AME(4,d) construction.
* **S. Rather, A. Ramadas, K. Kodiyalam, P. Lakshminarayanan**,
  arXiv:**2212.06737v2**: degree-4 LU invariant and AME(4,4) phase
  inequivalence (reproduced in `round17_isospectral`; cited as data).
* **J. Alman, V. Vassilevska Williams, et al. (Alman–Li)**, CCC 2026
  Theorem 1.2/1.3: `R~(cw_2) < 3.931` and `R~(cw_2)=3 => omega=2` (cited via
  `round17_cw`/`round17_spectral` notes).
* **Caution (Houlberg).**  The unrefereed/AI-authored Houlberg packet with a
  colliding arXiv ID (flagged in `round17_fourparty_audit`) is not used as an
  authority anywhere in this lane.
* **Prior Round-17 lanes (data only, no imports)**: `round17_balanced`
  (balanced profiles, `omega>2` equivalence, CVZ balanced blindness),
  `round17_uncond`/`round17_geoexist` (`D_2/U_2`, GP1–GP8 axiom class),
  `round17_fourparty`/`round17_fourparty_audit` (`T1_m/T2_m`, `T_lq`),
  `round17_spectral`, `round17_cw`, `round17_isospectral`.

**Novelty assessment (modest; corrected after audit).**  Not new: CVZ
axioms/quantum functionals, balanced-tripartite CVZ blindness, the
`(Delta_4,M_2)` `omega>2` equivalence, the `(Y_3,U_3)` reduction, `T1_m/T2_m`
structural matching and ranks, the OA/AME construction, ALP's abstract
existence of non-quantum points for `d>=4`.  New or sharpened in this lane
after repair: (i) the **scoped flat quantum evaluation** (lower E_theta all
theta; upper laminar/noncrossing; maximal-rank all theta via spectral_adv2),
together with the preserved refutation of the unqualified crossing-upper
formula; (ii) the **recursive constructive-class blindness** (groupings, cut
ranks/gauge, lower quantum, singleton support, laminar points; crossing upper
excluded); (iii) the **exact ratio identity** for the lifted connected family
with two-sided bound `4^{a_xi} <= eta_xi(M_2) <= 2^{omega a_xi}` and
`omega=2 =>` total blindness, plus exact `R~_n(T2_m)`; (iv) the sharp
**flatness phase boundary** linking `D_2/U_2` (non-flat, separated) and
matched-flat pairs; (v) exact certificates and bounded negative diagonal scan.

---

## 9. Reproduction

```
python3 -m experiments.round17_balanced_adv.run_all
python3 -m pytest -q tests/test_round17_balanced_adv.py
python3 tools/verify_manifests.py
```

`run_all.py` writes canonical `data/results.json` (sorted keys, exact
strings/ints only) and `manifest.json` with matching SHA-256 hashes of
`results.json` and of the lane source files plus the test file.  Runtime of
`build_all()` is about 6 s (worst case: `m=3` profiles).  Tests check schema,
manifest hashes, determinism (rebuilt hash), claim ledger shape, all finite
checks, exact structural and functional values, and the absence of floats,
randomness, wall-clock and sibling imports.

## 10. Post-audit repair (R17W3AUD, commit 12af771)

The independent Wave-3 audit refuted the original R17BALADV-01 upper-crossing
claim via the exact U_2^4 witness (also R17SPEC2-03) and recorded D1–D7.  This
lane now states the scoped theorem (lower all theta; upper laminar/noncrossing;
maximal-rank all theta via spectral_adv2), preserves the refutation as claim
R17BALADV-12, excludes crossing upper functionals from K (claim R17BALADV-02),
scopes SDW support functionals to singleton leg weightings, labels all-theta
scans as rank-sum M^theta certificates only, adds manifest claim_count=12, and
updates the open ledger.  No unconditional balanced geometric-price separation
is claimed; omega>2, R~(U_3)>3, crossing-upper classification and exotic
spectral points remain open.
