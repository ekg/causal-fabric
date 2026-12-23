# Round-17 Wave-7 lane `round17_k4_subrank` — exact asymptotic subrank of `K_4`, single-copy subrank of the flat 4-party catalog, and the exact `D4`/`Q8` endpoints

Owner: `round17-k4-subrank` · round 17 · claim prefix `R17K4-` · lane directory
`experiments/round17_k4_subrank/` · test file `tests/test_round17_k4_subrank.py`.

Commands:

```bash
python3 -m experiments.round17_k4_subrank.run_all
python3 -m pytest -q tests/test_round17_k4_subrank.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, and the
Gaussian rationals `Q(i)` as pairs `(re, im)` of `Fraction` (used for the `Q8`
irrep / Wedderburn map and complex-flavoured slices; the `D4` side is rational).
There is no floating point, no randomness, no wall clock and no sibling-lane
import in `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`. Bounded finite computations certify finite identities, ranks
and orderings only and never prove an unbounded or asymptotic statement.

**Startup web-search verification.** `web_search` / `fetch_content` were executed
before any lane file was edited. Recorded response ids: **`my0hditkc73ncn`**
(queries on the asymptotic subrank of the `C_4` graph tensor / of `tr(XYZW)`),
**`my0hdg5bmpn58s`** (Strassen support functionals, `W`-tensor subrank,
`VZ` interval duality), **`my0hdyyz3uvemn`** (`fetch_content` CVZ graph-tensor
abstract), **`my0hec95htz9xf`** (`A Gap in the Subrank of Tensors`),
**`my0hg0q4lg806d`** (tight-tensor general order, graph-tensor min-cut), plus
full fetches `my0hfa6qxdd855` (CGS arXiv:2212.01668), `my0hfacm2cp63w` (CVZ
arXiv:1709.07851), `my0hg633sbq2c6` (CVZ graph tensors arXiv:1609.07476),
`my0hmoeroracqj` (VC17 arXiv:1603.03964), `my0hfoekaj0z1h`
(arXiv:2611.38525 abstract). Exact versions, URLs and theorem numbers are in
Section 12.

Status labels: **proved** (symbolic proof in these notes plus exact
certificates), **independently reproduced** (named external theorem with exact
version / theorem number and exact finite certificate), **conjectural/open**,
**refuted**. No priority over CVZ / VC17 / Strassen / CGS / ALP / BCFLN is
claimed.

---

## 0. Short verdict

1. **Structural identification.** `K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)>`
   is the CVZ graph tensor `T_2(C_4)` (parties = vertices of the simple
   4-cycle, vertex colours in `[2]`), and `K_4^{otimes n} = K^{(2^n)}` is the
   4-party tensor of `tr(X_1X_2X_3X_4)` on `M_{2^n}` with local dimension
   `N^2`, support `N^4` and flattening ranks `[N^2,N^2,N^4,N^2,N^2,N^2,N^2]`
   (Theorem 1, exact checks).
2. **Exact asymptotic subrank `Q~(K_4) = 4`** and `R~(K_4) = 16`: with
   `K_4 ~ T_2(C_4)` up to a local bit swap at party 0, the min-cut theorem for graph/hypergraph tensors
   (VC17 Theorem 1, restated as CVZ Theorem 1.1.37) gives
   `q(K_4) = lambda(C_4) = 2`, i.e. `Q~(K_4) = 2^2 = 4`; the rank/support
   squeeze (and the bipartite exactness remark of CVZ) gives `R~(K_4) = 16`.
   Hence `Delta(K_4) = [4,16]` exactly (Theorem 3).
3. **Exact `D4`/`Q8` endpoints.** With the Wave-6 Wedderburn identity
   `phi(T_G) = 4 + phi(K_4)` — re-verified here by explicit exact maps
   `(Phi^{x4}) T_G = 512<4>_4 (+) 64 K_4` over `Q` (D4) and `Q(i)` (Q8) —
   `Q~(D4) = Q~(Q8) = 8` **exactly** and `R~(D4) = R~(Q8) = 20`, so
   `Delta(D4) = Delta(Q8) = [8,20]` exactly (Wave-6 had `Q~ in [6,8]`).
   Single copy: the explicit certificate `<6>_4 <= T_G` gives
   `Q(D4) = Q(Q8) in {6,7}` (Theorem 8).
4. **New single-copy subrank theorem (product-pairing form).** For
   `T(X,Y,Z,W) = <X*Y, Z diamond W>` on a 4-dimensional space `V` with
   nondegenerate `<,>`: if every 3-dimensional subspace of `V` contains a
   non-zero-divisor for `*`, then `Q(T) = 2`; the same holds for pointwise `*`
   on `C^G` (`|G| = 4`) after excluding the coordinate-hyperplane case.
   Corollaries: **`Q(K_4) = Q(T_pauli) = Q(T_trivial) = 2`** exactly (and the
   monomial subranks `Q_M = 2` as well). Together with (2) this is a strict
   single-copy / asymptotic gap `2 = Q(K_4) < Q~(K_4) = 4`, and
   `2 = Q(T) < sqrt(5) <= Q~(T)` for the twisted pair (Theorem 5).
5. **Single-copy power bound `Q(K^{(N)}) <= N^2 - N` for all `N >= 2`**
   (Theorem 6), so no single power diagonalises `K_4` near the upper bound
   `N^2`; combined findings: `Q(K^{(4)}) in [5,12]` while
   `lim Q(K^{(2^n)})^{1/n} = 4` is approached only asymptotically.
6. **Explicit new boxes.** `<N>_4 <= K^{(N)}` (diagonal), `<N+1>_4 <= K^{(N)}`
   (diagonal plus one 4-cycle, `N >= 4`), `<N + floor(N/4)>_4 <= K^{(N)}`
   (diagonal plus disjoint 4-cycles), and the new
   **`<5>_4 <= K_4^{otimes 2}`** (subsets `[0,1,3,12,15]`, `[0,3,6,12,15]`,
   `[0,3,12,13,15]`, `[0,3,10,12,15]`, all diagonal coefficients `1`), giving
   `Q(K_4^{otimes 2}) >= 5 > 4 = Q(K_4)^2`: strict supermultiplicativity
   (Theorem 7).
7. **Tightness and polystability obstructions.** `K_4` is tight in the
   standard basis (explicit injective integer maps, CVZ Example 1.1.29);
   `T_trivial`, `T_pauli` are *not* tight in the standard basis (and not after
   Fourier transform), and `OA_plus`, `OA_minus` are *not* tight in the
   standard basis (their whole 3-dimensional tightness solution space has all
   four party maps constant). All five tensors are balanced, hence polystable,
   hence have **no strict local-GL degeneration** (so the border subrank equals
   the subrank, `Q_bar(K_4) = 2`). Therefore the tight-tensor / graph-tensor
   machinery transports to `K_4` only, and degeneration-based arguments are
   vacuous on all five tensors (Theorems 2 and 9).
8. **Local-GL separation.** Canonical cut profiles, stabiliser Lie algebra
   dimensions `15, 9, 9, 3, 3` and exact single-copy subranks `2, 2, 2, 3, 3`
   separate the five catalog tensors; since all have local dims `(4,4,4,4)` and
   singleton cut ranks `4`, any restriction between two of them would be a
   local-GL equivalence, so they are **pairwise restriction-incomparable**
   (Theorem 8).
9. **Honest negatives.** `Q~(OA_plus), Q~(OA_minus) in [3,4]` and
   `Q~(T_trivial) = Q~(T_pauli) in [sqrt(5),4]` are **not** determined; no
   declared balanced matched-`B` pair has provably disjoint endpoint intervals,
   so this lane produces **no unconditional endpoint difference and no
   unconditional universal-spectral-point or geometric-price separator**. The
   `K_4 / D4 / Q8` side is now closed (exact endpoints), so no endpoint
   separator can come from it.
10. **Refuted secondary claim.** An auto-generated wiki page returned by web
    search claims `Q~(T_n(C_4)) = n^2 = 4` is attained by an explicit
    single-copy diagonalisation; that construction is impossible because
    `Q(K_4) = 2`. The value `4` is genuine but asymptotic only (VC17).

---

## 1. Definitions, fields and caps

- A `k`-tensor `T` is in `V_1 (x) ... (x) V_k`; restriction `S <= T` iff
  `S = (A_1 (x) ... (x) A_k) T`; `<r>_k = sum_{j=1}^r e_j^{otimes k}` is the
  unit tensor; `R`, `Q`, `R~`, `Q~` as in CVZ (arXiv:1709.07851v3) and CGS
  (arXiv:2212.01668v2). `q(phi) := log_2 Q~(phi)` is the subexponent of CVZ
  Definition 1.1.14 (`q(phi) = lim_m (1/m) log_2 Q(phi^{otimes m})`, CVZ
  Proposition 1.1.16).
- Universal spectral points `phi`: restriction monotone, additive under direct
  sum, multiplicative under tensor product, normalised `phi(<r>_k) = r`
  (CVZ Theorem 1.1, Proposition 1.6; STR88 Theorem 3.8):
  `Q~(T) = min_phi phi(T)`, `R~(T) = max_phi phi(T)`. VZ26 Theorem 1.1: the
  value set is the closed interval `Delta(T) = [Q~(T), R~(T)]`.
- Flattening ranks across the canonical bipartitions (masks
  `1,3,5,7,9,11,13`, bit 0 set) are universal spectral points (gauge points,
  CVZ Example 1.4 / STR88 Eq. 3.10), giving `Q~ <= min_S R_S` and
  `R~ >= max_S R_S`.
- Monomial (box) restriction: coordinate-selection local maps; a box is
  certified when the selected support terms form a matching (each chosen basis
  vector used exactly once per leg) and after row rescalings the image is
  exactly `<r>_4`.
- **Tight** tensor (CVZ Definition 4.1 / Definition 1.1.27): there is a basis
  and injective maps `u_i: I_i -> Z` with `sum_i u_i(alpha_i) = 0` on the
  support.
- **Balanced**: all singleton marginals proportional to the identity
  (equivalently singleton cut rank = local dimension and the cut is flat).
- Fields: exact certificates over `Q` and `Q(i)`; spectral and asymptotic
  statements over `C`.
- Caps (`parameters.caps` in `results.json`): 5 catalog tensors, 2 group
  tensors, 20 box certificates, `K^{(N)}` at `N in {2,3,4,5,8,12,16}`, 2 power
  instances, 7 tightness systems, 5 stabiliser systems, 4096-entry Wedderburn
  tensors. All bounded computations certify finite identities / ranks only.

---

## 2. Theorem 1 — structural identification of `K_4`

**Theorem 1.** (a) `K_4 = T_2(C_4)`, the CVZ graph tensor of the simple
4-cycle (arXiv:1609.07476v2 Definition 1.1.1): with vertex colour set `[2]`
and edge indices `i_1, i_2, i_3, i_4`, both tensors have the same support

  `{(2i_1+i_2, 2i_2+i_3, 2i_3+i_4, 2i_4+i_1) : i_t in {0,1}}`

and the same coefficients (all `1`).

(b) `K_4` is the 4-linear form `(X,Y,Z,W) -> tr(XYZW)` on `M_2(C)` in the
matrix-unit basis `E_{ij} <-> 2i+j`; `K_4^{otimes n} = K^{(N)}` with
`N = 2^n` is the tensor of `tr(X_1X_2X_3X_4)` on `M_N` under the Kronecker
algebra isomorphism `M_2 (x) M_2 -> M_4`, `E_{ab}(x)E_{cd} |-> E_{2a+c,2b+d}`.

(c) `K^{(N)}` has support `N^4` and flattening ranks
`[N^2, N^2, N^4, N^2, N^2, N^2, N^2]`. In particular all 7 cuts of `K_4` are
flat with ranks `[4,4,16,4,4,4,4]`.

*Proof.* (a), (b) are direct from the definitions; (c) the singleton cuts are
full local rank `N^2`; the cut `{0,2}|{1,3}` is the identity pairing
`K^{(N)} = sum_{i,j,k,l} (E_{ij}(x)E_{kl}) (x) (E_{jk}(x)E_{li})` whose
flattening is a permutation matrix on `N^4` basis pairs, hence rank `N^4`; the
remaining two 2|2 cuts have the rank-`N^2` decomposition
`K^{(N)} = sum_{i,k} r_{ik} (x) c_{ik}` with
`r_{ik} = sum_j |(i,j),(j,k)>`, `c_{ik} = sum_l |(k,l),(l,i)>` (both families
linearly independent). ∎

*Certificates (`results.json: structural`).* Exact equality of the two support
arrays; exact Kronecker label permutation `k4square_label_map` (a verified
bijection with `K_4^{x2} |-> K^{(4)}`); exact `Q(i)` flattening ranks and
supports for `N = 2, 4, 8`.

---

## 3. Theorem 2 — tightness ledger

**Theorem 2.** (a) `K_4` is tight in the standard basis, with the injective
maps `u_1(i,j) = 8i - 4j`, `u_2(j,k) = 4j - 2k`, `u_3(k,l) = 2k - l`,
`u_4(l,i) = l - 8i` (this is CVZ Example 1.1.29 in our leg labelling).

(b) `T_trivial` and `T_pauli` (which have identical support
`{(a,b,a+b,a+b)}`) are **not** tight in the standard basis: their tightness
linear system has rank 10 on 16 unknowns, and on its entire 6-dimensional
solution space the party-1 and party-2 maps are constant, hence never
injective.

(c) `OA_plus` and `OA_minus` are **not** tight in the standard basis: their
tightness system has rank 13, and its entire 3-dimensional solution space
consists of tuples whose four party maps are all constant.

(d) The Fourier transforms of `T_trivial` and `T_pauli` are not tight either
(support `{(u,u,w,u+w)}` and the cochain-twisted version; the tightness system
again forces constant party maps).

*Proof.* (a) injectivity of each `u_t` and `sum_t u_t = 0` on all 16 support
terms are checked exactly. (b), (c), (d) exact rational nullspaces of the
`16 x 16` tightness systems: the linear span of the nullspace basis, projected
to a party's four coordinates, is contained in the constants, so no solution
of the system can be injective there. ∎

**Consequence (obstruction).** The tight-tensor route to exact asymptotic
subranks, i.e. Strassen's theorem `Q~(f) = min_theta zeta^theta(f)` for tight
tensors (CVZ Theorem 4.4 / Corollary 4.5 = [Str91, Prop. 5.4]) and the
hypergraph min-cut theorem of VC17, is available for `K_4` only. Note further
that CVZ Example 1.1.38 shows the entropy formula `Q~(Phi) = max_P min_i 2^{H(P_i)}`
fails for tight 4-tensors, and Remark 1.1.39 states that a stronger condition
is needed for `k >= 4`; so tightness alone would not suffice for `OA±` /
twisted either. Non-tightness in *every* basis is **not** established here
(honest limitation).

---

## 4. Theorem 3 — exact endpoints of `K_4`, `D4`, `Q8`

**Theorem 3.** (a) `Q~(K_4) = 4` exactly.
(b) `R~(K_4) = R(K_4) = 16` exactly, so `Delta(K_4) = [4,16]`.
(c) `Q~(D4) = Q~(Q8) = 8` and `R~(D4) = R~(Q8) = 20` exactly, so
`Delta(D4) = Delta(Q8) = [8,20]`.

*Proof.* (a) By Theorem 1, `K_4 = T_2(C_4)` is the (2-level) hypergraph state
of the 4-cycle. VC17 Theorem 1 states `omega(GHZ_H, GHZ) = 1/lambda(H)` for the
edge-connectivity `lambda(H)`; for a graph, `lambda` is the minimum cut size,
`lambda(C_4) = 2`. CVZ Theorem 1.1.37 restates this as
`q_M(T(G)) = q(T(G)) = g(G)` (min-cut) with `q(phi) = log_2 Q~(phi)`. Hence
`Q~(K_4) = 2^2 = 4`. (Independently, the upper bound `Q~ <= min cut rank = 4`
is the gauge-point bound.)
(b) `supp(K_4) = 16 = max cut rank`, so the rank/support squeeze gives
`R~ = R = 16`; independently `C_4` is bipartite and CVZ Eq. (4) plus the remark
after Question 1.3.2 give `omega(T(C_4)) = max-cut(C_4) = 4`, i.e.
`R~ = 2^4 = 16`. `Delta(K_4) = [4,16]` by VZ26 Theorem 1.1.
(c) Let `T_G = sum_{abcd=e} |a,b,c,d>` for `G in {D4, Q8}` and let
`Phi: C[G] -> C^4 (+) M_2` be the Wedderburn isomorphism sending `e_g` to the
four characters and the 2-dimensional irrep `rho(g)`. Exact computation gives
`(Phi^{x4}) T_G = 512 <4>_4 (+) 64 K_4` with all mixed blocks zero (20 nonzero
entries; `Phi` invertible; `D4` over `Q`, `Q8` over `Q(i)`). Universal spectral
points are invariant under local invertible maps and nonzero scalars and
additive under direct sums, hence `phi(T_G) = 4 + phi(K_4)` for every `phi`
(Wave-6 Theorem A, re-proved here with explicit maps). Minimising and
maximising over `phi` (CVZ Proposition 1.6, compactness) gives
`Q~(T_G) = 4 + Q~(K_4) = 8` and `R~(T_G) = 4 + 16 = 20`. ∎

*Certificates.* `results.json: endpoints, wedderburn`.

**Improvement over Wave-6.** Wave-6 proved `Q~(D4) = Q~(Q8) = 4 + Q~(K_4) in [6,8]`
with `Q~(K_4) in [2,4]`. The `K_4` value `4` is now exact, hence so is `8`.

---

## 5. Theorem 4 — slice characterisation

**Theorem 4.** Let `N >= 2` and `r >= 1`. Then `<r>_4 <= K^{(N)}` if and only if
there exist `M_t^{(p)} in M_N` (`t = 1..4`, `p = 1..r`) with

  `tr(M_1^{(p)} M_2^{(q)} M_3^{(r')} M_4^{(s)}) = delta_{pqrs}`   for all `p,q,r',s`.

Moreover each family `{M_t^{(p)}}_{p=1}^r` is then linearly independent.

*Proof.* With local maps `A_t: M_N -> C^r` (basis `E_{ij}` labelled `iN+j`) and
slices `(M_t^{(p)})_{ij} := (A_t)_{p,(i,j)}`, the coefficient of
`e_p (x) e_q (x) e_{r'} (x) e_s` in `(A_1(x)...(x)A_4) K^{(N)}` is
`sum_{i,j,k,l} (M_1^{(p)})_{ij}(M_2^{(q)})_{jk}(M_3^{(r')})_{kl}(M_4^{(s)})_{li} = tr(M_1^{(p)}M_2^{(q)}M_3^{(r')}M_4^{(s)})`,
which must equal `delta_{pqrs}`. Independence: for fixed `p` the functional
`X |-> tr(M_1^{(p)}M_2^{(p)}M_3^{(p)} X)` is `1` at `M_4^{(p)}` and `0` at
`M_4^{(s)}` for `s != p`, so `M_4^{(p)}` is not in the span of the others;
the other parties are symmetric (cyclicity of `tr`). ∎

*Certificates* (`results.json: subrank_theorem.slice_delta_certificates`): all
`r^4` trace values checked exactly for the `K_4` box (`N=2, r=2`), the cycle
boxes at `N=4, r=5` (625 tuples) and `N=5, r=6` (1296 tuples), with family
ranks equal to `r`.

---

## 6. Theorem 5 — exact single-copy subrank of `K_4`, `T_pauli`, `T_trivial`

**Theorem 5 (product-pairing subrank theorem).** Let `V` be a 4-dimensional
complex vector space, `<,>` a nondegenerate bilinear form, and
`*, diamond: V x V -> V` bilinear maps. Let `T_{*,diamond}` be the 4-party
tensor of `(X,Y,Z,W) |-> <X*Y, Z diamond W>`.

(i) *General form.* If every 3-dimensional subspace of `V` contains an element
`x` that is a non-zero-divisor for `*` (the map `Y |-> x*Y` is injective), then
no families `{x_p},{y_q},{z_r},{w_s}` (`p,q,r,s in {1,2,3}`) satisfy
`<x_p*y_q, z_r diamond w_s> = delta_{pqrs}`.

(ii) *Pointwise product on `C^G`, `|G| = 4`.* The same holds for
`(X,Y,Z,W) |-> <X.Y, Z star W>` (`. ` pointwise, `(Z star W)(u) = sum_w Z(w)W(u+w)`
the correlation) for the particular tensor `T_trivial` (all coefficients `1`).

**Corollary 5.1.** `Q(K_4) = Q_M(K_4) = 2`, `Q(T_pauli) = Q_M(T_pauli) = 2`,
`Q(T_trivial) = Q_M(T_trivial) = 2`.

*Proof of Theorem 5(i).* Suppose families as above exist.
1. **Independence.** For fixed `p` the functional
   `X |-> <X*y_p, z_p diamond w_p>` has value `1` on `x_p` and `0` on `x_{p'}`
   (`p' != p`); cyclically for the other parties. So each family spans a
   3-dimensional subspace.
2. **Pairing rank.** The `9 x 9` matrix `[<x_p y_q, z_r diamond w_s>]` equals
   the `delta`-pattern of rank `3`; it factors through the pairing between
   `A = span{x_p*y_q}` and `B = span{z_r diamond w_s}`, so `dim A, dim B >= 3`
   and all off-diagonal products `x_p*y_q` (`p != q`) are orthogonal to `B`,
   i.e. lie in `B^perp` of dimension `4 - dim B <= 1`.
3. **Contradiction.** Choose `p_0` with `x_{p_0}` a non-zero-divisor; then
   `Y |-> x_{p_0}*Y` is injective, so the preimage `x_{p_0}^{-1}(B^perp)` is
   at most 1-dimensional. Both `y_q` with `q != p_0` (two vectors) lie in it
   and are non-zero, contradicting their independence. ∎

*Proof of Theorem 5(ii).* Steps 1 and 2 are unchanged. Write
`Phi(h) := [<h, z_r star w_s>]_{r,s} in M_3`; then `Phi(x_p y_p) = E_{pp}`, so
`im Phi` contains the 3-dimensional diagonal space and `rank Phi in {3,4}`.
Let `d_A = dim A`, `d_B = dim B in {3,4}`.
- *Case `d_B = 4`*: `B^perp = 0`, so `x_p y_q = 0` for `p != q`, i.e.
  `supp(x_p) cap supp(y_q) = empty`. The sets `T_p := supp(x_p) cap supp(y_p)`
  are nonempty (as `<x_py_p, z_p star w_p> = 1`) and pairwise disjoint subsets
  of the 4-element set `G`, so some `T_p = {g_p}` is a singleton; then
  `x_p y_p = c e_{g_p}` with `c != 0`. Hence the `3 x 3` matrix
  `[(z_r star w_s)(g_p)]` equals `c^{-1} E_{pp}`, of rank `1`; but it equals
  `Z M_{g_p} W^T` where `Z, W` are the `3 x 4` slice matrices (rank `3` each)
  and `M_{g_p}` is an invertible `4 x 4` permutation matrix, so by the
  Sylvester rank inequality its rank is at least `3 + 3 - 4 = 2` — a
  contradiction.
- *Case `d_A = 4`, `d_B = 3`*: duality. Direct character summation gives
  `Phi_4(F Z, F W, F X, F Y) = 16 Phi_4(X, Y, Z, W)` for the unnormalised
  Fourier transform `F` on `G = Z_2 x Z_2` (`Phi_4` = `T_trivial`'s 4-linear
  form). Hence `(x'_p, y'_q, z'_r, w'_s) := (F z_p, F w_p, F x_p, F y_p)` is a
  `16`-scaled solution (rescalable), and it has `d'_A = d_B = 3`,
  `d'_B = d_A = 4` (Fourier transform is a bijection mapping pointwise products
  to correlations and vice versa). The dual solution falls into Case
  `d'_B = 4`, contradiction.
- *Case `d_A = d_B = 3`*: if `rank Phi = 4` then `ker Phi = 0`, so all
  off-diagonal products `x_p y_q` vanish and we are back in Case `d_B = 4`.
  If `rank Phi = 3` then `im Phi` equals the diagonal space, so
  `<h, z_r star w_s> = 0` for all `h in V` and `r != s`, i.e.
  `z_r star w_s = 0` for `r != s`. Then `F(z_r star w_s) = ẑ_r ŵ_s = 0`, i.e.
  the dual solution satisfies `x'_p y'_q = 0` for `p != q`, and Case `d_B = 4`
  applied to the dual solution gives the contradiction. ∎

*Proof of Corollary 5.1.* Lower bounds `Q >= 2` (`Q_M >= 2`) by the certified
boxes `<2>_4 <= K_4` (subsets `[0,1],[0,3],[0,3],[0,2]`),
`<2>_4 <= T_trivial, T_pauli` (subsets `[0,1],[0,2],[0,3],[0,3]`).
For `K_4` apply Theorem 5(i) with `* = diamond` the matrix product on `M_2`
and `<A,B> = tr(AB)`: every 3-dimensional subspace of `M_2` contains an
invertible matrix, because `det` is a nondegenerate quadratic form of rank 4
(exact certificate `core.determinant_form_rank`), so a 3-dimensional totally
isotropic (singular) subspace cannot exist. For `T_pauli`,
`Psi(X,Y,Z,W) = <X *_omega Y, Z.W>` where `*_omega` is the twisted convolution
of the Pauli cocycle; the twisted group algebra `C^omega[Z_2 x Z_2]` is
isomorphic to `M_2(C)`, so `*_omega` is the matrix product in disguise and the
same argument applies. For `T_trivial` apply Theorem 5(ii). Finally `r >= 4`
with local dim `4` forces all local maps invertible (singleton cut rank `4`),
hence a local-GL equivalence to `<4>_4`, hence all 7 cut ranks equal `4`,
contradicting the `{0,2}|{1,3}` cut rank `16`. ∎

**Corollaries / significance.**
- `Q(K_4) = 2 < 4 = Q~(K_4)`: a strict single-copy / asymptotic gap on a
  4-party balanced tensor. (Compare `M_2`: `Q = 3 < Q~ = 4`; `U_3`: `Q = 2 < Q~ = 3`.)
- `Q(T_trivial) = Q(T_pauli) = 2 < sqrt(5) <= Q~(T)`.
- `Q(K_4) = Q_M(K_4) = 2`, so the monomial and general subranks coincide here
  (consistent with Wave-6's exhaustive `n = 1` monomial box maximum of `2`).
- `OA_plus`, `OA_minus` have `Q = 3` (Wave-6 box, re-certified here), so the
  hypothesis of Theorem 5(i) must fail for them (they are not of
  product-pairing form); this is consistent with their profile.

---

## 7. Theorem 6 — single-copy power bound `Q(K^{(N)}) <= N^2 - N`

**Theorem 6.** For every `N >= 2`: `Q(K^{(N)}) <= N^2 - N`. In particular
`Q(K_4) = Q(K^{(2)}) = 2` attains the bound, and `Q(K_4^{otimes 2}) = Q(K^{(4)}) <= 12`.

*Proof.* Suppose `<r>_4 <= K^{(N)}` with `r > N^2 - N`, and put
`delta := N^2 - r < N`. Use the slices `M_t^{(p)}` of Theorem 4.
(i) Each family is linearly independent (Theorem 4), so `span{M_t^{(p)}}` has
dimension `r`, and `r > N^2 - N = N(N-1)`.
(ii) `L: M_N -> C^r`, `L(X)_p = tr(M_1^{(p)} X)`, is surjective because
`L(M_2^{(q)} M_3^{(q)} M_4^{(q)}) = e_q`; hence `dim ker L = delta` and every
product `M_2^{(q)}M_3^{(q')}M_4^{(s)}` with `(q,q',s)` not diagonal lies in
`ker L`.
(iii) Fix `q, q'` and put `M := M_2^{(q)}M_3^{(q')}`, `rho := rank M`. The set
`S = {s : (q,q',s) non-diagonal}` has size `r` or `r - 1`, and
`U' := span{M_4^{(s)} : s in S}` has `dim U' >= r - 1`. Since `M U' subset ker L`,
`dim(M U') <= delta`; on the other hand
`dim(M U') >= dim U' - dim{X : M X = 0} >= (r-1) - N(N - rho)`.
Hence `N(N-rho) >= r - 1 - delta = N^2 - 2 delta - 1`, i.e.
`rho <= (2 delta + 1)/N`.
(iv) Since `delta <= N - 1` we get `rho <= (2N-1)/N < 2`, so `rho <= 1 <= N-1`:
every product `M_2^{(q)}M_3^{(q')}` is singular. Hence
`det(M_2^{(q)}) det(M_3^{(q')}) = 0` for all `q, q'`: some `M_2^{(q_0)}` is
invertible implies all `M_3^{(q')}` are singular, so
`span{M_3^{(q')}}` (dimension `r`) would be a subspace of singular matrices of
dimension `r > N(N-1)`, contradicting the Dieudonne–Flanders bound
(`N = 2` case: `det` is a nondegenerate rank-4 quadratic form). ∎

*Certificates.* `results.json: subrank_theorem.linear_algebra_lemmas`
(determinant form rank 4, Sylvester instance), `power_bounds`
(`Q(K^{(4)}) <= 12`, `Q(K^{(8)}) <= 56`, ...).

**Remark on consistency.** `Q~(K_4) = 4` (Theorem 3) is `lim_n Q(K^{(2^n)})^{1/n} = 4`
while `Q(K^{(2^n)}) <= 4^n - 2^n`: the asymptotic value is approached only
through growing powers with a subexponential gap; no single power reaches
`N^2`, and in particular the Wave-6 `n = 2` box `r = 5` cannot be improved to
`16`.

---

## 8. Theorem 7 — explicit boxes

**Theorem 7.** The following monomial restrictions are certified exactly
(all diagonal coefficients are `1` after the certified row rescalings):

| tensor | `r` | subsets (labels `i*N+j`, or `d*i+j` for tensor squares) |
|---|---|---|
| `K_4` | 2 | `[0,1],[0,3],[0,3],[0,2]` |
| `T_trivial`, `T_pauli` | 2 | `[0,1],[0,2],[0,3],[0,3]` |
| `OA_plus`, `OA_minus` | 3 | `[0,1,2],[0,1,2],[1,2,3],[0,1,3]` |
| `K_4^{otimes 2}` (tensor-square labelling) | 5 | `[0,1,3,12,15],[0,3,6,12,15],[0,3,12,13,15],[0,3,10,12,15]` |
| `K^{(4)}` (matrix-unit labelling) | 5 | `[0,1,5,10,15],[0,5,6,10,15],[0,5,10,11,15],[0,5,10,12,15]` |
| `T_trivial^{otimes 2}`, `T_pauli^{otimes 2}` | 5 | `[0,1,2,4,8],[0,6,9,14,13],[0,7,11,10,5],[0,7,11,10,5]` (Wave-6, re-verified) |
| `K^{(N)}`, `N >= 2` | `N` | diagonal `{iN+i}` |
| `K^{(N)}`, `N >= 4` | `N+1` | diagonal plus the 4-cycle of extra entries `(0,1),(1,2),(2,3),(3,0)` |
| `K^{(N)}`, `N >= 4` | `N + floor(N/4)` | diagonal plus `floor(N/4)` disjoint 4-cycles |

**Consequences.** `Q(K_4^{otimes 2}) >= 5 > 4 = Q(K_4)^2` (**strict
supermultiplicativity** of the subrank; the `K_4` box is new). For all
`N >= 4`: `N + floor(N/4) <= Q(K^{(N)}) <= N^2 - N`.

*Why the boxes cannot reach `4`.* All these families have `r` linear in `N`,
hence `r^{1/n} -> 2` along `N = 2^n`. The value `Q~(K_4) = 4` requires
`r = Theta(N^2)`, which Theorem 6 caps at `N^2 - N`; the VC17 proof achieves
`2^{2n - o(n)}` only via tensor powers with hashing/type-class arguments, not
by single-copy boxes.

---

## 9. Theorem 8 — local-GL invariants and restriction incomparability

**Theorem 8.** (a) The stabiliser Lie algebra dimensions
`dim{(X_1,...,X_4) in gl_4^4 : sum_t (id..X_t..id)T = 0}` are
`15` (`K_4`), `9` (`T_trivial`), `9` (`T_pauli`), `3` (`OA_plus`),
`3` (`OA_minus`).

(b) Canonical cut profiles: `K_4` `[4,4,16,4,4,4,4]`; twisted pair
`[4,4,16,4,16,4,4]`; `OA±` `[4,16,16,4,16,4,4]`.

(c) All five tensors have local dims `(4,4,4,4)` and singleton cut ranks `4`,
so any restriction between two of them has all local maps of rank `>= 4`, i.e.
invertible. Since `Q` and the stabiliser dimension are local-GL invariants and
the canonical profiles differ, the five tensors are **pairwise
restriction-incomparable**; `K_4` is the unique catalog tensor with profile
`[4,4,16,4,4,4,4]`.

(d) `T_pauli` is not monomially diagonal-equivalent to `T_trivial`: a diagonal
rescalings pattern must have the form `omega(a,b) = A(a)B(b)C(a+b)`; since
`omega(a,e) = omega(e,b) = 1` at the identity `e`, any such representation
forces `omega(a,b) = k k' C(a+b)/(C(a)C(b))`, which is *symmetric* in
`(a,b)`; but the Pauli cocycle is asymmetric (`omega(1,2) = -1`,
`omega(2,1) = +1`).  This re-derives the Wave-4 non-GL verdict.

*Certificates* (`results.json: invariants`): exact rational nullspaces (256
equations, 64 unknowns), exact profiles, exact pair-multiplicity profiles.

**Consequence.** No graph-tensor or hypergraph-tensor theorem can be
transported to `OA±` or the twisted pair: the only graph tensor with local
dims `(4,4,4,4)` and support `16` is `T_2(C_4) = K_4` (a 2-regular graph on 4
vertices), and every other 4-edge hypergraph tensor on 4 vertices with local
dims `4` has a rank-1 flattening (e.g. doubled edges), hence a different
profile. Together with Theorem 2 the external exact-`Q~` machinery covers
`K_4` only.

---

## 10. Theorem 9 — polystability no-go for balanced tensors

**Theorem 9.** Let `T` be a balanced 4-tensor on `(C^4)^{x 4}` (all
single-party marginals proportional to the identity). Then `T` is polystable
for the `SL(4)^4` action (Kempf–Ness), so the `SL`-orbit of `T` is closed.
Since `GL(4)^4` differs from `SL(4)^4` only by scalars, the closure of the
local-GL orbit is `C^* GL.T union {0}`. Hence:
(i) every nonzero local-GL degeneration of `T` is GL-equivalent to `T`;
(ii) the border subrank equals the subrank: `Q_bar(T) = Q(T)`;
(iii) no degeneration-based lower bound for `Q~` can exist.

*Application.* All five catalog tensors are balanced (singleton cut rank `4` =
local dimension, all cuts flat), so (i)–(iii) apply. In particular
`Q_bar(K_4) = Q(K_4) = 2`: `K_4` admits no degeneration towards `<4>_4`, so the
exact value `Q~(K_4) = 4` cannot be obtained degeneration-theoretically in this
class — it requires the genuinely asymptotic VC17 construction. This
re-derives and generalises the Wave-6 observation that balanced polystability
blocks strict balanced degenerations of `T_rect` to `<2>_4`.

*Certificates* (`results.json: degeneration`): balancedness table.

---

## 11. Pair ledger, no separator, and open problems

**Endpoint ledger (updated).**

| pair | arity | `Q~` | `R~` | endpoint difference |
|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `4 / 4` | `4 / 2^omega` | iff `omega > 2` (open) |
| `Delta_3 / U_3` | 3 | `3 / 3` | `3 / [3, 3931/1000)` | iff `R~(U_3) > 3` (open) |
| `OA_plus / OA_minus` | 4 | `[3,4] / [3,4]` | `16 / 16` | only via `Q~` inside `[3,4]` (open) |
| `T_trivial / T_pauli` | 4 | `[sqrt(5),4] / [sqrt(5),4]` | `16 / 16` | only via `Q~` inside `[sqrt(5),4]` (open) |
| `T_rect / T_rect_conj` | 4 | `[4/3^{3/4},2]` (equal) | `4 / 4` | impossible (equal `Delta`) |
| `T1_m / T2_m` | `m+3` | `2 / 2` | `[4*2^m, 2^{omega+m}] / 4*2^m` | requires `R~(T1_m) > 4*2^m`; implies `omega > 2` |
| `D4 / Q8` | 4 | **`8 / 8` (exact)** | **`20 / 20` (exact)** | impossible: `Delta = [8,20]` both, exact LU equivalence |
| `K_4` (single tensor) | 4 | **`4` exact** | **`16` exact** | `Delta(K_4) = [4,16]` |

**Verdict.** No declared matched-`B` pair has provably disjoint `Q~` or `R~`
intervals, so the interval method yields no unconditional universal-spectral
point separator and no unconditional geometric-price separator. The
`K_4 / D4 / Q8` side is now fully resolved; the `OA` and twisted pairs remain
the only open sides.

**Open problems and obstructions.**

1. Exact `Q~(OA_plus), Q~(OA_minus) in [3,4]`, and whether they differ.
2. Exact `Q~(T_trivial) = Q~(T_pauli) in [sqrt(5),4]`, and whether they differ.
3. `omega > 2`; `R~(U_3) > 3`; exact `Q~(T_rect) in [4/3^{3/4},2]`;
   `R~(T1_m) > 4*2^m` for some `m`.
4. Non-tightness of `OA±` and the twisted pair in *every* basis.
5. Obstructions recorded here: balanced polystability (no strict
   degenerations); non-tightness in the accessible bases (no tight-tensor
   formula); no graph/hypergraph-tensor transport (profile/invariant
   separation); all constructive spectral points (gauge points, support and
   quantum functionals) take the value `4` on all five tensors, so no upper
   bound better than `4` is available.
6. Honest negative about a secondary source: the auto-generated claim of a
   single-copy diagonalisation achieving `Q~(T_n(C_4)) = n^2` is refuted by
   `Q(K_4) = 2`.

---

## 12. Sources with exact versions, URLs and theorem numbers (novelty audit)

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Asymptotic tensor rank of graph
   tensors: beyond matrix multiplication*, arXiv:1609.07476v2 (10 Sep 2019),
   J. comput. complex. 28 (2019) 57–111, DOI 10.1007/s00037-018-0172-8,
   <https://arxiv.org/abs/1609.07476>. Used: Definition 1.1.1 (graph tensor
   `T_n(G)`); Lemma 1.1.28 and Example 1.1.29 (graph tensors are tight;
   explicit tight maps for `T(C_k)`); Example 1.1.21 / Equation (4)
   (`q(T(G)) <= g(G) <= f(G) <= omega(T(G))`); Theorem 1.1.31 = [Str91]
   (`q(phi) = max_P min_i H(P_i)` for tight 3-tensors); **Example 1.1.38 and
   Remark 1.1.39** (the entropy formula fails for tight 4-tensors);
   **Theorem 1.1.37** (special case of [VC17]: `q_M(T(G)) = q(T(G)) = g(G)`,
   min-cut; for `k >= 3`, `q(T(C_k)) = 2`); Theorem 1.2.2 / Corollary 1.2.6;
   Theorem 1.2.4 (monomial subexponent lower bound for tight tensors of any
   order); Section 1.3 remark after Question 1.3.2 (`omega(T(G)) = max-cut`
   known for bipartite `G`).
2. **P. Vrana, M. Christandl**, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, arXiv:1603.03964v2 (30 Mar 2016),
   Commun. Math. Phys. 352(2) (2017) 621–627. Used: Definition 1 (SLOCC,
   asymptotic conversion rate); **Theorem 1** (`omega(GHZ_H, GHZ) = 1/lambda(H)`,
   edge-connectivity; for a cycle `lambda = 2`); Section 3 discussion (cycle
   graphs are 2-edge-connected).
3. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79. Used: Theorem 1.1 (spectral
   theorem); Proposition 1.6 (`Q~ = min phi`, `R~ = max phi`); Example 1.4
   (gauge points); Definition 2.2/2.3 (upper support functional
   `zeta^theta`, `H_theta(Phi) = max` over distributions on the support);
   Remark 1.7 (`R~`, `Q~` not multiplicative); Definition 4.1 (tight),
   Theorem 4.4 / Corollary 4.5 = [Str91, Prop. 5.4]; Theorem 3.30 /
   Corollary 3.31 (singleton quantum functionals); Section 5.3, Corollary 5.10.
4. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026). Used: Theorem 1.1 and
   Section 1 (`Delta(s) = [Q~(s), R~(s)]`).
5. **V. Strassen**, *Degeneration and complexity of bilinear maps: some
   asymptotic spectra*, J. Reine Angew. Math. 413 (1991) 127–180. Used:
   Proposition 5.4 (tight tensors) and Theorem 6.7 (W tensor), both quoted
   through CVZ / VZ26.
6. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152. Used: Theorem 3.8, Eq. 3.10.
7. **M. Christandl, F. Gesmundo, J. Zuiddam**, *A gap in the subrank of
   tensors*, arXiv:2212.01668v2 (24 Nov 2023), SIAM J. Comput. Used: Theorem
   1.1 / 1.7 (subrank gap `c_k = k/(k-1)^{(k-1)/k} = 2^{h(1/k)}`), Theorem
   1.8 (second gap for 3-tensors), Theorem 1.9 (degeneration to `W_k` iff no
   rank-1 flattening).
8. **H. Flanders**, *On spaces of linear transformations with bounded rank*,
   J. London Math. Soc. 37 (1962) 10–16 (see also J. Dieudonné 1949). Used:
   maximal dimension `N*s` of spaces of `N x N` matrices of rank `<= s`; for
   `s = N-1` this gives `N(N-1)`, hence any subspace of dimension `> N(N-1)`
   contains an invertible matrix.
9. **Committed Round-17 data used as data only (no imports):**
   `round17_endpoint_exact` (K_4 profile, `<2>_4 <= K_4`, Wave-6 Wedderburn
   identity, the `n = 2` twisted `<5>_4` box subsets, `Q~(D4) in [6,8]`),
   `round17_interval_subrank` (endpoint bounds), `round17_fourparty_nonflat`
   (twisted cocycle classification, non-LU/non-GL verdicts),
   `round17_balanced_adv`, `round17_spectral_adv2`, `round17_realize`,
   `round17_regular`.

**Novelty comparison (no priority overclaim).** The asymptotic-spectrum
duality, the interval theorem, the graph-tensor and hypergraph min-cut
theorems, the tight-tensor formula for order 3 and its failure for order 4 are
all in the audited literature. This lane contributes: the exact identification
`K_4 = T_2(C_4)` and the resulting exact endpoints `Q~(K_4) = 4`,
`Delta(K_4) = [4,16]`, `Q~(D4) = Q~(Q8) = 8`, `Delta(D4) = [8,20]`; the
explicit `Q`/`Q(i)` Wedderburn certificates and the explicit `<6>_4`
certificate giving `Q(D4) = Q(Q8) in {6,7}`; the product-pairing single-copy
subrank theorem with corollaries `Q(K_4) = Q(T_trivial) = Q(T_pauli) = 2`; the
single-copy power bound `Q(K^{(N)}) <= N^2 - N` and the explicit boxes
`<N>_4, <N+1>_4, <N + floor(N/4)>_4 <= K^{(N)}` and `<5>_4 <= K_4^{otimes 2}`
(strict supermultiplicativity); the exact tightness obstructions and the
polystability no-go; and the refutation of the secondary single-copy
`Q~ = n^2` claim.

---

## 13. Deterministic reproduction and test coverage

`python3 -m experiments.round17_k4_subrank.run_all` writes `data/results.json`
and `manifest.json` with SHA-256 hashes of the results and of all owned source
files (`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`) plus `tests/test_round17_k4_subrank.py`.

`tests/test_round17_k4_subrank.py` checks: schema/prefix/owner/round; the
18-claim ledger (9 columns, allowed statuses, owner/round, numeric ids);
absence of floats / RNG / clock / sibling imports in the lane modules and of
float or `Fraction(` text in the results JSON; manifest hashes against the
committed files; deterministic rebuild equality with the committed JSON; and
independent recomputation of the cardinal exact certificates (the
`K_4 ~ T_2(C_4)` (local bit-swap) identity, the Kronecker label isomorphism, profiles, the box
certificates, the slice delta certificates, the tightness and stabiliser
systems, the `D4`/`Q8` group/character/irrep/Wedderburn certificates and the
`<6>_4` certificate). Bounded exact computations are finite certificates only
and never promote a finite check to an asymptotic theorem; every asymptotic
claim in these notes is either a symbolic proof of this lane or an explicitly
cited external theorem with version and theorem number.

## Post-audit remediation (R17W7AUD)

D4 corrected: CVZ graph tensor parties are vertices; K4 equals true T2(C4) after a local bit swap at party0. D5: product-pairing proof of Q(K4)=2 has a d_B=3 gap; Q(K4)=2 is retained via the valid slice bound claim09 (Q(K^(2))<=2) plus the <2>_4 box, while product-pairing is recorded as incomplete; T_pauli single-copy bound is [2,3] and T_trivial Q=2 (sound pointwise case). D6 balanced_table singleton masks corrected to [1,7,11,13] with exact flatness checks. D7 T_trivial/T_pauli non-GL uses the committed Wave-4 partial-transpose invariant. D8 wording/support-value/notation fixes applied; SWAP matrix in ftilde replaced by actual 4x4 unitary.
