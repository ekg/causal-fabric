# Round-18 lane `round18_moment_spectral` — the gauge-correct moment polytope `M(T)`/`Delta_T` versus universal spectral points and asymptotic restriction

Owner: `round18-moment-spectral` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MOM-` · directory `experiments/round18_moment_spectral/` ·
test file `tests/test_round18_moment_spectral.py`.

Commands:

```bash
python3 -m experiments.round18_moment_spectral.run_all
python3 -m pytest -q tests/test_round18_moment_spectral.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over
`Q`, GF(2) bit masks, and exact prime-factorised `Q[log_2 p]` expressions for
entropy values (log comparisons are decided by integer cross-multiplication,
never by floats).  Weighted-support spectra are declared as rational squared
weights whose positive square roots are the amplitudes.  There is **no
floating point, no randomness, no wall clock, no third-party library and no
sibling-lane import** in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Committed sibling lanes
and root documents are read at most as text; they are never imported or
edited.

**Startup web-search / fetch verification (before any lane file was
written).** `web_search` response ids: `my0tsvtmug7yk4` (2503.22633 Theorem
1.4 / p_4; CVZ Theorem 3.30; WDGC13), `my0tsu50x47hy6` (Hausdorff moment
uniqueness; Rényi 1961 additivity).  `fetch_content` response ids:
`my0tsxvf8rdzai` (arXiv:2503.22633 abstract), `my0tsxr3razusg`
(arXiv:1709.07851 abstract), `my0tszwqi23ch4` (arXiv:2503.22633v1 HTML full
text, read in slices), `my0tsyz67lkgfe` (arXiv:1208.0365 abstract).  Exact
versions/URLs/theorem labels and declared ASCII snippet SHA-256 hashes are in
`data/results.json["primary_sources"]` and Section 14.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate agreeing with a
committed sibling value), **conditional** (explicit cited external theorem
premiss), **open**, **negative/refuted**.

---

## 0. Short answer to the lane question

The lane question is: *does equality of `M(T), M(S)` — or of the CVZ vector —
determine all universal spectral points and the asymptotic restriction
preorder?*  The exact answers this lane can prove:

1. **`M` is exactly as informative as the family of all orbit-supremum
   functionals (MS-2a).**  `M(T) = M(S)` iff `sup_{mu in M(T)} psi =
   sup_{mu in M(S)} psi` for every continuous `psi`, by compact-Hausdorff
   separation.  So *every* functional of the form "supremum of a continuous
   functional over the locally filtered region" is determined by `M`; in
   particular all CVZ lower quantum functionals `E_theta` (all `theta`) and,
   for singleton `theta`, the upper ones (CVZ Theorem 3.30).  The remaining
   question is whether *every* universal spectral point is an orbit-supremum
   — **OPEN-M1**.
2. **`Delta_T` is exactly as informative as its rational linear support
   functionals (MS-2b)**, since `Delta_T` is a compact convex rational
   polytope (cited 2503.22633v1 Theorem 1.2).  These support functionals are
   themselves orbit-suprema, so `M` determines all of them.
3. **For `n = 2` the answer is YES, completely (MS-5, proved).**  Bipartite:
   `Delta_T = {(p,p) : p majorised by the squared Schmidt spectrum}`;
   restriction equals rank order; the only universal spectral point is the
   matrix rank (`f(r+s) = f(r)+f(s)`, `f(rs) = f(r)f(s)`, `f(1) = 1`);
   therefore `Delta` determines every universal spectral point and both
   restriction preorders.  The failures below are a genuine `n >= 3`
   phenomenon.
4. **The CVZ vector does NOT determine the moment region.**  Unconditionally
   at the *region* level with an exact rational certificate (MS-6b): three
   distinct rational convex spectral regions `P1 ⊊ P2 ⊊ P3` have the *same*
   entropy supremum `1` bit for every `theta` on a 49-point rational grid,
   while the rational support functionals `e_1`, `e_2` separate them.  At the
   *tensor* level the instance is the `Delta_4`/`M_2` pair, conditional on the
   cited 2503.22633v1 Theorem 1.4 (`p_4 in Delta(Delta_4) \ Delta(M_2)`).
5. **Single-cut families are provably blind (MS-3).**  For every cut `A` and
   every `alpha in [0,inf]`, `sup_{g in GL} R_alpha(rho_A(gT)) = log_2
   r_A(T)` exactly; power sums satisfy `inf_g p_k = r^{1-k}` and `sup_g p_k =
   1`.  Hence every single-cut Schur-concave orbit-supremum is determined by
   the cut-rank vector alone; the geometric content of `M` is precisely the
   multi-cut trade-off.
6. **Asymptotic restriction is not determined by `M`/`Delta`** (cited
   2503.22633v1 Theorem 1.9, Example 4.4 = the `Delta_4`/`M_2` pair): the map
   `T -> Delta_T` is not even monotone for `<~`.
