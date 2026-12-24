# Round-18 lane `round18_spectral_frontier` — universal spectral points beyond class K: exact obstruction package and frontier map

Owner: `round18-frontier` · prefix `R18SPF-` · round 18 · base commit `2bbe63a` ·
directory `experiments/round18_spectral_frontier/` ·
runner `python3 -m experiments.round18_spectral_frontier.run_all` ·
tests `python3 -m pytest -q tests/test_round18_spectral_frontier.py`.

This lane owns only `experiments/round18_spectral_frontier/**` and
`tests/test_round18_spectral_frontier.py`.  Committed sibling lanes and root
documents are read at most as hashed text/JSON/TSV for provenance; they are
never imported, executed or edited.  All lane arithmetic is exact (`int`,
`fractions.Fraction`, integer Bareiss rank, exact integer power certificates,
certified integer root brackets); there are **no floats, RNG, clocks,
third-party libraries or sibling imports** in any owned module.  Bounded
exact searches carry declared caps and certify finite facts only.

**Startup primary-literature verification.**  `web_search` and
`fetch_content` were executed before any lane file was written.  Search
response ids: `my0sjsv4lu4csv`, `my0sjo52vvzgjj`, `my0sl540mp72n5`,
`my0slg133ptvah`, `my0spuwq72ydo7`.  Fetch response ids: `my0sjvg47hy4a1`,
`my0skcl1s5iteu`, `my0skkmbw2f3fa`, `my0sknl5hq0gjn`, `my0sl85da0sdgl`.
Exact URLs, versions, DOIs, verified theorem labels and quote SHA-256 are in
`data/results.json.primary_sources` and in `sections.PRIMARY_SOURCES`.

---

## 0. Short verdict

The lane attacks the campaign target "construct or obstruct genuinely new
universal spectral points/monotones **beyond class K** (cut/gauge/singleton
quantum/support/groupings/laminar), and clarify `Q~` (non-multiplicative)
versus spectral-point questions" with exact finite certificates on
`T_trivial`, `T_pauli`, `K_4`, `OA_plus`, `OA_minus`, `M_2`, `Delta_4`
(plus declared companions `W_3`, `U_3`, unit tensors).

**No new universal spectral point is constructed and no declared matched-B
pair is separated by a spectral point.**  What the lane proves exactly is a
sharp obstruction package plus a complete frontier map:

1. **Declared class K and exact blindness (FR-01, C02–C03).**  Class K is
   fixed as cut/gauge ranks `R_b`, singleton quantum functionals
   (`= R_b`), support/slice-rank type functionals, groupings and laminar
   quantum functionals.  On every all-cuts-flat tensor the identity filter
   maximises every marginal entropy, so all of class K collapses to the rank
   vector: exact class-K value vectors are **identical** on
   `T_trivial/T_pauli`, `OA_plus/OA_minus` and `M_2/Delta_4`.
2. **Spectral-pinning lemma (NG-01, C04).**  If `Q~(T) = R~(T) = c`, every
   universal spectral point satisfies `phi(T) = c`.  Exact own pinning
   certificates: `<r>_3` at `r`, `Delta_4 = <4>_3` at 4, all 2-tensors at
   rank, and sums/products of units (`<2>_3 (+) <3>_3 = <5>_3`,
   `<2>_3 (x) <3>_3 = <6>_3`).  New spectral information can live only in
   the open interval `(Q~(T), R~(T))`.
3. **Moment/rank-product optionality is killed by additivity (NG-02, C05).**
   `M^theta(T) = prod_b R_b(T)^{theta_b}` is normalised, monotone and
   *exactly multiplicative* (verified on four exact Kronecker products), and
   additive **iff** `theta` is a point mass on one bipartition (a class-K
   gauge point).  For every mixed support it is strictly superadditive
   (Hölder equality case), certified with **48 exact strict-superadditivity
   instances covering all 21 `k = 4` cut pairs and all 3 `k = 3` cut pairs**
   (both weight splits `alpha = 1/2, 1/3`, each pair with a declared witness
   tensor whose rank ratios are non-proportional to `<2>_k`); decisive example
   `M^{1/2 delta_3 + 1/2 delta_5}(<2>_4 (+) T_trivial) = sqrt(108) > 10`.
4. **`Q~` and `R~` are not spectral points (NG-03, C06).**  Fully exact
   in-lane certificate: `M_2 = <2,1,1> (x) <1,2,1> (x) <1,1,2>` verified
   entrywise, the three factors have a 1-dimensional leg so `Q~ = 1`,
   `R~ = 2` exactly (own cut-rank bounds), `Q(M_2) >= 2` by an explicit
   coordinate-selection restriction to `<2>_3`, and an explicit
   seven-term rank-one decomposition verifies `R(M_2) <= 7`.  Hence
   `Q~(M_2) >= 2 > 1` and `R~(M_2) <= 7 < 8`.  "Constructing `Q~`" and
   "constructing a spectral point" are therefore genuinely different tasks.