7. **The `omega > 2` equivalence (MS-8, proved from cited ingredients).**
   `xi(Delta_4) = 4` for every universal spectral point `xi`, and the
   following are equivalent: `omega > 2`; `R~(M_2) = 2^omega > 4`;
   `∃ xi` with `xi(M_2) > 4 = xi(Delta_4)`; `M_2 ≴ Delta_4`.  If `omega = 2`,
   **every** universal spectral point agrees on `Delta_4` and `M_2` while
   their moment polytopes differ (conditional on Theorem 1.4): at that pair
   `M` is strictly finer than the whole spectral-point value vector.
8. **Exact pair ledger and negative results.**  All profiles, ranks,
   flatness, CVZ values, partial-transpose ranks, tensor-rank bounds and the
   `F_2^2` cocycle cohomology are recomputed exactly (Section 8–10).  The
   `D_4`/`Q_8` pair is a negative result (LU-equivalent).  The
   `Y_3`/`U_3` pair is matched-flat with equal CVZ vector but not
   GL-equivalent (`rank(Y_3) = 3`, `rank(U_3) >= 4`, both proved here).

No universal spectral point separator is constructed on any matched flat
pair.  Every conditional and open item is listed in Sections 11–13.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` (sections.DEFINITIONS).

| item | declaration |
|---|---|
| party set | `[n] = {0,...,n-1}`; labeled cut `A` = nonempty proper subset, encoded by bit mask; canonical masks contain party 0 (`n=3: [1,3,5]`, `n=4: [1,3,5,7,9,11,13]`) |
| reduced state | `rho_A(T) = Tr_{A^c}|T><T| / <T,T>`; pure-tensor reciprocity (complementary cuts share nonzero spectra) is used to keep Gram sides small |
| profile | `B(T)`: for every cut, the ordered eigenvalue multiset (equivalently the measure `mu_A = sum_i lambda_i delta_{lambda_i}`) |
| `M(T)` | `closure{ B((A_1 (x) ... (x) A_n)T) : A_i in GL(V_i) }`, compact in the product of probability-measure spaces, nonempty, `B(T) in M(T)`, `G_GL`-invariant |
| `Delta_T` | moment / entanglement polytope; `Delta_T = pi(M(T))` for every `n` (`pi` forgets the non-singleton cuts) |
| cut rank | `r_A(T) = rank(rho_A(T))` = flattening rank; `G_GL`-invariant |
| flat / balanced | a cut is flat if `rho_A = P_support / r_A`; balanced (1-uniform) if every singleton cut is flat with `r_A = dim V_i` |
| universal spectral point | `xi: tensors -> R_{>=0}` normalised `xi(<n>_3) = n`, restriction-monotone, tensor-multiplicative, direct-sum-additive (CVZ Sec. 1.2) |
| orbit-supremum | `F_psi(T) = sup_{mu in M(T)} psi(mu)`, `psi` continuous; `E_theta(T) = sup_{mu in M(T)} sum_b theta_b H(mu_b)` is CVZ Definition 3.16 |
| support functional | `Lambda_w(T) = sup_{sigma in Delta_T} <w, sigma>`, `w in Q^d` |
| Rényi orbit-supremum | `E^{(alpha)}_theta(T) = sup_{g in GL} sum_b theta_b R_alpha(rho_b(gT))` |
| restriction | `S <= T` iff `S = (x A_i) T` with local linear maps (possibly singular) |
| asymptotic restriction | `S <~ T` iff `S^{x n} <= T^{x (n+o(n))}` |
| fields | `int`, `Fraction`, GF(2) bit masks, prime-factorised `Q[log_2 p]`; tensor coefficients rational; weighted supports carry rational *squared* weights |
| spectra | diagonal rational Gram → diagonal entries; flat non-diagonal Gram → `(tr/rank)` proven from `G^2 = (tr/r) G`; small non-flat Gram (side <= 6) → exact charpoly + rational roots; else "spectrum not computed" (never estimated) |
| caps | support <= 512; Gram side <= 64; charpoly side <= 6; PT matrix dim <= 16; cocycle enumeration over 9 free bits (2^9 = 512); gauge enumeration over 4^4 = 256; log-comparison exponent cap 512 |

---

## 2. Theorem MS-1 — gauge-correct objects (`proved`)

* `B` is only `G_U`-invariant.  Exact witness: `GHZ_3` is 1-uniform flat
  (`[1/2,1/2]` at every cut, ranks `[2,2,2]`), while
  `D_2 = (diag(1,2^{1/6}))^{x3} GHZ_3 = |000>+sqrt(2)|111>` has profile `{1/3,2/3}` (weights
  `1,2`, normalized `(2/3,1/3)`) and is `B`-matched to `W_3`.
* `M(T)`, `Delta_T` are `G_GL`-invariant by definition; `M(T)` is the closure
  of a bounded set, hence compact nonempty, and `B(T) in M(T)`.
* `Delta_T = pi(M(T))` for every `n`: `pi` is continuous on the compact
  profile space, so `pi(M(T))` is compact hence closed and equals the closure
  of the one-party orbit spectra.
* For `n = 3` every cut is a singleton, so `pi` is a bijection `M(T) <->
  Delta_T`; there is no `M`-versus-`Delta` distinction in `n = 3`.  For
  `n >= 4` the `2|2` cuts add data.
* `pi` is nevertheless **not injective on profile points**: the product
  `|Phi>_{01} (x) |Phi>_{23}` and `GHZ_4` have identical one-party spectra
  `(1/2,1/2)` at all four parties, while their canonical profile ranks are
  `[2,1,4,2,4,2,2]` and `[2,2,2,2,2,2,2]` (2|2 ranks `[1,4,4]` versus
  `[2,2,2]`).  Exact certificate `profile_noninjectivity`.

---

## 3. Theorem MS-2 — complete-invariant / moment hierarchy (`proved`, convexity cited)

**(a)** On the compact profile space, distinct compact subsets are separated
by a continuous function (take a point of one set outside the other and the
distance function): hence
```
M(T) = M(S)  <=>  sup_{mu in M(T)} psi = sup_{mu in M(S)} psi  for all continuous psi.
```
So the orbit-supremum family is a *complete invariant* of `M`, and every CVZ
lower quantum functional `E_theta = sup_{mu in M(T)} sum_b theta_b H(mu_b)`
(CVZ Definition 3.16) and every singleton upper quantum functional (CVZ
Theorem 3.30, which for `n = 3` covers all `theta`) is determined by `M`.

**(b)** `Delta_T` is, by the cited theorem (Mumford–Ness/Brion; 2503.22633v1
Theorem 1.2), a bounded convex polytope with rational vertices.  A compact
convex set is determined by its support function, and a rational polytope by
rational support directions, so
```
Delta_T = Delta_S  <=>  Lambda_w(T) = Lambda_w(S)  for all rational w in Q^d.
```
Each `Lambda_w` is an orbit-supremum, hence `M`-determined.  The remaining open
question is the reverse direction for *all* spectral points: **OPEN-M1**.  A
corollary for orientation: a moment functional built from a *single* cut
(collapsing by MS-3) or a linear support functional at one cut rank can never
distinguish matched-profile pairs; only genuine multi-cut trade-offs can.

*Honest note.*  The Hausdorff moment formulation ("the moment hierarchy
determines the region") is recorded in the provenance block, but the proof
used here is the stronger direct separation argument, which needs no
moment-problem input.

---

## 4. Theorem MS-3 — single-cut Rényi/moment collapse no-go (`proved`)

**Claim.**  For every cut `A`, every `alpha in [0,inf]` and every pure tensor
`T`,
```
sup_{g in GL} R_alpha(rho_A(gT)) = log_2 r_A(T),
inf_g p_k(rho_A(gT)) = r_A(T)^{1-k}   (k >= 1, equality iff the marginal is flat),
sup_g p_k(rho_A(gT)) = 1              (attained in the closure).
```
**Proof.**  Rank of the marginal = rank of the flattening = `r_A(T)`, which is
`G_GL`-invariant.  A probability spectrum of rank `<= r` is majorised by the
flat spectrum on `r` symbols, and Rényi entropies are Schur-concave, so
`R_alpha <= log_2 r`.  The whitening filter with squared weights `s_i =
1/g_i` (`g_i` the nonzero diagonal of a diagonal Gram, or the Gram itself in
general, via `G^{-1/2}`) makes the marginal exactly flat, so the bound is
attained.  For power sums, `sum_i lambda_i^k >= r (1/r)^k = r^{1-k}` by Jensen
with equality iff flat, and `sup_g lambda_max = 1` by the rank-1 limit.
**Consequences.**  (i) all single-cut Rényi/power-sum orbit-suprema coincide
with the cut-rank gauge point `sum_b theta_b log_2 r_b` when `theta` is
supported on one cut; (ii) they take equal values on all matched-profile
pairs; (iii) they are not spectral points (not additive: for `M_2 = <2,1,1>
(x) <1,2,1> (x) <1,1,2>` the cut ranks are `1,1,1` while `r(M_2) = 4`, so
`log r` is not additive — the exact multiplicativity witness used by the
committed balanced lane).  **Hence the entire non-trivial geometry of `M`
resides in multi-cut weightings `theta`.**

**Exact certificates** (`renyi_collapse`): six rational spectra — flat rank 2,
3, 4 and non-flat `(2/3,1/3)`, `(1/2,1/3,1/6)`, `(1/2,1/4,1/8,1/8)` — with
exact `Q[log_2 p]` values of `H`, `R_2`, `R_inf`, `R_0`, exact rational
Jensen bounds `p_k >= r^{1-k}` for `k = 2,3,4`, exact `alpha = 1/2` squaring
bound, exact lucky equality test `H = log_2 r <=> flat`, exact whitening
(`s_i g_i = 1`), and `lambda_max > 99999/100000` for the rational probe filter
`diag(N,1)` with `N = 10^6` (value `250000/250001`).

---

## 5. Theorem MS-4 — restriction monotonicity, strictness, failure of converse (`proved`)

* If `S <= T` (possibly singular local maps) then every filter of `S` is a
  filter of `T`, so `M(S) subseteq M(T)`, `Delta_S subseteq Delta_T` and
  `F_psi(S) <= F_psi(T)` for every continuous `psi` (orbit-suprema are
  restriction-monotone; they are multiplicative only when `psi` is additive
  under the eigenvalue-product convolution, i.e. for weighted Shannon
  entropy, which reproduces CVZ).
* **Strictness witness (exact).**  `S = (|0><0| + |0><1|)(x) I (x) I applied
  to GHZ_3` equals `|0>_0 (x) (|00>+|11>)_{12}` (verified as an exact tensor
  identity), so `S <= GHZ_3`, with profile ranks `[1,2,2]` versus `[2,2,2]`.
  Every filter of `S` has a rank-1 party-0 marginal (checked on four rational
  invertible probe filters plus the structural proof), hence every point of
  `Delta_S` has party-0 spectrum `(1,0)`, while `(1/2,1/2,0)^3 in
  Delta(GHZ_3)`.  So `Delta_S` is strictly smaller.
* **Converse fails.**  `Delta`-inclusion is not sufficient for restriction
  (cited 2503.22633v1 Sec. 1: distinct generic `GL`-orbits share the full
  Kronecker polytope whenever `abc > a^2+b^2+c^2`, e.g. format `(3,3,4)` with
  `36 > 34`), and `Delta`-inclusion is not necessary for `<~` (MS-8/(5)).

---

## 6. Theorem MS-5 — `n = 2` completeness (`proved`)

Let `T` be a complex bipartite tensor, i.e. a matrix `M`.  Then
`rho_1 = M M^dag`, `rho_2 = M^dag M` have equal spectra, so
`Delta_T = {(p,p) : p majorised by s(T)^2}` (diagonal majorisation polytope).
Consequences:

1. `Delta_T = Delta_S` iff the squared Schmidt spectra agree up to permutation
   (the maximal elements of `{p : p ≺ s^2}` are the permutations of `s^2`),
   iff `GL.T = GL.S`, iff `S <= T` and `T <= S`.
2. Restriction on bipartite tensors is exactly rank order, so every universal
   spectral point is `f(rank)`; multiplicativity gives `f(rs) = f(r)f(s)`,
   additivity `f(r+s) = f(r)+f(s)` and normalisation `f(1) = 1`, whence
   `f(r) = r`.  The matrix rank is the **only** universal spectral point on
   bipartite tensors (consistent with CVZ Example 1.4 gauge points).
3. Therefore for `n = 2` the moment polytope determines every universal
   spectral point, the single-copy restriction preorder and the asymptotic
   restriction preorder (asymptotic rank of a matrix is its rank).

**Exact certificate** (`n2_completeness`): `T = |00> + 2|11> in C^3 (x)
C^3`; both marginal spectra equal `(4/5,1/5,0)`; the explicit rational filter
`A = diag(1, 1/2, 0)` attains the flat point `(1/2,1/2,0)` exactly (Schmidt
reciprocity preserved); the forced rank table `f(1..8) = 1..8` satisfies
multiplicativity on all products `ab <= 8`.

---

## 7. Theorem MS-6 — strict hierarchy; the CVZ vector does not determine the region

**(a) `B` does not determine the CVZ vector (`proved`).**  `D_2` and `W_3` are
`B`-matched with spectrum `{1/3,2/3}`; uniform CVZ values are exactly `1` bit
(`F = 2`) for `D_2` and `log_2 3 - 2/3` bits (`F = (27/4)^{1/3}`) for `W_3`,
with gap `(1/3) log_2(32/27) > 0` (exact integer witness `32 > 27`).  `D_2` is
in the GHZ class (`GHZ_3 in GL.D_2`), so `lambda = (1/2,1/2,1/2) in
Delta(D_2)`; the WDGC13 W-class polytope requires `lambda_1+lambda_2+lambda_3
>= 2` in largest-eigenvalue coordinates, and `3/2 < 2`, so `lambda notin
Delta(W_3)`.  The separating object is the linear support functional
`w = -(1,1,1)`: supremum `-3/2` on the full three-qubit box (`D_2`), `-2` on
the pyramid (`W_3`).  The CVZ value on the pyramid is attained at the
symmetric boundary point `(2/3,2/3,2/3)` by concavity and symmetry of the
binary entropy (`h(2/3) = h(1/3)`), giving `log_2 3 - 2/3` exactly.

**(b) The CVZ vector does not determine a convex spectral region
(`proved`, region level).**  In the 3-qubit largest-eigenvalue box `[1/2,1]^3`
take `P1 = {(1/2,1/2,1/2)}`, `P2 = conv{P1, (1,1/2,1/2)}`, `P3 = [1/2,1]^3`.
Since `h <= 1` with equality only at `p = 1/2` and the flat point lies in all
three, `sup_{P_i} sum_b theta_b h = sum_b theta_b = 1` bit for every `theta in
P(B)` and every `i` (verified on a 49-point rational grid of `theta` in exact
`Q[log_2 p]` arithmetic).  But the rational support functionals separate:
`w = e_1` gives `1/2, 1, 1` and `w = e_2` gives `1/2, 1/2, 1`.  So the
entropy-supremum family is strictly coarser than the region.
*Labelled honestly:* this is a statement about explicit rational convex
regions, **not** a realised tensor pair.  The tensor-level instance is
`Delta_4`/`M_2` in (c).

**(c) Tensor-level instance (`conditional`).**  `Delta_4 = U_4 = <4>_3` and
`M_2` have matched flat profile `[4,4,4]` and every CVZ quantum functional
equal to `2` bits (`F = 4`); `p_4 = (u_2|u_3|u_4)` is realised exactly as a
6-term rational squared-weight tensor (Section 8) and hence lies in
`Delta(Delta_4)` (cited `Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)`), while
`p_4 notin Delta(M_2)` is the cited 2503.22633v1 Theorem 1.4.

---

## 8. Exact `p_4` moment certificate (`proved` in-lane for membership)

| key `(i,j,k)` | squared weight |
|---|---|
| `(0,0,0)` | `1/4` |
| `(0,1,1)` | `1/6` |
| `(1,0,1)` | `1/12` |
| `(0,2,2)` | `1/12` |
| `(1,1,2)` | `1/6` |
| `(1,2,3)` | `1/4` |

Weights sum to `1`; every rest-fibre `(other two coordinates)` occurs at most
once per party value, so all three reduced Grams are exactly diagonal:
party 0 `(1/2,1/2,0,0)`, party 1 `(1/3,1/3,1/3,0)`, party 2
`(1/4,1/4,1/4,1/4)`.  Hence `p_4 = (u_2|u_3|u_4)` lies in the full moment
polytope; by the cited equality `Delta(U_4) = Delta(full)`, `p_4 in
Delta(Delta_4)`; non-membership in `Delta(M_2)` is Theorem 1.4 (external).

---

## 9. Theorem MS-7 — exact pair ledger and noncommutative twists

**Balanced 1-uniform rigidity (`proved`).**  If `T,S` are balanced and
`S = (x A_i) T` with `A_i in GL`, tracing out all but party `i` gives
`A_i A_i^dag = c_i I`, so by polar decomposition each `A_i` is a nonzero
scalar times a unitary; on balanced tensors GL-equivalence equals
LU-equivalence up to scalar.  `Delta_4, M_2, Y_3, U_3, T_trivial, T_pauli,
T_alternating, OA_plus, OA_minus, K_4` are all 1-uniform balanced (exact).

**Master ledger (all ranks/flatness/spectra recomputed exactly here; CVZ
values are the lower quantum functionals, which on flat profiles also equal
the laminar upper ones; for `n = 3` all `theta`, for `n = 4` canonical
uniform / singleton / `2|2` orbit weightings).**

| tensor/pair | arity/dims | support | profile ranks | all flat | CVZ values (bits) | status |
|---|---|---|---|---|---|---|
| `Delta_4 = U_4 = <4>_3` | 3/(4,4,4) | 4 | `[4,4,4]` | yes | `2` | `p_4 in Delta`; paired with `M_2` |
| `M_2` (2×2 matmul) | 3/(4,4,4) | 8 | `[4,4,4]` | yes | `2` | `p_4 notin Delta` (cited Thm 1.4) |
| `A_trivial` (`F_2^2`) | 3/(4,4,4) | 16 | `[4,4,4]` | yes | `2` | `GL`-equal to `16 Delta_4` |
| `A_pauli` | 3/(4,4,4) | 16 | `[4,4,4]` | yes | `2` | `GL`-equal to `4 M_2` |
| `A_alternating` | 3/(4,4,4) | 16 | `[4,4,4]` | yes | `2` | `GL`-equal to `A_trivial` |
| `Y_3 = <3>_3` | 3/(3,3,3) | 3 | `[3,3,3]` | yes | `log_2 3` | rank 3; `M`-equality open |
| `U_3 = cw_2` | 3/(3,3,3) | 6 | `[3,3,3]` | yes | `log_2 3` | rank `>= 4` (proved), `= 4` over `C` (cited) |
| `D_2` | 3/(2,2,2) | 2 | `[2,2,2]` | no `{2/3,1/3}` | `1` | separates from `W_3` |
| `W_3` | 3/(2,2,2) | 3 | `[2,2,2]` | no `{2/3,1/3}` | `log_2 3 - 2/3` | separated from `D_2` |
| `T_trivial/T_pauli/T_alt` | 4/(4,4,4,4) | 16 | `[4,4,16,4,16,4,4]` | yes | `18/7`; `2`; `10/3` | PT ranks `4,16,4`; `M`-equality open |
| `OA_plus/OA_minus` | 4/(4,4,4,4) | 16 | `[4,16,16,4,16,4,4]` | yes (maximal rank) | `20/7` | `M`-equality open |
| `K_4` | 4/(4,4,4,4) | 16 | `[4,4,16,4,4,4,4]` | yes | `16/7` | not matched to `D_4/Q_8` |
| `T_D4 / T_Q8` | 4/(8,8,8,8) | 512 | `[8,8,20,8,8,8,8]` | no (mask 5) | n/a | LU-equivalent (cited) — negative |
| `\|Phi>_{01}(x)\|Phi>_{23}` | 4/(2,2,2,2) | 4 | `[2,1,4,2,4,2,2]` | yes | one-party `(1/2,1/2)^4` | `pi` non-injective witness |
| `GHZ_4` | 4/(2,2,2,2) | 2 | `[2,2,2,2,2,2,2]` | yes | one-party `(1/2,1/2)^4` | same one-party data |

**Partial transpose (`exact`, 16×16 rational ranks).**  PT-rank of `rho_01` is
`4` for `T_trivial`, `16` for `T_pauli`, `4` for `T_alternating` (matching the
committed values); the spectator filter `diag(1,2,1,1)` on party 2 of
`T_trivial` changes the value `4 -> 16`, certifying that partial-transpose rank
is an `LU`-only invariant and not a restriction monotone.  Non-`GL` therefore
comes from the 1-uniform rigidity lemma, not from the partial transpose.

**Noncommutative twist family over `G = F_2^2` (`exact`).**  Normalised `±1`
2-cocycles `q: G x G -> F_2` (`alpha = (-1)^q`, `q(0,b) = q(a,0) = 0`) form a
`4`-dimensional `F_2` space (`16` cocycles; independently confirmed by brute
force over all `2^9 = 512` assignments).  The coboundary image
`delta f(a,b) = f(a)+f(b)+f(a+b)` is `1`-dimensional (its kernel is the
`2`-dimensional space of homomorphisms), so `dim H^2(F_2^2; F_2) = 3`,
consistent with `H^*(F_2^2; F_2) = F_2[t_1,t_2]` and `dim H^2 = 3`.  The
achievable local diagonal gauges `beta: G -> C^*` with `delta beta in {±1}`
are exactly `16` and act on the cocycles by XOR; the resulting gauge orbits
are **two orbits of size 8**, matching the two alternating-bicharacter classes
(`dim` of alternating bicharacters `= 1`).  Twisted group algebra
`u_a u_b = alpha(a,b) u_{a+b}`: the centre is spanned by `u_a` with `a` in the
radical of the alternating form (`c_a (alpha(a,b) - alpha(b,a)) = 0`), so
`dim Z = 4` for the trivial class (`C^4`) and `dim Z = 1` for the Pauli class
(`M_2(C)`, simple of dimension 4).  `A_alternating` is in the trivial class
(its alternating part vanishes), hence `GL`-equivalent to `A_trivial` via the
diagonal gauge `f(a) = (-1)^{a_1 a_2}` — an exact certificate.

**Exact `GL` relations (`integer matrices`, recomputed).**
* Walsh–Hadamard `F[x][a] = (-1)^{popcount(x&a)}`: `F^2 = 4I`, `det F = 16`,
  and `(F x F x F) A_trivial = 16 Delta_4` (exact tensor equality).
* Wedderburn `Phi` (columns the row-major vectorisations of
  `I, Z, X, ZX`): `det Phi = 4`, `(Phi x Phi x Phi) A_pauli = 4 M_2^{mult}`;
  composing party 2 with the transpose permutation `P` (`det P = -1`) gives
  `4 M_2` in the 2503.22633 labelling (exact tensor equality).
* Diagonal gauge `f(a) = (-1)^{a_1 a_2}` maps `A_alternating` to `A_trivial`.

Consequence: the noncommutative twist (`C^4` versus `M_2(C)`) is invisible to
`B` and to every CVZ quantum functional, and produces a strict `M`/`Delta`
difference conditionally on Theorem 1.4; no universal spectral point or
asymptotic restriction separator follows without `omega > 2`.

---

## 10. Exact rank bounds for `Y_3` versus `U_3` (`proved`)

* `rank(Y_3) = 3`: flattening rank gives `>= 3`, and `Y_3 = sum_i |iii>` has
  three rank-one terms.
* `rank(U_3) >= 4`: the party-0 slice space of `U_3` is the 3-dimensional
  space spanned by `M(e_0) = diag(0,1,1)`, `M(e_1) = E_{01}+E_{10}`,
  `M(e_2) = E_{02}+E_{20}`, i.e. matrices
  `M(alpha,beta,gamma) = [[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]]` with
  `det M = -alpha(beta^2+gamma^2)` (verified exactly on the integer box
  `|alpha|,|beta|,|gamma| <= 4`, 729 evaluations).  Every singular member has
  rank 2 (for `alpha = 0` the rank is 2 whenever `(beta,gamma) != 0`; for
  `beta = gamma = 0` the rank is 2 for `alpha != 0`), so the slice space
  contains **no** rank-one element.  In any decomposition
  `U_3 = sum_{i<=r} a_i (x) b_i (x) c_i` the slice space is contained in
  `span{b_i c_i^T}`, a span of `r` rank-one matrices; `r = 3` would force the
  3-dimensional slice space to equal that span and hence to contain a rank-one
  element, a contradiction.  So `r >= 4`.  (The matching upper bound
  `rank_C(U_3) = 4` is cited from the committed Round-17 `Q(i)` decomposition
  and border-rank computation.)
* Hence `Y_3` and `U_3` are **not** `GL`-equivalent while their complete flat
  profiles `[3,3,3]` and every CVZ value (`log_2 3`) agree.  Whether
  `M(Y_3) = M(U_3)` remains **OPEN-M3**.

---

## 11. Theorem MS-8 — `omega > 2` equivalence and the asymptotic no-go

Let `xi` range over universal spectral points.

1. `xi(U_4) = xi(<4>_3) = 4` for every `xi`, because `U_4 = <4>_3` and spectral
   points are normalised on diagonal tensors (CVZ Example 1.4 / Sec. 1.2).
2. `xi(Delta_4) <= xi(M_2)` for every `xi`, since `Delta_4 <~ M_2`
   (Strassen `Q~(M_2) = 4`, carried).
3. Equivalence chain (`proved` from cited ingredients):
   ```
   omega > 2  <=>  R~(M_2) = 2^omega > 4
              <=>  exists universal spectral point xi with xi(M_2) > 4 = xi(Delta_4)
              <=>  M_2 is not an asymptotic restriction of Delta_4
   ```
   using `R~(a) = max_xi xi(a)` (CVZ Proposition 1.6) and the
   characterisation of asymptotic restriction by spectral points (CVZ
   Theorem 1.1).  Exact arithmetic: `2^omega > 4` for `omega = 5/2`
   (`2^5 = 32 > 16`) and `omega = 3` (`2^3 = 8 > 4`), false at `omega = 2`
   (`4 = 4`).
4. **If `omega = 2`** then `xi(M_2) <= R~(M_2) = 4 = xi(Delta_4)` for every
   `xi`; combined with (2), **every** universal spectral point takes the same
   value on `Delta_4` and `M_2`, while `Delta(Delta_4) != Delta(M_2)` still
   holds (conditional on Theorem 1.4).  So conditionally on `omega = 2` the
   moment polytope is strictly finer than the full spectral-point value
   vector at this pair — yet this does not settle OPEN-M1 (equality of `M`
   forcing equality of all `xi`).
5. **Asymptotic restriction does not imply moment polytope inclusion**
   (cited 2503.22633v1 Theorem 1.9; Example 4.4 is exactly `U_{m^2} <~ M_m`
   with `p_4 in Delta(U_4) \ Delta(M_2)`).  Hence `T -> Delta_T` (and `T ->
   M(T)`) is not monotone for `<~` and cannot determine the asymptotic
   restriction preorder.  By contrast, for `n = 2` it does determine it
   (MS-5).
6. Degeneration *does* imply inclusion (cited Proposition 2.7), and for the
   degenerate format `M_{a,1,b}` (one 1-dimensional leg) restriction,
   degeneration, `Delta`-inclusion and membership of the uniform point
   `(u_a|u_b|u_{ab})` are all equivalent (cited Corollary 4.7) — a positive
   boundary case next to MS-5.

**Coherent extraction (relations only).**  `Q` and `Q~` are not spectral
points (`Q~` fails multiplicativity, witness `M_2`), and `Q_M` is
basis-dependent.  Exact integer cube bracket for `c = 9/2^{4/3} =
(729/16)^{1/3}`: `3571652/10^6 < c < 3571653/10^6` (integer cubes) and
`c^2 > 6` (`531441 > 55296`).  Coherent `Q~(T_trivial), Q~(T_pauli) in
[(729/16)^{1/3}, 4]` remains open (conditional monomial lower bound from
Kleinberg arXiv:1605.08416v1).

---

## 12. Conflation-risk register

- **C1** `B(T)` (one marginal point) versus `M(T)` (the whole filtered
  region) versus `Delta_T = pi(M(T))` (its one-party shadow).
- **C2** `n = 3` (`pi` is a bijection, so `M` and `Delta` coincide) versus
  `n >= 4` (`2|2` cuts add data; `pi` is not injective on profile points).
- **C3** CVZ vector (entropy maxima) versus the region: strictly coarser
  (MS-6b), at tensor level conditionally (Theorem 1.4).
- **C4** orbit-supremum (always `M`-determined) versus universal spectral
  point (needs multiplicativity/additivity; OPEN-M1).
- **C5** single-cut orbit-supremum (collapses to cut ranks, MS-3) versus
  multi-cut trade-off (the real geometry).
- **C6** `LU` invariant (partial-transpose rank) versus `GL` invariant versus
  monotone: the spectator-filter witness `4 -> 16`.
- **C7** `n = 2` (complete determination, MS-5) versus `n >= 3` (failures).
- **C8** region-level certificate versus realised tensor pair (MS-6b vs
  MS-6c).

---

## 13. Open ledger and honest limits

- **OPEN-M1** For `n >= 3`, does `M(T)=M(S)` imply `xi(T)=xi(S)` for every
  universal spectral point `xi`?  (True for `n = 2`, MS-5.)
- **OPEN-M2** For `n >= 4`, is `M`-equality strictly finer than
  `Delta`-equality?  Only profile-point non-injectivity of `pi` is proved.
- **OPEN-M3** `M(Y_3) = M(U_3)`?  **OPEN-M4** `M(T_trivial) = M(T_pauli)`?
  **OPEN-M5** `M(OA_plus) = M(OA_minus)`?
- **OPEN-M6** Explicit universal spectral point separating `Delta_4`/`M_2` ⇔
  `omega > 2`.
- **OPEN-M7** Are there non-entropic orbit-suprema that are universal
  spectral points?  (Single-cut Schur-concave families collapse by MS-3.)
- **OPEN-M8** Coherent `Q~(T_trivial), Q~(T_pauli)` inside
  `[(729/16)^{1/3}, 4]`; non-cut spectral points.

Residual risks (also in `data/results.json["residual_risks"]`): unrefereed
`2503.22633v1` (Theorem 1.4, Theorem 1.9, Example 4.4) used as a premiss;
carried Strassen values (`Q~(M_2)=4`, `R~(M_2)=2^omega`, `rank(M_2)=7`);
WDGC13 pyramid inequality read from the classification and not re-proved;
the MS-6b certificate is region-level, not a tensor pair; the `D_4/Q_8`
local unitary and `rank_C(U_3) = 4` are cited from committed Round-17 text;
all finite certificates are bounded (support <= 512, Gram side <= 64,
charpoly side <= 6, cocycle enumeration over 9 free bits, gauge enumeration
over 256 tuples); no priority or novelty over CVZ, Strassen, WDGC13,
2503.22633, the classical moment problem, Rényi/Faddeev or any committed
sibling lane is claimed.

---

## 14. Primary sources (exact versions, URLs, labels, response ids)

Fetched before any lane edit; full metadata and snippet hashes in
`data/results.json["primary_sources"]`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851`; fetch response `my0tsxr3razusg`.
   Used: Theorem 1.1, Example 1.4, Proposition 1.6, Sec. 1.2–1.3,
   Definition 3.15/3.16, Theorem 3.30, Corollary 3.31.