5. **Noncommutative slice algebra, commutator span and 111-algebra are
   refuted as spectral points (NG-04/NG-05, C07–C08).**  Exact values
   (slice-space, commutator-span, slice-algebra) `Delta_4 (4,0,4)`,
   `M_2 (4,3,4)`, `<2>_3 (2,0,2)`, `W_3 (2,1,4)`, `U_3 (3,3,9)`; the
   invertible filter `I (x) [[1,1],[1,2]] (x) I` moves `<2>_3` to
   `(comm, alg) = (1, 4)`, so neither is GL-invariant or monotone.  The
   111-algebra dimensions `Delta_4 = 4`, `M_2 = 1`, `U_3 = 1`, `<2>_3 = 2`,
   `W_3 = 2` verify Landsberg Theorem 7.4 exactly on all five and separate
   `M_2` from `Delta_4`; but `<2>_3 <= M_2` with `2 > 1` refutes
   monotonicity.  Both invariants **do separate `M_2` from `Delta_4`** —
   the pair whose spectral separation is equivalent to `omega > 2` — while
   being neither monotones nor spectral points.
6. **Invariant-theory no-go at `k = 3`, dims 2 and complete frontier
   (NG-06, C09).**  Exact `Det(GHZ_3) = 1`, `Det(W_3) = 0`, `Det(D_2) = 2`
   and exact verification of the GL law
   `Det((A x B x C)T) = (det A det B det C)^2 Det(T)`; `rank(W_3) = 3`
   exactly; since the `SL_2^3` invariant ring is generated by `Det`
   (Bremner–Hu), no polynomial invariant beyond `Det` adds spectral data on
   `2 x 2 x 2`.  With the cited orbit classification the complete frontier
   is `0 -> 0`, product `-> 1`, biseparable `-> [1,2]`, W `-> [3*2^{-2/3}, 2]`,
   GHZ `->` pinned `2`, with the classical `D_2` vs `W_3` separation
   certified exactly by `8 > 27/4`.
7. **Orbit-closure and Fekete regularisation add nothing (NG-07/NG-08, C10).**
   Every nonzero concise tensor degenerates to rank one along a diagonal
   filter (exactly verified for `T_trivial`), so orbit infima of
   commutator/slice/support data are trivial; Fekete regularisation is the
   identity on all declared candidates (`max-flattening`, `min-flattening`,
   support size, `M^theta`) because ranks and supports are exactly
   multiplicative.  Exact axiom counterexamples: support size fails
   monotonicity (`8 > 2`), `max-flattening` fails multiplicativity
   (`6 != 9`), `min-flattening` fails multiplicativity (`6 != 4`).
8. **Flat-evaluation entropy witness (FR-04, C11).**  Filtering `T_trivial`
   by `diag(1,1,2,1)` on party 1 gives the exact marginal spectrum
   `(4/7,1/7,1/7,1/7)`, strictly lower entropy than `I_4/4`, certified by
   `7^7 = 823543 < 4194304 = 2^22` and an exact entropy power certificate at
   `D = 28`.
9. **Interval separation criterion (FR-02, C12).**  By the interval theorem
   (VZ26) the values of all spectral points at `T` fill exactly
   `[Q~(T), R~(T)]`.  Hence `Delta_4` (pinned at 4) and `M_2`
   (`[4, 2^omega]`) are separable by a spectral point **iff `omega > 2`**;
   the pairs with coinciding nondegenerate intervals (`T_trivial/T_pauli`,
   `OA_plus/OA_minus`) are **open**; `K_4` vs `Delta_4` is separated already
   by class K.

---

## 1. Definitions, fields, hypotheses, caps

- A `k`-tensor is an element of `V_1 (x) ... (x) V_k`.  All catalogue
  tensors have integer amplitudes and are stored exactly over `Q`
  (`fractions.Fraction`); functional statements are over `C`.
- Restriction `S <= T` iff `S = (A_1 (x) ... (x) A_k) T`.  Direct sum `(+)`
  places summands in orthogonal blocks; Kronecker product `(x)` groups the
  `i`-th legs.  Unit tensor `<r>_k = sum_{j=1}^r e_j^{(x) k}`.
- **Universal spectral point** `phi` (CVZ arXiv:1709.07851v3 Section 1.1):
  (S1) `phi(<r>_k) = r`; (S2) `S <= T => phi(S) <= phi(T)`;
  (S3) `phi(S (x) T) = phi(S) phi(T)`; (S4) `phi(S (+) T) = phi(S) + phi(T)`.
  Immediate consequences used throughout: spectral points are GL-invariant
  and homogeneous of degree 0 (`phi(lambda T) = phi(T)` for `lambda != 0`),
  since invertible local maps give restrictions in both directions.