2. **VBCLNWZ25** — M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter,
   J. Zuiddam, *The moment polytope of matrix multiplication is not maximal*,
   `arXiv:2503.22633v1` (28 Mar 2025); DOI `10.48550/arXiv.2503.22633`;
   `https://arxiv.org/abs/2503.22633` and
   `https://arxiv.org/html/2503.22633v1`; fetch responses `my0tsxvf8rdzai`
   (abstract) and `my0tszwqi23ch4` (HTML full text).  Used: Definition 1.1,
   Theorem 1.2, Theorem 1.4, Corollary 1.5, Theorem 1.6, Corollary 1.7,
   Theorem 1.9, Proposition 2.7, Example 4.4, Corollary 4.7, the remark
   `Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)` and the generic-full-polytope
   remark (`abc > a^2+b^2+c^2`).  Unrefereed v1 preprint.
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes: Multiparticle Entanglement from Single-Particle Information*,
   `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013) 1205–1208;
   DOI `10.1126/science.1232957`; `https://arxiv.org/abs/1208.0365`; fetch
   response `my0tsyz67lkgfe`.  Used: three-qubit entanglement polytopes in
   largest-eigenvalue coordinates; W-class upper pyramid
   `lambda_1+lambda_2+lambda_3 >= 2`; GHZ-class = whole polytope.