- **Canonical masks**: `k = 3 -> [1,3,5]`, `k = 4 -> [1,3,5,7,9,11,13]`;
  bit `i` of `m` is party `i`.  For `k = 3` the profile order is
  `(R_{party0}, R_{party2}, R_{party1})` because mask 3 is `{0,1}|{2}`.
- `R_b(T)` = flattening rank; `rho_b(T) = Tr_{b^c}|T><T|/<T,T>`.
  **Flat** cut: every nonzero eigenvalue of `rho_b` equals `1/R_b` (exact
  integer criterion `r G^2 = tr(G) G` with `G = M M^T`); **balanced**:
  `rho_i = I/d_i` for all `i`.
- **Class K** is declared in `sections.CLASS_K_DEFINITION` and implemented
  via the exact evaluable data: gauge vector `(R_b)`, minimum cut rank
  (= asymptotic slice rank: `E^theta` is convex in `theta`, so the minimum in
  CVZ Corollary 5.7 is attained at a singleton bipartition, and
  `rank rho_A >= rank rho_i` for `i in A` forces `min_b R_b = min_i R_i`),
  and the rank
  product `M^theta = prod_b R_b^{theta_b}` which equals every lower/upper
  laminar quantum functional exactly on all-cuts-flat tensors (Section 3).
- **Catalogue** (13 tensors), re-implemented from committed notation:
  `Delta_4 = <4>_3`; `M_2 = <2,2,2>` (dims 4,4,4);
  `T_trivial/T_pauli = sum_{a,b in F_2^2} (+1 / (-1)^{a_1 b_2}) |a,b,a+b,a+b>`
  (dims 4,4,4,4); `K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)>`;
  `OA_plus/OA_minus = sum |i,j,i+j,i+omega j>` over `GF(4)` (minus = `-1` at
  `(0,0,0,0)`); `W_3 = |011>+|101>+|110>`; `U_3 = cw_2`; unit tensors
  `<2>_3`, `<2>_4`, `<3>_4`, `<4>_4`.
- **Declared Hölder witness tensors** (not part of the 13-tensor catalogue):
  the four odd-leg 3-term tensors `S_0..S_3` (dims `(3,2,2,2)` permuted, party
  ranks `(3,2,2,2)` permuted) for `k = 4`, and the profile tensors `(2,2,3)`,
  `(3,2,2)`, `(2,3,3)` for `k = 3`.
- Caps: 13 catalogue tensors; coordinate-selection unit-restriction search
  exhaustive over equal-size selections per tensor (largest case 1296
  selections at `r = 2`); 21 cut pairs x 2 weight splits for the Hölder
  defect scan; integer root brackets up to 14 decimal digits; 4 filter
  witnesses.  Bounded scans certify finite facts only.

---

## 2. Spectral-pinning lemma and pinned catalogue

**Lemma (pinning).**  Let `phi` be a universal spectral point and
`T` a `k`-tensor with `Q~(T) = R~(T) = c`.  Then `phi(T) = c`.

*Proof.*  `Q~(T) <= phi(T) <= R~(T)` by CVZ Proposition 1.6 (asymptotic
subrank is the minimum and asymptotic rank the maximum of the spectral
points at `T`).  ∎

Consequences (exact, certified in `core.pinning_report`, check **C04**):

- **Unit tensors.**  For `<r>_3` the cut profile is `(r,r,r)`; tensor rank
  satisfies `R >= max_b R_b = r` (flattening-rank bound) and `R <= r` (the
  explicit `r`-term decomposition `sum_j e_j^{(x)3}`), hence `R = r`; and
  `Q = r` since `<r>_3 <= <r>_3` and `Q <= min_b R_b` (as `<s>_3 <= T` forces
  `s = R_b(<s>_3) <= R_b(T)` on every cut `b`; note the tensor-rank upper
  bound is `R <= supp(T)`, *not* `min_b R_b`).  So `phi(<r>_3) = r` for
  `r = 1,2,3,4`.
- **`Delta_4 = <4>_3` is pinned at 4.**  Own bounds: `R >= max_b R_b = 4`
  (flattening-rank lower bound) and `R <= 4` (explicit four-term
  decomposition of `<4>_3`), so `R = Q = 4`; the coordinate-selection search
  returns `r = 4` with explicit certificate `keep = [[0,1,2,3]]^3`,
  leg-independence ranks `[4,4,4]`.
- **All 2-tensors (`k = 2`) are pinned at their rank**: rank is additive and
  multiplicative on matrices, so `Q = R = rank` and every spectral point
  equals `rank`.  Verified on `[[1,0],[0,1]]`, `[[1,1],[0,1]]` and the
  `2 x 3` matrix `[[1,2,0],[0,1,3]]` (rank 2).
- **Closure under `(+)` and `(x)`.**  `<2>_3 (+) <3>_3 = <5>_3` (exact
  tensor identity verified) and `<2>_3 (x) <3>_3 = <6>_3`, so the
  unit-generated semiring is pinned: `phi` is forced to be the exact value
  `r` on all of it.
- **Unpinned catalogue.**  Own *endpoint brackets* and the committed exact
  intervals: `W_3` (own `Q~ >= 3*2^{-2/3}` cited, `R~ <= R(W_3) = 3`;
  committed `[3*2^{-2/3}, 2]`), `M_2` (own `2 <= Q~ <= 4`,
  `4 <= R~ <= 7`; committed `[4, 2^omega]`), `T_trivial/T_pauli`
  (`2 <= Q~ <= 4`, `4 <= R~ <= 16`; committed `[(729/16)^{1/3}, 16]`),
  `K_4` (`2 <= Q~ <= 4`, `4 <= R~ <= 16`; committed `[4,16]`), `OA_pm`
  (`3 <= Q~ <= 4`, `4 <= R~ <= 16`; committed `[3,16]`), `U_3`
  (`2 <= Q~ <= 3`, `3 <= R~ <= 6`; committed `[3, 3931/1000)`).

So the only region where genuinely new spectral information can exist is the
open interval `(Q~(T), R~(T))`; that is exactly where all the declared
matched pairs live.

---

## 3. Class K on the declared catalogue: exact values and blindness

**Flat evaluation (elementary, exact; FR-04, check C11).**  If `T` is
all-cuts-flat, then `rho_b(T) = I_{R_b}/R_b` on its support, which maximises
`H` over all density matrices of rank `<= R_b` (since `H(rho) <= log rank`
with equality iff flat, and flattening ranks cannot increase under local
maps).  Hence every lower quantum functional satisfies
`E_theta(T) = sum_b theta_b log_2 R_b`, i.e. `F_theta(T) = M^theta(T)`
exactly, and for laminar `theta` the same holds for `F^theta` (BCFLN /
VZ26 Theorem 6.8 sandwich on flat tensors).

Exact entropy witness: filtering `T_trivial` by `diag(1,1,2,1)` on party 1
yields the exact diagonal spectrum `(4/7,1/7,1/7,1/7)` (off-diagonals exactly
zero) with strictly smaller entropy, certified by
`7^7 = 823543 < 4194304 = 2^22` and by the exact power certificate at
`D = 28`.

Exact class-K values (check **C03**, `core.class_k_report`):

| tensor | dims | supp | canonical profile | min cut rank | uniform-theta rank product |
|---|---|---|---|---|---|
| `Delta_4` | 4,4,4 | 4 | `[4,4,4]` | 4 | `2^6`, root 3 → 4 |
| `M_2` | 4,4,4 | 8 | `[4,4,4]` | 4 | `2^6`, root 3 → 4 |
| `T_trivial` | 4,4,4,4 | 16 | `[4,4,16,4,16,4,4]` | 4 | `2^18`, root 7 |
| `T_pauli` | 4,4,4,4 | 16 | `[4,4,16,4,16,4,4]` | 4 | `2^18`, root 7 |
| `K_4` | 4,4,4,4 | 16 | `[4,4,16,4,4,4,4]` | 4 | `2^16`, root 7 |
| `OA_plus` | 4,4,4,4 | 16 | `[4,16,16,4,16,4,4]` | 4 | `2^20`, root 7 |
| `OA_minus` | 4,4,4,4 | 16 | `[4,16,16,4,16,4,4]` | 4 | `2^20`, root 7 |
| `W_3` | 2,2,2 | 3 | `[2,2,2]` (not flat) | 2 | `2^3`, root 3 |
| `U_3` | 3,3,3 | 6 | `[3,3,3]` | 3 | `3^3`, root 3 |

Integer power certificates: `2^18 < 2^20` and `2^16 < 2^18`
(`262144 < 1048576`, `65536 < 262144`), and `M^theta(T_trivial) = 2^{18/7}`
strictly exceeds `4 = M^theta(M_2) = M^theta(Delta_4)`
(`2^18 = 262144 > 16384 = 2^14`).  All seven declared targets are balanced,
concise and all-cuts-flat (check **C02**); `W_3` is not flat and not
balanced.

Consequence: class K is **blind on all three declared matched-B pairs**
(`T_trivial/T_pauli`, `OA_plus/OA_minus`, `M_2/Delta_4`) because their whole
class-K value vectors coincide.

---

## 4. Moment/orbit-polytope functionals: additivity rigidity (Hölder)