4. **MOMENT** — classical Hausdorff moment problem uniqueness on a compact
   interval (open textbook chapter, `https://www.imath.kiev.ua/~golub/ref2/
   The-Moment-Problem.pdf`), search response `my0tsu50x47hy6`.  Used only as
   background for the remark in MS-2.
5. **RENYI61** — A. Rényi, *On measures of entropy and information* (1961),
   product additivity and Schur-concavity of Rényi entropies, via a fetched
   review (`https://business.gwu.edu/.../Refik-soyer_Information.pdf`),
   search response `my0tsu50x47hy6`.  Used: general `alpha`; the in-lane
   proof covers `alpha = 1, 2, 3, 4, inf, 0, 1/2` exactly on rational
   spectra.
6. **Carried / not re-fetched:** Strassen 1969 (`rank(M_2) = 7`), Strassen
   1987/1988 (`Q~(M_2) = 4`, `R~(M_2) = 2^omega`, `U_{m^2} <~ M_m`),
   Kleinberg `arXiv:1605.08416v1` (`Q~_M = 9/2^{4/3}`), Alman–Li
   (`R~(cw_2) < 3.931`) and the committed Round-17 `Q(i)` decomposition for
   `rank_C(U_3) = 4` and the `D_4/Q_8` unitary are carried as unverified
   primary metadata (recorded honestly).

Quote hashes are SHA-256 over the declared ASCII snippets listed in
`primary_sources[*].verified_ascii_snippet_sha256`; they are provenance checks
for the recorded snippets, not full-document hashes.

---

## 15. Reproducibility

```
python3 -m experiments.round18_moment_spectral.run_all
python3 -m pytest -q tests/test_round18_moment_spectral.py
```

Deterministic (`sort_keys=True`, `indent=2`, trailing newline), 22 checks
(`C01`–`C22`), 0 failures, no floats in the results, source/result SHA-256 and
byte counts in `manifest.json`.  Owned files: `__init__.py`, `core.py`,
`sections.py`, `run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; tests `tests/test_round18_moment_spectral.py`.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma in Section 9 is **refuted** by GHZ_3/GHZ_4 nonunitary stabilizers (R18AR-04). PT ranks remain exact LU invariants and not GL invariants; non-GL of T_trivial/T_pauli uses R18AR-06/08 determinant and full-rank singleton rigidity.