For `theta in P(B)` define `M^theta(T) = prod_b R_b(T)^{theta_b}`.  This is
the value of every laminar lower quantum functional on all-cuts-flat tensors
and the natural "flat moment-polytope" support functional.

**Proposition (NG-02).**  `M^theta` is (i) normalised:
`M^theta(<r>_k) = r^{sum theta_b} = r`; (ii) restriction-monotone: cut ranks
are monotone; (iii) exactly multiplicative: `M^theta(S (x) T) = M^theta(S)
M^theta(T)` because `R_b(S (x) T) = R_b(S) R_b(T)`; (iv) additive on direct
sums **iff** `theta = delta_b` for a single bipartition `b`, in which case
`M^{delta_b} = R_b` is the class-K gauge point (cut ranks of a block direct
sum add).

*Proof of (iv).*  For two cuts `b1 != b2` with weights `alpha, 1-alpha`,
`alpha in (0,1)`, let `x_i = R_{b_i}(T)`, `y_i = R_{b_i}(S)`.  Then
`M^theta(T (+) S) = prod_i (x_i + y_i)^{theta_i}` and
`M^theta(T) + M^theta(S) = prod_i x_i^{theta_i} + prod_i y_i^{theta_i}`.
Hölder's inequality with conjugate exponents `1/alpha` and `1/(1-alpha)` gives
`M^theta(T (+) S) >= M^theta(T) + M^theta(S)`, with **equality iff the rank
vectors `(x_b)` and `(y_b)` are proportional on `supp(theta)`**.  So for
mixed `theta` additivity fails whenever the summand rank vectors are not
proportional.  ∎

Exact certificates (`core.rank_product_report`, check **C05**):

- multiplicativity verified on the four exact Kronecker products
  `(Delta_4, M_2)`, `(M_2, W_3)`, `(U_3, U_3)`, `<2>_3, M_2` — computed
  profiles equal the products of profiles in every case;
- additivity for a single cut: `<2>_4 (+) <3>_4` has profile `[5^7]`, exactly
  the sum of the profiles `[2^7]`, `[3^7]`;
- the scan over all cut pairs x 2 weight splits (`alpha = 1/2, 1/3`) with
  declared witness tensors (`T_trivial`, `K_4`, `OA_plus`, and the four
  odd-leg 3-term tensors `S_0..S_3` with party ranks `(3,2,2,2)` permuted for
  `k = 4`; the profile tensors `(2,2,3)`, `(3,2,2)`, `(2,3,3)` for `k = 3`)
  gives **48 strict-superadditivity certificates with 0 uncovered cut pairs
  and 0 subadditive or equality cases**; the Hölder equality analysis explains
  exactly when equality occurs (proportional rank vectors), and those cases
  are avoided by the chosen witnesses;
- decisive certified instance (`alpha = 1/2` on masks 3 and 5):
  `M^theta(<2>_4) = 2`, `M^theta(T_trivial) = 8` (`= 4^{1/2} 16^{1/2}`),
  `M^theta(<2>_4 (+) T_trivial) = (6 * 18)^{1/2} = sqrt(108)`,
  and `sqrt(108) > 10 = 2 + 8` because `108 > 100`.

So the moment/rank-product family is exactly one axiom short of being a
spectral point, and the *only* additive members are the class-K gauge
points.  This is consistent with, and an elementary proof of the
multiplicative case of, committed `round17_spectral_exotic` Theorem 2
(rank-only spectral points are gauge points).

---

## 5. Noncommutative slice algebra, commutator span, 111-algebra

All three are classical objects attached to a concise 3-party square tensor
`T in A (x) B (x) C` (Landsberg survey, Rend. Istit. Mat. Univ. Trieste 54
(2022) Art. 11, Section 2.1 Equation (1) — Strassen's commutator equations —
and Definition 7.3 / Theorem 7.4 — the 111-algebra):

- **slice space** `L(T) = T(A^*) in End(C)`, its dimension;
- **commutator span** `dim span{[X,Y] : X,Y in L(T)}`, "a measure of the
  failure of commutivity" (Strassen 1983);
- **slice algebra** `dim <I, L(T)>_algebra`;
- **111-algebra** `A^111_T = {(X,Y,Z) : X o_A T = Y o_B T = Z o_C T}`
  (dimension as a subspace of `End(A) x End(B) x End(C)`).

Exact values (checks **C07**, **C08**):

| tensor | d | slice-space dim | commutator span dim | slice-algebra dim | 111-algebra dim |
|---|---|---|---|---|---|
| `Delta_4` | 4 | 4 | 0 | 4 | 4 |
| `M_2` | 4 | 4 | 3 | 4 | 1 |
| `<2>_3` | 2 | 2 | 0 | 2 | 2 |
| `W_3` | 2 | 2 | 1 | 4 | 2 |
| `U_3` | 3 | 3 | 3 | 9 | 1 |

**Theorem 7.4 verified exactly** on all five: the 111-algebra is
commutative, closed under componentwise products, unital (`(Id,Id,Id)`) and
its projection to `End(A)` is injective.

**Non-monotonicity (NG-04).**  (a) The invertible filter
`I (x) [[1,1],[1,2]] (x) I` (determinants 1) maps `<2>_3` to a tensor with
commutator span 1 (was 0) and slice algebra 4 (was 2); the shear
`[[1,1],[0,1]]` gives `(1, 3)`.  Since spectral points must be constant on
GL orbits, neither invariant is restriction-monotone — both are refuted as
spectral points and as monotones.  (b) `<2>_3 <= M_2` by the exact
coordinate selection `keep = [[0,1],[0,3],[0,1]]` (restricted tensor exactly
`<2>_3`), yet `dim A^111(<2>_3) = 2 > 1 = dim A^111(M_2)`, so the
111-algebra dimension is not monotone either.  The tested invertible filters
leave the 111 dimension unchanged (GL spot checks), consistent with its role
as an orbit-closure quantity.

**Exact separation of `M_2` from `Delta_4` (NG-05).**  Commutator span:
`3` vs `0`.  111-algebra dimension: `1` vs `4` (`dim A^111 >= m` is necessary
for minimal border rank, Landsberg Section 7.4; `Delta_4` has `d = 4` and
attains 4, `M_2` attains 1).  So an explicit algebraic witness separating
exactly the pair whose spectral separation is equivalent to `omega > 2`
exists — but it is **not** a spectral point, so it does not resolve the
spectral question.

---

## 6. Invariant theory at `k = 3`, dims 2; complete frontier

Exact facts (`core.invariant_k3_report`, check **C09**):

- Cayley's degree-4 hyperdeterminant: `Det(GHZ_3) = 1`, `Det(W_3) = 0`,
  `Det(|000> + 2|111>) = 4`, and for
  `D_2 = |000> + sqrt(2)|111>`, `Det(D_2) = 2` (exact: `(1*sqrt2)^2 = 2`).
- The GL transformation law `Det((A x B x C)T) = (det A det B det C)^2 Det(T)`
  is verified exactly on integer invertible filters (for `diag(1,2) x I x I`
  on `GHZ_3`: `1 -> 4 = (2*1*1)^2`; unit-determinant shears leave it fixed;
  `W_3` stays 0), and the exponent 2 is pinned by `diag(1,t)^{x3}`:
  `Det = t^6 = ((det A)^3)^2`.
- `rank(W_3) = 3` exactly: `<= 3` from its three support terms; `= 2` would
  force GL-equivalence to `<2>_3` (a concise rank-2 tensor is a sum of two
  product terms independent in every leg), contradicting
  `Det(W_3) = 0 != 1 = Det(<2>_3)`.
- Invariant ring: `C[(C^2)^{(x)3}]^{SL_2^3} = C[Det]` (Bremner–Hu 2012), so
  every polynomial `SL_2^3`-invariant is `P(Det)`; no polynomial invariant
  beyond `Det` can supply new spectral information on `2 x 2 x 2`.
- `D_2` and `<2>_3` are GL-equivalent over `Q(2^{1/6})` via
  `diag(1, 2^{1/6})^{x3}` (since `(2^{1/6})^3 = sqrt2`), so
  `phi(D_2) = phi(<2>_3) = 2` for **every** spectral point.
- `D_2` vs `W_3`: exact class-K separation
  `F_theta(D_2) = 2 > (27/4)^{1/3} = F_theta(W_3)`, certified by cubes
  `8 > 27/4`.

**Complete `k = 3`, dims-2 frontier** (given the cited DVC/AAJT orbit
classification, Strassen's cited W endpoint and the committed
`R~(W_3) = 2`):

| orbit class | representative | spectral-value interval | pinned? |
|---|---|---|---|
| zero | `0` | `{0}` | yes |
| product | `<1>_3` | `{1}` | yes |
| biseparable (rank 2, one rank-1 leg) | `<2,1,1>` | `[1, 2]` | no (own exact endpoints) |
| W class (Det = 0, rank 3) | `W_3` | `[3*2^{-2/3}, 2]` | no (cited endpoints) |
| GHZ class (Det != 0) | `GHZ_3 = <2>_3` | `{2}` | yes |

---

## 7. `Q~` versus spectral points (exact clarification)

1. **Duality.**  `Q~(T) = min_phi phi(T)`, `R~(T) = max_phi phi(T)` over the
   asymptotic spectrum (CVZ Proposition 1.6).
2. **`Q~` and `R~` are not spectral points for `k >= 3`** (VZ26 Section 1;
   exact own certificate, check **C06**): `M_2 = <2,1,1> (x) <1,2,1> (x)
   <1,1,2>` verified entrywise with dims `(2,1,2)`, `(2,2,1)`, `(1,1,2)`
   grouping to `(4,4,4)`; the factors have 1-dimensional legs so `Q~ = 1`
   and `R~ = 2` exactly; `Q(M_2) >= 2` by the explicit restriction
   `keep = [[0,1],[0,3],[0,1]]` to `<2>_3`; and the explicit seven-term
   rank-one decomposition of `M_2` (Strassen's algorithm, terms listed in
   `results.json`) verifies `R(M_2) <= 7`.  Therefore
   `Q~(M_2) >= 2 > 1 = Q~(<2,1,1>) Q~(<1,2,1>) Q~(<1,1,2>)` and
   `R~(M_2) <= 7 < 8 = product`, i.e. both fail (S3).  Own intervals:
   `Q~(M_2) in [2,4]`, `R~(M_2) in [4,7]`; committed exact
   `Q~(M_2) = 4`, `R~(M_2) = 2^omega`.
3. **Pinning.**  `Q~ = R~` on `T` makes `Q~ = R~ = phi(T)` for all spectral
   points; anywhere else, determining `Q~` does not construct a spectral
   point and constructing a spectral point does not determine `Q~`.
4. **Interval separation criterion (FR-02).**  By VZ26 the set of values
   `{phi(T) : phi spectral}` is exactly `[Q~(T), R~(T)]`.  Hence:
   - `I_T != I_S` as sets (with exact endpoints — own endpoint brackets
     cannot be substituted) ⇒ some spectral point separates `T` and `S`;
   - `I_T = I_S = {c}` ⇒ none does;
   - `I_T = I_S` nondegenerate ⇒ undetermined by intervals alone.
   Applied (check **C12**): `Delta_4` is pinned at 4 and
   `I_{M_2} = [4, 2^omega]`, so `Delta_4` vs `M_2` is separable **iff
   `omega > 2`** (consistent with the committed `omega > 2` reduction from
   `round17_realize`); `T_trivial/T_pauli` and `OA_plus/OA_minus` have equal
   nondegenerate intervals and are class-K blind, so separation is open (a
   sufficient condition is `Q~(T_trivial) != Q~(T_pauli)`); `K_4` vs
   `Delta_4` is separated by the gauge point `R_5 = 16` vs `4`.

---

## 8. Orbital and regularisation candidates (all refuted)

- **Orbit-closure degeneration to rank one (NG-07).**  For any nonzero
  concise `T` and any total order on the support compatible with weights
  `w_i(x_i) >= 0` vanishing only at the leading term, the diagonal filter
  `D_i = diag(eps^{w_i(x)})` gives `eps^{-c} (x_i D_i) T -> c_{a*} (x_i
  e_{a_i^*})`, a rank-one tensor.  Exactly verified for `T_trivial` with
  `w(x) = x` on `F_2^2`: unique leading term `(0,0,0,0)` (weight 0) and the
  other 15 support weights ranging over `2..9` at `eps = 1/2` (exact list in
  `results.json`).  Hence the orbit-closure infimum of
  any invariant minimal at rank one (commutator span, slice algebra, support
  size) is trivial, and orbit maxima diverge.
- **Fekete regularisation is a fixed point.**  Cut ranks and support sizes are
  exactly multiplicative, so
  `sup_n (max_b R_b(T^{x n}))^{1/n} = max_b R_b(T)`,
  `sup_n (min_b R_b(T^{x n}))^{1/n} = min_b R_b(T)`,
  `sup_n supp(T^{x n})^{1/n} = supp(T)`, and `M^theta` is already
  multiplicative.  Regularisation therefore cannot repair an axiom failure in
  any declared candidate.  Rank multiplicativity is verified exactly on four
  3-party products.
- **Exact axiom counterexamples (NG-08).**
  support size: `supp((A x A x A)<2>_3) = 8 > 2 = supp(<2>_3)` for the
  invertible shear `A = [[1,1],[0,1]]` (fails S2);
  max-flattening rank: profiles `(2,2,3) x (3,2,2) -> (6,4,6)`, so
  `max = 6 != 9` (fails S3);
  min-flattening rank: profiles `(2,3,3) x [3,3,2] -> (6,9,6)`, so
  `min = 6 != 4` (fails S3);
  `M^theta`: mixed `theta` (fails S4, Section 4).

---

## 9. Honest negative findings and open ledger

- **No universal spectral point beyond class K is constructed.**  Every
  candidate mechanism named in the charge is either refuted as a spectral
  point (Section 4, 5, 8) or reduces to class K.
- **No declared matched-B pair is separated by a spectral point.**  Class K
  is blind on all three pairs and the intervals coincide; the only exact
  separations exhibited are by non-monotone invariants (commutator span,
  111-algebra dimension) on exactly the pair whose spectral question is
  equivalent to `omega > 2`.
- Open ledger (`sections.OPEN_LEDGER`): existence of exotic spectral points;
  `omega > 2`; `Q~(T_trivial)` vs `Q~(T_pauli)` and the coherent value;
  spectral value at `W_3` and `R~(W_3)`; a non-class-K restriction-monotone
  that is not constant on GL orbits; exotic values at `K_4` inside `[4,16]`.
- Residual risks (`sections.RESIDUAL_RISKS`): VZ26 is an unrefereed 2026
  single-version preprint; Strassen 1988/1991 endpooints are verified only
  through CVZ17/VZ26; DVC00 is verified from abstract metadata only; AAJT00
  is carried from committed provenance; bounded scans certify finite facts
  only; the Hölder additivity rigidity covers the rank-product family only;
  the Fekete fixed-point claim covers the declared candidates only; no
  priority is claimed.

---

## 10. Primary sources (exact versions, URLs, theorems, quote hashes)

| id | source | used statements | status |
|---|---|---|---|
| CVZ17 | Christandl–Vrana–Zuiddam, arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996 | Section 1.1 (a)–(d) spectral points; Example 1.4 gauge points; Proposition 1.6 (`Q~ = min`, `R~ = max`); Theorem 1.1; Theorem 3.24; Theorem 3.30; Corollary 3.31; Corollary 5.7 | fetched_verified |
| VZ26 | Zuiddam, arXiv:2611.34664v1 (25 Nov 2026) | Section 1: `Q~`, `R~` are not in `Delta_F` (not multiplicative), with `<2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2>`; interval theorem `Delta(s) = [Q~(s), R~(s)]`; flattening ranks are spectral points; `[4,2^omega]` at `<2,2,2>` and `3*2^{-2/3}` at `W` via Strassen; abstract/Section 6 non-crossing upper quantum functionals | fetched_verified |
| LANDSBERG22 | Landsberg, Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11, DOI 10.13137/2464-8728/34006 | Section 2.1 Equation (1) Strassen commutator equations; Section 5.3 End-closed condition; Section 6.1 111-equations; Definition 7.3, Theorem 7.4 (111-algebra commutative unital, injective projections), Section 7.4 obstruction | fetched_verified |
| BREMNER12 | Bremner–Hu, arXiv:1106.5068v1, LAA 437(1) (2012) 94–112, DOI 10.1016/j.laa.2012.01.037 | Cayley hyperdeterminant degree 4; Cayley's hyperdeterminant generates all invariants of `2 x 2 x 2` arrays | fetched_verified |
| DVC00 | Dür–Vidal–Cirac, arXiv:quant-ph/0005115v2, PRA 62, 062314 (2000), DOI 10.1103/PhysRevA.62.062314 | invertible local transformations define equivalence classes; two inequivalent genuine three-qubit classes | verified_via_search_metadata |
| AAJT00 | Acín et al., arXiv:quant-ph/0003050v3, PRL 85 (2000) 1560 | five entanglement parameters / three-qubit classification | carried_from_committed_lane_metadata |
| STR88_91 | Strassen, Crelle 384 (1988) 102–152; Crelle 413 (1991) 127–180 | gauge points (Eq. 3.10), duality (Thm 3.8), `[4,2^omega]` (Cor 6.7–6.8), `W` endpoint (Thm 6.7) — all quoted via CVZ17/VZ26 | not_re_fetched |

Quote SHA-256 values are stored in `data/results.json.primary_sources`.
**Novelty verdict:** none of the mechanisms is new; the lane's contribution
is a self-contained exact obstruction package and the exact frontier map on
the declared catalogue.  No priority is claimed.

---

## 11. Claim mapping and reproducibility

```
python3 -m experiments.round18_spectral_frontier.run_all      # writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_spectral_frontier.py  # lane tests
```

- `claims.tsv`: 16 claims `01`–`16` with prefix `R18SPF-`.
- `data/results.json`: exact computations for 14 deterministic checks
  (`C01`–`C14`): static hygiene; catalogue; class K; pinning; rank-product
  moment functional; `Q~`/`R~` non-multiplicativity; slice algebra;
  111-algebra; invariant theory `k = 3`; orbit/regularisation;
  flat-evaluation entropy; separation ledger; primary sources/novelty;
  deterministic rerun.
- `manifest.json`: `results_sha256`, `results_bytes`, `owned_source_sha256`,
  `cited_text_sha256`, parameters/caps, claim and check counts, lane/owner/
  prefix metadata.
- Deterministic (sorted keys, 2-space indent, trailing newline); 14 checks,
  0 failures; runner ~1 s, tests ~3 s.
