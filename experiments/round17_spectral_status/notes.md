# Round-17 Wave-6 lane `spectral_status` — spectral-point status of the regularised lower quantum functional `F~_theta`

Owner: `round17-spectral-status` · round 17 · claim prefix `R17STAT-` ·
lane directory `experiments/round17_spectral_status/` · test file
`tests/test_round17_spectral_status.py`.

Commands:

```bash
python3 -m experiments.round17_spectral_status.run_all
python3 -m pytest -q tests/test_round17_spectral_status.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, the
cyclotomic fields `Q(i)` and `Q(sqrt(2), i)` (exact minimal classes in
`core.py`), and symbolic formulas.  No floating point, randomness, wall clock,
numpy/scipy or sibling-lane import enters `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`.  Bounded finite
computations certify finite identities and orderings only and never prove an
unbounded or asymptotic statement.

**Startup web-search verification.**  A `web_search` call was executed before
any lane file edit.  Recorded main response id: **`my0fwq29aiydv5`** (provider
`openai`; queries on CVZ arXiv:1709.07851 quantum functionals, regularisation/
spectral-point status of the lower quantum functional, and Strassen support
functionals).  Follow-up searches/abstract fetches are recorded as `my0fwsebegmdwj` (SDW26 abstract),
`my0fws6rrhkx9c` (BCFLN abstract), `my0fwsalme51b2` (CVZ abstract),
`my0fwvply5an18` (BCFLN full HTML), `my0fwtf0y3kgq2` (VZ26 abstract),
`my0fx1melqu824` (VZ26 full HTML), `my0fyphf5ock43` (lower quantum functional
search), `my0g8l87nlrxh7` (ALP26 abstract).

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (external theorem with exact version/theorem
number and exact finite certificate), **open** (unresolved, recorded in the
open ledger), **refuted** (candidate functional refuted by an exact finite
certificate).  No priority over CVZ/BCFLN/VZ26/SDW/ALP/Strassen is claimed.

---

## 0. Short verdict

The lane attacks the Wave-5 open problem: *is the regularised lower quantum
functional* `F~_theta(T) = 2^{R_theta(T)}`, `R_theta(T) = sup_n (1/n) E_theta(T^{x n})`,
*a universal spectral point outside `T_lq`?*  (Recall `E_theta` is the lower
quantum entropy of CVZ, `E^theta` the upper quantum entropy and `M^theta(T) =
sum_b theta_b log_2 R_b(T)` the flat rank bound.)  The lane delivers a sharp
partial determination and exact obstructions; it does **not** resolve
multiplicativity/additivity.

1. **Axiom package (Theorem 2).**  `F~_theta` is a well-defined Fekete limit,
   restriction monotone, normalised, supermultiplicative, superadditive, and
   **power-homogeneous** (`F~_theta(T^{x m}) = F~_theta(T)^m`); it is
   sandwiched `F_theta <= F~_theta <= M^theta` and `F~_theta <= F^theta` for
   laminar `theta`, agrees with `F_theta = F^theta` on `T_lq`, and equals the
   CVZ spectral point for singleton `theta`.  Therefore the **only** unproved
   spectral-point axioms are multiplicativity and additivity.
2. **Positive `k=3` result (Theorem 1).**  For `k=3` the three canonical
   bipartitions are exactly the singleton-vs-rest cuts (`P_s^3 = P_lam^3 =
   P^3`), so `F~_theta = F_theta = F^theta` is a universal spectral point for
   every `theta`; the first possible failure is `k >= 4` with a
   non-singleton-supported laminar `theta`.
3. **Exact finite-power flat-marginal obstruction (Theorem 4).**  For the
   Choi-type family `T_M = sum_{i,j} M[i][j]|i,j,i,j>` (`k=4`,
   `AB|CD`), flatness of a marginal in the local `SL`-orbit closure of
   `T_M^{x n}` forces the diagonal-factorisation matrix `(M^{circ 2})^{x n}`
   to have rank 1.  Its exact rank is `rank(M^{circ 2})^n`.  Hence flatness is
   reachable iff `rank(M^{circ 2}) = 1` (entrywise rank one, e.g.
   `M1 = [[1,1],[1,1]]`, which factorises across `AC|BD` and is all-cuts-flat),
   while for the BCFLN tensor `S_{1/5}` (`M = [[1,2],[2,1]]`,
   `rank(M^{circ 2}) = 2`, exact certificates `2,4,8` at `n=1,2,3`) **no
   finite tensor power admits a flat `AB|CD` marginal**, so
   `E_{delta_{AB|CD}}(S^{x n}) < 2n = E^{delta_{AB|CD}}(S^{x n})` strictly for
   every `n >= 1`.
4. **Exact determinant-bound certificates and an exact non-flat value
   (Theorems 5–6).**  For `S_{1/5}` and the integer representative
   `Q_{12/13}` of the BCFLN `Q_gamma` tensor, both 1-uniform, exact
   `c = |det D|^2/||T||^{2d}` values are `c_S = 1/625` and
   `c_Q = 64/13^4`, both `< 1/256 = (1/4)^4`.  BCFLN Lemma 3.9 + Proposition
   A.1 give `E_{AB|CD} < log_2 4 = 2` at `n=1`.  At `Q_{12/13}` the bound is
   tight: the spectrum `(1/13,4/13,4/13,4/13)` is exactly the Proposition A.1
   optimizer (`gamma = 12/13 in (3/4,1)`), so
   `E_{AB|CD}(Q) = H_{AB|CD}(Q) = log_2 13 - 24/13` exactly,
   `F_theta(Q) = 13*2^{-24/13}`, and `F_theta(Q) < 4 = F^theta(Q)` because
   `13^13 < 2^50` exactly.
5. **All-`n` finite-power strictness (Theorem 7).**  `det(rho_AB(T^{x n})) =
   c_1^{n 4^{n-1}}`; since `c_1 < 4^{-4} = 1/256`, `c_n < (1/4^n)^{4^n}` for
   every `n`, hence `E_{delta_{AB|CD}}(T^{x n}) < 2n` for every `n`.  The
   limit strictness `F~_theta(T) < F^theta(T) = 4` remains **open**: the
   determinant-bound slack is super-exponentially small and cannot decide the
   limit.
6. **Exact no-gos for the declared candidate classes (Theorems 8–9).**  No
   explicit new universal spectral point and no separator of any of the six
   declared balanced matched-B pairs is constructed.  Exact refutations with
   finite certificates: identity-filter entropy fails monotonicity; geometric
   mean of cut ranks fails additivity (`40 > 36`); pointwise min fails
   multiplicativity (`2 > 1`); pointwise max fails multiplicativity (`6 != 9`);
   convex combination of spectral points fails multiplicativity (defect
   `-1/4`); geometric combination of spectral points fails additivity
   (`36 > 32`).  The regularised upper functional is the existing VZ26 point
   `F^theta`; the VZ26 weight class reproduces existing points; the
   sub-semiring extension exists nonconstructively and equals `F^theta` on
   `T_lq`; asymptotic rank/subrank fail multiplicativity (VZ26 Section 1).
7. **Declared pairs and open ledger (Theorems 3, 9–10).**  Exact uniform-theta
   values `4, 2^{20/7}, 2^{16/7}, 2^{8/3}, 2^{18/7}` on the five all-cuts-flat
   pairs; D4/Q8 uniform value `5242880^{1/7} > 2^{18/7}` (`5242880 = 20*2^18`)
   with mutual restriction via the committed exact `Q(sqrt(2),i)` unitary
   R17SPEC3-08.  All six pairs are blind to the whole sandwich.  The open
   ledger preserves nine explicit open problems.

---

## 1. Definitions, conventions, fields, caps

- A `k`-tensor is an element of `V_1 (x) ... (x) V_k` over `C`
  (functional statements) or over `Q` (all exact certificates; every catalogue
  tensor has integer amplitudes).  Restriction `S <= T` iff
  `S = (A_1 (x) ... (x) A_k) T`; direct sum `(+)` and Kronecker product `(x)`
  group the `i`-th legs.  Unit tensor `<r>_k = sum_{j=1}^r e_j^{(x) k}`.
- A **universal spectral point** (CVZ Section 1.1; BCFLN Section 1.1) is a map
  `phi` from `k`-tensors to `R_{>=0}` that is (a) monotone under restriction,
  (b) multiplicative under `(x)`, (c) additive under `(+)`, (d) normalised
  `phi(<r>_k) = r`.
- **Bipartitions.**  Canonical masks `m` with bit 0 set and
  `m != (1<<k)-1`, increasing; `side(m) = {i : bit i of m is set}`.  For `k=4`
  canonical masks are `1,3,5,7,9,11,13`; mask `3 = {0,1}|{2,3} = AB|CD`,
  mask `5 = {0,2}|{1,3} = AC|BD`, mask `9 = {0,3}|{1,2} = AD|BC`.
- `rho_b(T) = Tr_{b^c} |T><T| / <T,T>`; spectrum = rational spectrum of
  `G = M M^T` divided by `tr G = <T,T>` (exact characteristic polynomial over
  Q plus rational roots).
- **Flat cut**: every nonzero eigenvalue of `rho_b` equals `1/r_b`; exact
  integer criterion `r G^2 = tr G` (`core.is_flat`).  **Balanced/1-uniform**:
  `rho_i(T) = I_{d_i}/d_i` for every party (checked as flat with full rank
  `d_i` on every singleton cut).
- **Quantum functionals** (CVZ Section 3; BCFLN Section 2):
  - lower `E_theta(t) = max_{[phi] in closure(SL . t)} H_theta(phi)`,
    `H_theta(phi) = sum_b theta_b H(rho_b(phi))`, `F_theta = 2^{E_theta}`;
  - upper `E^theta(t) = sup { sum_b theta_b H(lambda^{(b)}/n) : n >= 1,
    lambda^{(b)} |- n, prod_b P^{(b)}_{lambda^{(b)}} t^{x n} != 0 }`
    (`P^{(b)}` is the isotypic projection for the bipartition grouping
    `V_b = (x)_{i in S_b} V_i`), `F^theta = 2^{E^theta}`;
  - rank bound `M^theta(T) = sum_b theta_b log_2 R_b(T)`: `E^theta <= M^theta`
    for laminar `theta` (BCFLN Prop 3.2), `E_theta <= M^theta` for every
    `theta` (BCFLN footnote 10), `E_theta <= E^theta` (CVZ Thm 3.24);
  - `F_theta` is normalised, super-additive, super-multiplicative,
    degeneration-monotone (CVZ Thm 3.19); for singleton-supported `theta`,
    `E_theta = E^theta` and `F_theta = F^theta` is a universal spectral point
    (CVZ Thm 3.30 / Cor 3.31).
- **Regularisations.**  `R_theta(T) = sup_{n>=1} (1/n) E_theta(T^{x n})`,
  `F~_theta = 2^{R_theta}`; `R^theta(T) = inf_n (1/n) E^theta(T^{x n})`,
  `F~^theta = 2^{R^theta}`.
- **`T_lq`** (BCFLN Def 4.1): the laminar-quantum-robust sub-semiring
  `{ t : F_theta(t) = F^theta(t) for every laminar theta }`; contains embedded
  3-tensors, `W_4` (BCFLN Thm 4.24), graph tensors.
- **Capacity** `cap(psi) = inf_{g in SL} ||g psi||` (`SL = SL_{d_1} (x) ... (x)
  SL_{d_k}`).  For a tensor with uniform one-body marginals, `cap(psi) =
  ||psi||` (BCFLN Cor 3.5).
- **Fields and caps.**  Exact certificates over `Q`; cyclotomic unitary
  certificates over `Q(i)` and `Q(sqrt(2),i)`; quantum/support statements over
  `C`.  Caps: 13 exact catalogue tensors; 6 declared pairs; finite-power
  obstruction levels `n=1,2,3`; `S` at `p=1/5`; `Q_gamma` at `gamma=12/13`;
  entropy brackets `(17/10,9/5)` for `S` and `(9/5,19/10)` for `Q`.  All
  bounded computations certify finite identities/orderings only.

---

## 2. Theorem 1 — positive `k=3` status and the first possible gap

**Theorem 1.**  Let `k = 3`.  Every bipartition of `[3]` is a
singleton-vs-the-rest bipartition (`{{1},{2,3}}`, `{{2},{1,3}}`,
`{{3},{1,2}}`), i.e. `P_s^3 = P_lam^3 = P^3`.  Hence for every `theta in P(B)`
and every complex 3-tensor `T`,
```
F_theta(T) = F^theta(T) = F~_theta(T)
```
and this common value is a universal spectral point (CVZ Theorem 3.30,
Corollary 3.31).  Consequently the spectral-point question for `F~_theta`
first becomes non-trivial at `k >= 4` with a laminar `theta` that puts positive
mass on a non-singleton bipartition.

*Proof.*  The three canonical masks of `k=3` are `1,3,5`; the party masks are
`party_mask(3,0)=1`, `party_mask(3,1)=5`, `party_mask(3,2)=3`
(`core.party_mask`), so the sets coincide (exact certificate in
`sections.regularized_lower_axioms.k3_positive_result`).  Every distribution on
`P^3` is therefore supported on singleton-vs-the-rest bipartitions.  CVZ
Theorem 3.30 shows `E_theta = E^theta` for singleton-supported `theta`, and
Corollary 3.31 makes `F_theta = F^theta` a universal spectral point.  Then
`F_theta(T^{x n}) = F_theta(T)^n` for every `n`, so
`F~_theta(T) = sup_n F_theta(T^{x n})^{1/n} = F_theta(T) = F^theta(T)`. ∎

---

## 3. Theorem 2 — axiom package for the regularised lower functional

**Theorem 2.**  Let `theta in P(B)` and let `T, S` be complex `k`-tensors.
Then `R_theta` and `F~_theta = 2^{R_theta}` satisfy:

1. **Well-definedness.**  `a_n := E_theta(T^{x n})` is superadditive
   (`a_{m+n} >= a_m + a_n`, CVZ Theorem 3.19(iii)) and bounded above by
   `n * sum_b theta_b log_2 min(dim V_S, dim V_{S^c})` (CVZ Theorem 3.19(v)).
   By Fekete's lemma `R_theta(T) = sup_n a_n/n = lim_n a_n/n` exists.
2. **Restriction monotonicity.**  `E_theta` is monotone under degeneration
   (CVZ Theorem 3.19(iv)); restriction is a degeneration, so
   `S <= T => E_theta(S^{x n}) <= E_theta(T^{x n})` for all `n`, hence
   `R_theta(S) <= R_theta(T)`.
3. **Normalisation.**  `E_theta(<r>_k) = log_2 r` (CVZ Example 3.18) and
   `R_theta(<r>_k) <= M^theta(<r>_k) = log_2 r`, so `R_theta(<r>_k) = log_2 r`
   and `F~_theta(<r>_k) = r`.
4. **Supermultiplicativity.**  `F_theta(S^{x n} (x) T^{x n}) >=
   F_theta(S^{x n}) F_theta(T^{x n})` (CVZ Theorem 3.19(iii)); taking `n`-th
   roots and suprema gives `F~_theta(S (x) T) >= F~_theta(S) F~_theta(T)`.
5. **Superadditivity.**  `(S (+) T)^{x n} = (+)_k (S^{x k} (x)
   T^{x(n-k)})^{(+ C(n,k))}`; superadditivity and supermultiplicativity of
   `F_theta` give
   `F_theta((S(+)T)^{x n}) >= sum_k C(n,k) F_theta(S^{x k}) F_theta(T^{x(n-k)})`,
   and with `F_theta(S^{x k}) >= (F~_theta(S)-eps)^k`,
   `F_theta(T^{x(n-k)}) >= (F~_theta(T)-eps)^{n-k}` for large `k` (the
   boundary terms are absorbed by the binomial/epsilon argument) one obtains
   `F_theta((S(+)T)^{x n}) >= (F~_theta(S)+F~_theta(T)-2eps')^n`; taking
   `n`-th roots and `eps -> 0` yields `F~_theta(S (+) T) >= F~_theta(S) +
   F~_theta(T)`.
6. **Power-homogeneity.**  For every integer `m >= 1`,
   `R_theta(T^{x m}) = m R_theta(T)` and `F~_theta(T^{x m}) =
   F~_theta(T)^m`.
   *Proof.*  `R_theta(T^{x m}) = sup_n (1/n) E_theta(T^{x m n})`.  The
   sequence `b_q := E_theta(T^{x m q})` is superadditive in `q`, so by Fekete
   `sup_q b_q/q = lim_q b_q/q`.  Since `E_theta(T^{x n})/n -> R_theta(T)` and
   `mq -> infinity`, `lim_q E_theta(T^{x m q})/(m q) = R_theta(T)`, i.e.
   `lim_q b_q/q = m R_theta(T)`.  Conversely `sup_n E_theta(T^{x m n})/n >=
   E_theta(T^{x m q})/(m q)` for `n = m q`, so `R_theta(T^{x m}) =
   sup_q b_q/q = m R_theta(T)`.  Exponentiating gives the `F`-scale identity.
7. **Sandwich.**  `F_theta(T) <= F~_theta(T)` (term `n=1`); `E_theta(X) <=
   M^theta(X)` for all `X` (BCFLN footnote 10) gives
   `F~_theta(T) <= sup_n M^theta(T^{x n})^{1/n} = M^theta(T)` because
   flattening ranks multiply under `(x)`.  For laminar `theta`,
   `F_theta <= F^theta` (CVZ Theorem 3.24) and `F^theta` is multiplicative
   (VZ26 Theorem 6.8), so `F~_theta(T) <= F^theta(T)`.
8. **Agreement on `T_lq`.**  If `F_theta(T) = F^theta(T)` (for all laminar
   `theta`, i.e. `T in T_lq`), the sandwich gives
   `F~_theta(T) = F_theta(T) = F^theta(T)`; this is the anchored spectral
   value of BCFLN Proposition 4.3 on `T_lq`.
9. **Singleton `theta`.**  For `theta in P_s`, `F_theta = F^theta` on all
   tensors (CVZ Theorem 3.30, Corollary 3.31), so
   `F~_theta = F_theta = F^theta` is the CVZ universal spectral point.

*Proof of (8), (9).*  Immediate from (7) and the cited theorems. ∎

**What remains open.**  Let `theta in P_lam^k \ P_s^k` (`k >= 4`).  Axioms
(a) monotonicity, (d) normalization already hold for `F~_theta`; so `F~_theta`
is a universal spectral point **iff it is multiplicative and additive**.
Neither is proved or refuted here.  This is recorded as OPEN-1.

**Exact finite certificates (`results.json: regularized_lower_axioms`).**
- Normalisation: for `r in {1,2,3,4}` and `k in {3,4}`, `<r>_k` has all cut
  ranks equal to `r`, and the uniform-theta geometric mean equals `r` exactly.
- Power-homogeneity on a flat tensor: `a1` has ranks `(1,4,4)` and
  `a1^{x 2}` ranks `(1,16,16)`; with `theta = (delta_1 + delta_5)/2` the
  values are `2` and `4 = 2^2` exactly.
- Supermultiplicativity: `tx` ranks `(1,2,2)`, `tz` ranks `(2,1,2)`,
  `tx x tz` ranks `(2,2,4)`; `theta = delta_1` gives `F_tx=1`, `F_tz=2`,
  `F_{tx x tz}=2 = 1*2` exactly.
- Superadditivity / rank-product upper bound: `a1 (+) a2` has ranks `(5,5,8)`
  and `theta = (delta_1 + delta_5)/2` gives `M^theta(a1)=2`,
  `M^theta(a2)=4`, `M^theta(a1+a2)=sqrt(40)`; hence
  `6 = F_theta(a1)+F_theta(a2) <= F_theta(a1+a2) <= sqrt(40)` with
  `40 > 36`.  (On this non-flat direct sum the rank geometric mean is the
  upper bound `M^theta`, not `F_theta`.)

---

## 4. Theorem 3 — flat evaluation and exact declared-pair values

**Theorem 3.**  Let `theta in P(B)` and let `T` be an all-cuts-flat complex
`k`-tensor.  Then
```
E_theta(T) = R_theta(T) = M^theta(T) = sum_b theta_b log_2 R_b(T),
F_theta(T) = F~_theta(T) = prod_b R_b(T)^{theta_b},
```
and for laminar `theta` also `E^theta(T) = R^theta(T) = M^theta(T)` and
`F^theta(T) = prod_b R_b(T)^{theta_b}`.

*Proof.*  For `phi` in the orbit closure, flattening ranks are lower
semicontinuous so `R_b(phi) <= R_b(T)` and `H(rho_b(phi)) <= log_2 R_b(phi)
<= log_2 R_b(T)`, giving `E_theta(T) <= M^theta(T)`.  Since `T` is
all-cuts-flat the identity filter attains `H(rho_b(T)) = log_2 R_b(T)`
simultaneously for all `b`, so `E_theta(T) >= H_theta(T) = M^theta(T)`.  Hence
`E_theta(T) = M^theta(T)`.  For laminar `theta`, `E^theta <= M^theta` (BCFLN
Prop 3.2) and `E_theta <= E^theta` (CVZ Thm 3.24), so
`E^theta(T) = M^theta(T)`.  Regularisation: `M^theta(T^{x n}) = n M^theta(T)`,
so `R_theta(T) <= M^theta(T)` and `R_theta(T) >= E_theta(T) = M^theta(T)`; and
`F^theta` is multiplicative for laminar `theta` (VZ26 Thm 6.8), giving
`R^theta(T) = E^theta(T) = M^theta(T)`. ∎

**Exact declared-pair table (`results.json: flat_evaluation_and_pairs`).**
The five all-cuts-flat declared pairs have matched rank profiles, so every
`theta` gives equal values on the two members; the uniform-over-all-canonical-
masks exponents are:

| pair | `k` | ranks | uniform `F`-value | `log_2` |
|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `[4,4,4]` | `64^{1/3} = 4` | `2` |
| `OA_plus / OA_minus` | 4 | `[4,16,16,4,16,4,4]` | `2^{20/7}` | `20/7` |
| `T1_m1 / T2_m1` | 4 | `[8,8,8,2,4,4,4]` | `2^{16/7}` | `16/7` |
| `T1_m2 / T2_m2` | 5 | `[16,...,4,4,4]` | `2^{40/15} = 2^{8/3}` | `8/3` |
| `Twisted_Z2xZ2` | 4 | `[4,4,16,4,16,4,4]` | `2^{18/7}` | `18/7` |

The profiles are committed Wave-4 data (source `R17SPEC3-07`), read as
committed data; the exponent computations are exact here.  For `D4/Q8` the
committed profile is `[8,8,20,8,8,8,8]` with mask `5` (`AC|BD`) non-flat and
the other six masks flat; the uniform-theta product is
`8^6 * 20 = 5242880`, and `5242880 = 20 * 2^18 > 2^18` gives the exact strict
comparison `5242880^{1/7} > 2^{18/7}`.  Since `D4` and `Q8` are mutually
restricting by the committed exact `Q(sqrt(2),i)` unitary (R17SPEC3-08), every
restriction-monotone functional (in particular `F_theta`, `F~_theta`,
`F^theta`) agrees on the pair.

**Exact catalogue data rebuilt here.**  `S_{1/5}` (integer representative
`|0000>+|1111>+2|0101>+2|1010> = sqrt(10) S_{1/5}`) is balanced with profile
`[2,4,2,2,4,2,2]`, non-flat at masks `3,5,9` and flat at `1,7,11,13`; at
mask `3 = AB|CD` its reduced spectrum is `(2/5,2/5,1/10,1/10)` with exact
entropy bracket `17/10 < H < 9/5`.  `Q_{12/13}` (integer representative
`4|0000>+3|0101>+3|1010>+|0110>+|1001>+4|1111>` of the BCFLN `Q_gamma`
tensor at `gamma=12/13`) is balanced with profile `[2,4,4,2,4,2,2]`; at mask
`3` its spectrum is `(4/13,4/13,4/13,1/13)` with exact entropy bracket
`9/5 < H < 19/10`.  `W_4` has profile `[2,2,2,2,2,2,2]`, is not balanced,
and is flat on the three non-singleton cuts (`(1/2,1/2)`) and non-flat on the
singleton cuts (`(3/4,1/4)`); it lies in `T_lq` (BCFLN Theorem 4.24).

---

## 5. Theorem 4 — exact flat-marginal rank obstruction (Choi family)

Let `M` be a `d_A x d_B` matrix with nonnegative integer entries and
```
T_M = sum_{i,j} M[i][j] |i>_A |j>_B |i>_C |j>_D   (k = 4),
```
so that the `AB|CD` (mask 3) flattening of `T_M` is the diagonal matrix
`D = diag_{(i,j)} M[i][j]`.  For `n >= 1`, the `AB|CD` flattening of
`T_M^{x n}` is `D_n = diag_{(I,J)} F_{I,J}` with
`F_{I,J} = prod_{t=1}^n M[i_t][j_t]`, where `I=(i_1,...,i_n)` indexes the
`n`-copy space of `A` and `J=(j_1,...,j_n)` that of `B`.

**Theorem 4.**  Suppose `phi = (A_A (x) A_B (x) A_C (x) A_D) T_M^{x n}` with
invertible local maps `A_i in GL(d_i^n)` (or `phi` is a limit of such tensors
with all four local maps invertible).  If the reduced density matrix
`rho_{AB}(phi)` is flat of full rank `(d_A d_B)^n`, then the matrix
`(M^{circ 2})^{x n}` (entrywise square, then `n`-fold Kronecker product) has
rank `1`.  Since `rank((M^{circ 2})^{x n}) = rank(M^{circ 2})^n`, flatness of
the `AB|CD` marginal is reachable iff `rank(M^{circ 2}) = 1`, i.e. iff
`M[i][j] = alpha_i beta_j` is entrywise of product form.

*Proof.*  Write `P = A_A (x) A_B`, `Q = A_C (x) A_D`, so
`O := phi_{AB|CD} = P D_n Q^T`.  Flatness of `rho_{AB}(phi) = O O^dagger /
tr(O O^dagger)` of full rank `d^n := (d_A d_B)^n` means
`O O^dagger = c I_{d^n}` with `c > 0`.  Hence
```
(P D_n Q^T)(Q^* D_n P^dagger) = c I
=>  D_n Z D_n = c P^{-1} P^{-dagger},     Z := Q^T Q^*.
```
Here `Z = (A_C^T A_C^*) (x) (A_D^T A_D^*) = Z_C (x) Z_D` is a Kronecker
product of positive-definite matrices (for any complex `A_C`,
`Z_C = A_C^T A_C^*` is Hermitian positive definite:
`x^dagger Z_C x = ||A_C conj(x)||^2 > 0`), and
`P^{-1} P^{-dagger} = (A_A^{-1} A_A^{-dagger}) (x) (A_B^{-1} A_B^{-dagger})
=: U (x) V` is a Kronecker product of positive-definite matrices.  Comparing
diagonal entries `(I,J),(I,J)` of `D_n Z D_n = c U (x) V` gives
```
F_{I,J}^2 (Z_C)_{I,I} (Z_D)_{J,J} = c U_{I,I} V_{J,J}
```
with all factors positive.  Rearranging,
```
F_{I,J}^2 = alpha(I) beta(J),   alpha(I) := c U_{I,I}/(Z_C)_{I,I},
                                beta(J)  := V_{J,J}/(Z_D)_{J,J}.
```
The matrix `(F_{I,J}^2)_{I,J}` therefore has rank 1.  But
`F_{I,J}^2 = prod_t M[i_t][j_t]^2`, which is exactly the Kronecker power
`(M^{circ 2})^{x n}`, whose rank over `Q` is `rank(M^{circ 2})^n` (rank of a
Kronecker product is the product of the ranks).  Hence
`rank(M^{circ 2})^n = 1`, i.e. `rank(M^{circ 2}) = 1`.  Conversely, if
`M[i][j] = alpha_i beta_j`, then `T_M` factorises as
`(sum_i alpha_i |i,i>_{AC}) (x) (sum_j beta_j |j,j>_{BD})`; its `AB` marginal
is `rho_A(alpha) (x) rho_B(beta)`, and whitening the two single-party
marginals by local maps on `A` and `B` attains a flat `AB` marginal of rank
`R_A R_B = R_{AB|CD}(T_M)` at `n=1` (when `alpha, beta` have full support).
For `phi` in the orbit closure (a limit of invertible local maps): if
`rho_{AB}(phi)` has full rank `d^n`, then `O = lim P_k D_n Q_k^T` is
invertible; `D_n` is invertible, so all limit maps are invertible and the
diagonal argument passes to the limit by continuity. ∎

**Consequence (strict finite-power gap).**  For
`S_{1/5} ~ T_M` with `M = [[1,2],[2,1]]`, `M^{circ 2} = [[1,4],[4,1]]` has
determinant `1 - 16 = -15 != 0`, hence `rank(M^{circ 2}) = 2` and
`rank((M^{circ 2})^{x n}) = 2^n > 1` for every `n >= 1`.  Therefore no flat
`AB|CD` marginal of full rank exists in the local orbit closure of
`T_M^{x n}`, and the compact normalized orbit closure attains its maximum
entropy at a non-flat state:
```
E_{delta_{AB|CD}}(S^{x n}) < log_2 R_{AB|CD}(S^{x n}) = n log_2 4 = 2n
```
for every `n >= 1`.  (The exact finite-power strictness is also certified by
the determinant bound of Theorem 6 below for `S` and `Q_{12/13}`, so the
strictness statement does not rely on compactness alone.)

**Exact finite certificates (`results.json: choi_flat_obstruction`).**
- `M = [[1,2],[2,1]]`: exact `rank(M^{circ 2}) = 2` (`det = -15`), exact
  ranks of `(M^{circ 2})^{x n}` are `2, 4, 8` for `n = 1, 2, 3`.
- `M1 = [[1,1],[1,1]]`: `rank(M1^{circ 2}) = 1`, exact ranks `1,1,1`;
  `T_{M1}` is all-cuts-flat (`rho_{AB|CD}` spectrum `(1/4,1/4,1/4,1/4)`).
- `T_M` (S_{1/5} representative): profile `[2,4,2,2,4,2,2]`, not all-cuts-flat,
  `rho_{AB|CD}` spectrum `(2/5,2/5,1/10,1/10)`.

**Honest limit.**  Theorem 4 proves `E_theta(S^{x n}) < 2n` for every finite
`n`, not `lim_n E_theta(S^{x n})/n < 2`.  A strict inequality of the limit
`R_theta(S) < 2` (equivalently `F~_theta(S) < F^theta(S) = 4`) is recorded as
OPEN-2/OPEN-3.

---

## 6. Theorems 5–6 — exact determinant-bound certificates and the exact value at `Q_{12/13}`

**Theorem 5 (determinant bound, exact values).**  Let `T` be a complex
4-tensor with uniform one-body marginals (1-uniform), so `cap(T) = ||T||`
(BCFLN Corollary 3.5), and let `D` be its `d x d` `AB|CD` flattening
(`d = d_A d_B`).  Then for every `varphi` in the `SL`-orbit closure of `T`,
```
det(rho_{AB}(varphi)) = |det(varphi_{AB|CD})|^2 / ||varphi||^{2d}
                      <= |det D|^2 / ||T||^{2d} =: c(T)
```
(BCFLN Lemma 3.9; `det(varphi_{AB|CD}) = det D` because the `SL` local maps
have determinant 1 on each leg).  Hence
```
E_{delta_{AB|CD}}(T) <= S_d(c(T)),
```
where `S_d(c)` is the maximum entropy of a probability distribution on `d`
points with product `<= c` (BCFLN Proposition A.1).  In particular, if
`c(T) < (1/d)^d`, then `E_{delta_{AB|CD}}(T) < log_2 d = E^{delta_{AB|CD}}(T)`.

*Proof.*  Immediate from BCFLN Lemma 3.9 and Proposition A.1: the uniform
distribution on `d` points is the unique maximizer of entropy without
constraint and has product `(1/d)^d`; if `c < (1/d)^d` the constraint is
binding and the maximum is strictly smaller. ∎

**Exact certificates (`results.json: determinant_bound_certificates`).**
- `S_{1/5}` (integer representative): mask `3 = AB|CD`, `d = 4`,
  `det D = 4` (`D = diag(1,2,2,1)`), `||T||^2 = 10`,
  `c = 4^2 / 10^4 = 16/10000 = 1/625 < 1/256 = (1/4)^4`.  Hence
  `E_{AB|CD}(S) <= S_4(1/625) < 2 = E^{AB|CD}(S)` (independently of BCFLN
  Proposition 3.8, which also applies with `p = 1/5 in (0,1/2)` and
  `theta(AB|CD) > 0`).
- `Q_{12/13}` (integer representative of BCFLN `Q_gamma` at `gamma=12/13`):
  mask `3 = AB|CD`, `d = 4`,
  `D = [[4,0,0,0],[0,3,1,0],[0,1,3,0],[0,0,0,4]]`, `det D = 128`,
  `||T||^2 = 52`, `c = 128^2 / 52^4 = 2^6 / 13^4 = 64/28561 < 1/256`
  (`64*256 = 16384 < 28561`).

**Theorem 6 (exact value at `Q_{12/13}`).**  For `Q_{12/13}` the determinant
bound of Theorem 5 is tight.  The reduced spectrum is
`(1/13, 4/13, 4/13, 4/13)`.  It is exactly the Proposition A.1 optimizer for
`d = 4` and `c = 64/13^4`: with `gamma = 12/13 in (3/4, 1)`, one eigenvalue
is `1 - gamma = 1/13`, the other three are `gamma/3 = 4/13`, and
`(gamma/3)^3 (1-gamma) = (4/13)^3 (1/13) = 64/13^4 = c` exactly.  Therefore
`sections.determinant_bound_certificates` shows
```
H_{AB|CD}(Q) = -4*(4/13) log_2(4/13) - (1/13) log_2(1/13)
             = log_2 13 - 24/13
E_{AB|CD}(Q) = H_{AB|CD}(Q)   (both <= S_4(c) = H and >= H)
F_theta(Q)   = 13 * 2^{-24/13}
```
and the exact integer inequality `13^13 < 2^50` proves
`F_theta(Q)^13 = 13^13 / 2^24 < 2^26 = 4^13 = F^theta(Q)^13`, i.e.
`F_theta(Q) < 4 = F^theta(Q)` exactly.  This reproduces BCFLN Appendix B's
tightness statement at the rational parameter `gamma = 12/13` with an
independent exact certificate.  Note `13^13 = 302875106592253` and
`2^24 = 16777216` are exactly the integers returned by
`two_to_entropy_power((4/13,4/13,4/13,1/13))`, confirming
`2^{13 H} = 13^13/2^24` (equivalently `H = log_2 13 - 24/13`).

**Exact value of the integer certificates:** `two_to_entropy_power` for `S` is
`(5^{10}, 4^3, 10) = (9765625, 64, 10)` (unreduced `(10^{10},4^8,10)`); `2^{10 H_S} = 5^10/4^8` and
`17/10 < H_S < 9/5` is decided by exact powers.  For `Q` it is
`(13^13, 2^24, 13)` and `9/5 < H_Q < 19/10` is decided by exact powers.

---

## 7. Theorem 7 — all-`n` finite-power strictness

**Theorem 7.**  Let `T` be a 1-uniform 4-tensor whose `AB|CD` flattening `D` is
a `d x d` diagonal matrix with `d = 4`, and put
`c_1 := |det D|^2/||T||^{2d} = det(rho_{AB}(T))`.  Then for every `n >= 1`,
```
det(rho_{AB}(T^{x n})) = c_1^{n d^{n-1}}.
```
Consequently, if `c_1 < 4^{-4} = 1/256`, then
`det(rho_{AB}(T^{x n})) < (1/4^n)^{4^n}` for every `n >= 1`, and BCFLN
Lemma 3.9 + Proposition A.1 give
```
E_{delta_{AB|CD}}(T^{x n}) < n log_2 4 = n E^{delta_{AB|CD}}(T)   for all n >= 1.
```

*Proof.*  `T^{x n}` has `AB|CD` flattening `D_n = D^{x n}` (up to the basis
reordering of the grouped legs), a `d^n x d^n` matrix.  The determinant of a
Kronecker power of a `d x d` matrix is
`det(D^{x n}) = det(D)^{n d^{n-1}}`; the norm satisfies
`||T^{x n}||^2 = (||T||^2)^n`; applying BCFLN Lemma 3.9 with `d_n = d^n` gives
```
det(rho_{AB}(T^{x n})) = |det D|^{2 n d^{n-1}} / (||T||^2)^{n d^n} = c_1^{n d^{n-1}}.
```
For `d = 4`, the exponent is `n 4^{n-1}`.  If `c_1 < 4^{-4}`, then
`c_1^{n 4^{n-1}} < 4^{-4 n 4^{n-1}} = 4^{-n 4^n} = (1/4^n)^{4^n}`.  Applying
BCFLN Lemma 3.9 and Proposition A.1 to `T^{x n}` (which is also 1-uniform,
hence `cap = norm`) gives the strict inequality. ∎

**Exact certificates (`results.json: tensor_powers_strict_gap`).**
- `c_1(S) = 1/625 < 1/256`, `c_1(Q) = 64/13^4 < 1/256`; for `n=2` the exact
  exponent is `2 * 4 = 8`, `c_2 = c_1^8` and `c_2 < 4^{-32}` (exact rational
  comparisons).
- Identity-filter spectrum of `S^{x 2}`: the `AB|CD` flattening rank is 16
  (profile `[4,16,4,4,16,4,4]`), the 16 probabilities are exactly the pairwise
  products of `(2/5,2/5,1/10,1/10)`, and `2^{H(S^{x 2})} = 2^{2 H(S)}` is
  certified by the exact integer identity
  `(n_2)^{L_1} (d_1)^{2 L_2} = (d_2)^{L_1} (n_1)^{2 L_2}`.
- For both `S` and `Q`, `c_1 < 1/256 => c_n < (1/4^n)^{4^n}` for every `n`.

**Open limit.**  The finite-power strictness does not decide whether
`R_{delta_{AB|CD}}(T) = lim_n (1/n) E_{delta_{AB|CD}}(T^{x n})` equals
`log_2 4 = 2` or is strictly smaller.  The determinant-bound slack is
super-exponentially small: for c leading to Proposition A.1, the entropy
deficit is `O(eps log(1/eps))` with `eps ~ c * k^k ~ (4/5)^{n k}` -> 0, so
determinant bounds cannot decide the limit.  Preserved as OPEN-2/OPEN-3.

---

## 8. Theorem 8 — exact no-gos for pointwise/geometric/convex candidates

All statements are proved by exact finite certificates (no floats) in
`results.json: candidate_no_gos`.

1. **Identity-filter entropy functional.**
   `Psi_theta(T) = prod_b (2^{H(rho_b(T))})^{theta_b}` fails restriction
   monotonicity.  Witness: `T = |000> + 2|111>`, local map
   `A_0 = diag(2,1)` on party 0, `A_1 = A_2 = I`:
   `(A_0 (x) A_1 (x) A_2) T = 2(|000> + |111>)`, so `T' <= T`, while
   `H(rho_0(T)) = H(1/5,4/5) < 1 = H(1/2,1/2) = H(rho_0(T'))` (exact integer
   comparison `2^{H(T)} = (5^5/4^4)^{1/5} < 2`).  Hence `Psi` is not monotone.
2. **Geometric mean of cut ranks.**  `phi(T) = sqrt(R_1(T) R_5(T))` is
   normalised and multiplicative (ranks multiply) but fails additivity on
   `a1 (+) a2`: `phi(a1) = sqrt(1*4) = 2`, `phi(a2) = sqrt(4*4) = 4`,
   `phi(a1 (+) a2) = sqrt(5*8) = sqrt(40) > 6 = 2+4`; exact certificate
   `40 > 36`.
3. **Pointwise min.**  On `tx` (profile `(1,2,2)`) and `tz` `(2,1,2)`:
   `min(tx) = 1`, `min(tz) = 1`, `tx x tz` has profile `(2,2,4)`,
   `min = 2 != 1 = 1*1`; fails multiplicativity.
4. **Pointwise max.**  On `profile_322` `(3,2,2)` and `profile_223`
   `(2,2,3)`: `max = 3`, `3`, but the tensor product has profile `(6,4,6)` and
   `max = 6 != 9 = 3*3`; fails multiplicativity.
5. **Convex combination of spectral points.**  `h = (R_1 + R_5)/2` on `tx`
   and `ty` `(2,2,1)`: `h(tx) = 3/2`, `h(ty) = 3/2`, `tx x ty` has profile
   `(2,4,2)`, `h = 2`, defect `h(prod) - h(tx) h(ty) = -1/4`; fails
   multiplicativity.  (General formula: for distinct spectral points
   `phi_1, phi_2` and `lambda in (0,1)`, the convex combination has
   `h(S x T) - h(S) h(T) = +lambda(1-lambda)(phi_1(S)-phi_2(S))
   (phi_1(T)-phi_2(T))`.)
6. **Geometric combination of spectral points.**  `g = sqrt(R_1 R_5)` on `tx`
   and `<2>_3`: `g(tx) = sqrt(2)`, `g(<2>_3) = 2`,
   `tx (+) <2>_3` has profile `(3,4,4)`, `g = sqrt(12)`, and
   `sqrt(12) > 2 + sqrt(2) <=> 12 > 6 + 4 sqrt(2) <=> 36 > 32`; fails
   additivity.
7. **Sandwich no-go on the declared pairs.**  For every `theta in P_lam` and
   every universal spectral point `Phi` with `F_theta <= Phi <= F^theta`:
   on the five all-cuts-flat pairs `Phi(T_1) = Phi(T_2) =
   prod_b R_b^{theta_b}` (matched profiles); on `D4/Q8`,
   `Phi(T_D4) = Phi(T_Q8)` because `D4` and `Q8` are mutually restricting via
   the committed exact `Q(sqrt(2),i)` unitary R17SPEC3-08.  Hence the whole
   sandwich is blind on all six declared pairs.

---

## 9. Theorem 9 — construction-class verdicts and equivalence no-go

**Theorem 9.**  For the declared classes of candidate universal spectral
points:

1. **Regularised upper quantum functional.**  For laminar `theta`, `F^theta`
   is a spectral point (VZ26 Theorem 6.8 / Theorem 1.9), hence
   `E^theta(T^{x n}) = n E^theta(T)` and `R^theta(T) = inf_n (1/n) E^theta(T^{x n})
   = E^theta(T)`, i.e. `F~^theta = F^theta` is an existing point.  For
   non-laminar `theta` the upper quantum functional is not normalised on
   `<2>_4` (BCFLN Claim D.3), so no spectral point is produced.
2. **VZ26 weight regularisation class.**  Every `A`-good multiplicative weight
   `w` regularises to a spectral point `F_w(s) = sup{w(a)^{1/n} : a in A,
   a <= s^{x n}}` (VZ26 Definition 2.3, Theorem 2.4).  For flattening-rank
   weights `w_theta = prod_b R_b^{theta_b}` the regularisation is `F^theta`
   (VZ26 Theorem 5.4, Corollary 6.12, Theorem 6.8), and for singleton `theta`
   the CVZ point; no new point arises from this class.
3. **Sub-semiring extension.**  For every laminar `theta`, there exists a
   universal spectral point extending the spectral point `F_theta = F^theta`
   on `T_lq` (Strassen Proposition 3.3; BCFLN Proposition 4.3).  It equals
   `F^theta` on `T_lq`; its values on `T^k \ T_lq` are not explicit.
   Note `F_theta` itself is not a universal spectral point for
   `theta in P^k \ P_s^k` (BCFLN Theorem 3.14).
4. **Asymptotic rank and asymptotic subrank.**  `R~` and `Q~` are not
   universal spectral points: they are not multiplicative.  Exact witness:
   `<2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2>`; `R(<2,2,2>) <= 7 < 8` by
   Strassen's seven-term decomposition, so `R~(<2,2,2>) < 8 = 2*2*2 =
   R~(<2,1,1>) R~(<1,2,1>) R~(<1,1,2>)`; and `Q~(<2,2,2>) = 4 > 1 = 1*1*1 =
   Q~(<2,1,1>) Q~(<1,2,1>) Q~(<1,1,2>)` (VZ26 Section 1).
5. **VZ26 value interval and interpolation.**  For every complex tensor `T`,
   the set of values `{Phi(T) : Phi in Delta}` is the closed interval
   `[Q~(T), R~(T)]` (VZ26 Theorem 1.1 / Theorem 3.1; path-connectedness), and
   the interpolation paths `F^{[t]}_{f_0}` are spectral points (VZ26
   Theorem 1.3 / Theorem 2.10).  No explicit separator is constructed in this
   lane.
6. **Regularised support functionals.**  For singleton `theta` the upper
   support functional coincides with the CVZ/singleton quantum functional
   `F^theta = F_theta` (SDW26 Theorem 1.1), hence its regularisation equals
   the same existing point.  For non-singleton `theta` the lower/upper support
   functional regularisations are not identified here (open).
7. **Overall.**  No declared candidate produces a new universal spectral
   point or separates any declared pair; the only genuinely new candidate is
   `F~_theta` itself, whose multiplicativity/additivity is OPEN-1.

---

## 10. Theorem 10 — exact declared-pair evaluation summary and `k=4` data

**Declared pairs (all six).**  None of the functionals in the sandwich
`F_theta <= F~_theta <= F^theta` separates any of the six pairs.  Exact
uniform-theta values:

```
Delta_4/M_2:       64^{1/3} = 4                      (all-cuts-flat)
OA pair:           2^{20/7}                           (all-cuts-flat)
T1_m1/T2_m1:       2^{16/7}                           (all-cuts-flat)
T1_m2/T2_m2:       2^{40/15} = 2^{8/3}                (all-cuts-flat)
Twisted Z2xZ2:     2^{18/7}                           (all-cuts-flat)
D4/Q8:             5242880^{1/7} > 2^{18/7}           (mask 5 non-flat; LU)
```

**Exact catalogue profiles built in this lane** (all verified by exact
integer rank and flatness identities):

| tensor | k | dims | masks | ranks | flat masks |
|---|---|---|---|---|---|
| `tx` | 3 | `(2,2,2)` | 1,3,5 | `[1,2,2]` | all |
| `ty` | 3 | `(2,2,2)` | 1,3,5 | `[2,2,1]` | all |
| `tz` | 3 | `(2,2,2)` | 1,3,5 | `[2,1,2]` | all |
| `w3` | 3 | `(2,2,2)` | 1,3,5 | `[2,2,2]` | none |
| `m2 = <2,2,2>` | 3 | `(4,4,4)` | 1,3,5 | `[4,4,4]` | all |
| `a1` | 3 | `(2,4,4)` | 1,3,5 | `[1,4,4]` | all |
| `a2` | 3 | `(4,4,2)` | 1,3,5 | `[4,1,4]` | all |
| `a1 (+) a2` | 3 | `(6,8,6)` | 1,3,5 | `[5,5,8]` | non-flat |
| `profile_322` | 3 | `(3,2,2)` | 1,3,5 | `[3,2,2]` | none |
| `profile_233_flat` | 3 | `(2,3,3)` | 1,3,5 | `[2,3,3]` | all |
| `S_{1/5}` | 4 | `(2,2,2,2)` | 1,3,5,7,9,11,13 | `[2,4,2,2,4,2,2]` | 1,7,11,13 |
| `Q_{12/13}` | 4 | `(2,2,2,2)` | 1,3,5,7,9,11,13 | `[2,4,4,2,4,2,2]` | 1,7,11,13 |
| `W_4` | 4 | `(2,2,2,2)` | 1,3,5,7,9,11,13 | `[2,2,2,2,2,2,2]` | 3,5,9 |

(`S_{1/5}` is also non-flat at mask 9 and `Q_{12/13}` at masks 5,9; mask 3 is
`AB|CD`.  `W_4`'s flat masks are the three non-singleton cuts.)

---

## 11. Exact cyclotomic field certificates

- Over `Q(sqrt(2), i)` (basis `{1, sqrt(2), i, i*sqrt(2)}`), the Hadamard
  matrix `H_2 = (1/sqrt(2)) [[1,1],[1,-1]]` satisfies `H_2^dagger H_2 = I_2`
  exactly (`core.is_unitary_qsqrt2i`).
- Over `Q(i)`, the normalised `4 x 4` DFT matrix with entries `i^{jk}/2` and
  the `2 x 2` SWAP matrix satisfy `U^dagger U = I` exactly
  (`core.is_unitary_qi`).
- Complex conjugation `T -> conj(T)` preserves every flattening Gram matrix up
  to conjugation (`M M^dagger -> conj(M M^dagger)`), hence preserves all cut
  ranks, all reduced density spectra and `B(T)`.
- The full `8 x 8` `Q(sqrt(2), i)` unitary mapping `T_D4` to `T_Q8` is the
  committed Wave-4 result R17SPEC3-08 (read as committed data).

---

## 12. Open ledger

1. **OPEN-1.** Multiplicativity and additivity of `F~_theta` for `k >= 4` and
   laminar non-singleton `theta` (equivalently: is `F~_theta` a universal
   spectral point outside `T_lq`?).  All other axioms hold; `k=3` is positive;
   strict finite-power gaps hold on `S_{1/5}` and `Q_{12/13}`.
2. **OPEN-2.** Strictness of `F_theta(T) < F~_theta(T) < F^theta(T)` at
   `S_{1/5}` and `Q_{12/13}`.  For `Q_{12/13}` we have the exact
   `F_theta(Q) = 13*2^{-24/13} < 4 = F^theta(Q)`; `F_theta(S) < 4` follows from
   BCFLN Proposition 3.8.  The middle strictness is not decided.
3. **OPEN-3.** Whether `lim_n E_{delta_{AB|CD}}(T^{x n})/n = 2` or `< 2` on
   `T = S_{1/5}` (and `Q_{12/13}`).  Flat marginals are unreachable at every
   finite `n` (Theorem 4) and the determinant-bound slack is
   super-exponentially small.
4. **OPEN-4.** `omega > 2` (equivalently a universal spectral separator of
   `Delta_4 = <4>_3` and `M_2 = <2,2,2>`).  All `F~_theta`/`F^theta`/rank-only
   points are blind on this pair; `2 <= omega <= 9/4`.
5. **OPEN-5.** `R~(U_3) > 3` (equivalently a separator of `Y_3` and `U_3`);
   `omega > 2` is sufficient (AL26 Theorem 1.2), converse open.
6. **OPEN-6.** Existence of an explicit universal spectral point outside the
   QG4/VZ26 families.
7. **OPEN-7.** Whether `F~_theta = F^theta` outside `T_lq` (equality holds on
   `T_lq`), and the value of `F~_theta` at non-`T_lq` tensors.
8. **OPEN-8.** Spectral separability of the twisted `Z2 x Z2` and `OA/AME(4,4)`
   pairs.
9. **OPEN-9.** Crossing (non-laminar) `theta`: no upper sandwich; whether
   `R_theta` is multiplicative/additive is open (BCFLN Claim D.3 concerns the
   non-normalisation of the upper functional).

---

## 13. Sources with exact versions, URLs, theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996.
   <https://arxiv.org/abs/1709.07851>.  Used: Section 1.1 spectral-point
   axioms; Definition 3.3 (`E^theta`); Theorem 3.19 (lower `E_theta`
   properties); Theorem 3.24 (`E_theta <= E^theta`); Theorem 3.30 and
   Corollary 3.31 (singleton coincidence and universal spectral point);
   Corollary 5.7 (asymptotic slice rank = min over singleton quantum
   functionals); Example 3.18 (`E_theta(<r>_k) = log_2 r`).
2. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026).  <https://arxiv.org/abs/2604.18283>.  Used: Lemma 2.17
   (`E_theta` = maximum over `SL`-orbit closure); Proposition 3.2
   (`E^theta <= M^theta` for laminar `theta`); footnote 10
   (`E_theta <= M^theta` for every `theta`); Theorem 3.1 (`k >= 4`,
   `theta in P_lam^k \ P_s^k`: separation); Corollary 3.5 (uniform one-body
   marginals => `cap(psi)=||psi||`); Proposition 3.8 (`S_p` separation);
   Lemma 3.9 (determinant bound); Corollary 3.10 and Proposition A.1
   (determinant-constrained maximum entropy); Theorem 3.14 (`F_theta` not a
   universal spectral point); Definition 4.1 and Proposition 4.3 (`T_lq` and
   anchored spectral point); Theorem 4.24 (`W_4 in T_lq`); Appendix B
   (`Q_gamma`: `E_AB(Q_gamma)=H_AB(Q_gamma)` for `gamma in [3/4,1]`);
   Claim D.3 (non-laminar upper functionals not normalised on `<2>_4`).
3. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026).  <https://arxiv.org/abs/2611.34664>.
   Used: Section 1 (non-multiplicativity of `R~` and `Q~` via `<2,2,2> =
   <2,1,1> (x) <1,2,1> (x) <1,1,2>`); Definition 2.3 and Theorem 2.4
   (`A`-good weights `F_w`); Theorem 1.1 / 3.1 (path-connectedness and interval
   `[Q~(s), R~(s)]`); Theorem 1.3 / 2.10 (interpolation paths); Theorem 1.9 /
   6.8 (non-crossing upper quantum functionals are spectral points; `F^theta`
   is the largest spectral point dominated by `w_theta`); Proposition 5.1,
   Theorem 5.4, Corollary 6.12.
4. **K. Sakabe, M. L. Dogan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026),
   FOCS 2026.  <https://arxiv.org/abs/2601.21553>.  Used: Theorem 1.1.
5. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026.
   <https://arxiv.org/abs/2604.01386>.  Used: Corollary 8.7 (edge upper
   support functionals are spectral points of 3-tensors over every field),
   cited via VZ26.
6. **J. Alman, B. Li**, *Asymptotic rank speedup theorems, revisited*,
   arXiv:2605.21738 (2026).  Used (as cited in Wave-5 / VZ26): `omega > 2`
   sufficient for `R~(U_3) > 3`.
7. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102-152, <https://doi.org/10.1515/crll.1988.384.102>:
   Proposition 3.3 (extension); Corollaries 6.6-6.8 (log-star-convexity;
   interval `[4, 2^omega]` at `<2,2,2>`).
8. **V. Strassen**, *Gaussian elimination is not optimal*, Numer. Math. 13
   (1969) 354-356, <https://doi.org/10.1007/BF02165411>: `R(<2,2,2>) <= 7`.
9. Committed Wave-4/Wave-5 data read as committed data: `R17SPEC3-07`
   (declared-pair profiles), `R17SPEC3-08` (exact `Q(sqrt(2),i)` unitary
   `T_D4 -> T_Q8`), `R17SPEC3-02` (`Delta_4/M_2` profile),
   `R17EXOT-02` / `R17EXOT-05` (Wave-5 regularised-lower axioms, `S_{1/5}`
   entropy bracket).

---

## 14. Novelty comparison (no priority overclaim)

The quantum functionals, the upper/lower inequalities, `E_theta <= E^theta`,
the `S_p` and `Q_gamma` separations, the determinant bound and Proposition
A.1, `M^theta`, `T_lq`, the non-crossing spectral-point theorem, the weight
regularisation class and the non-multiplicativity of `R~`/`Q~` are external
(CVZ, BCFLN, VZ26, SDW, ALP, Strassen).  This lane adds:

- the explicit regularised-lower axiom package with the power-homogeneity
  lemma and the exact identification of multiplicativity/additivity as the
  only open axioms (Theorem 2), plus the positive `k=3` status (Theorem 1);
- the exact Choi-family diagonal-factorisation rank obstruction at every
  finite tensor power and the entrywise-rank-1 dichotomy (Theorem 4);
- the exact determinant-bound certificates `c_S = 1/625` and `c_Q = 64/13^4`
  and the exact `Q_{12/13}` value `E_{AB|CD} = log_2 13 - 24/13`,
  `F_theta = 13*2^{-24/13} < 4` (Theorems 5-6);
- the all-`n` finite-power strictness identity
  `det(rho_AB(T^{x n})) = c_1^{n 4^{n-1}}` and the explanation that the
  determinant-bound slack cannot decide the limit (Theorem 7);
- the exact candidate no-go certificates (Theorem 8) and the construction-class
  verdict ledger (Theorem 9);
- the exact declared-pair evaluation table and the exact `D4/Q8` comparison
  `5242880 > 2^18` (Theorem 10);
- exact `Q(i)`/`Q(sqrt(2),i)` unitarity certificates and the explicit nine-item
  open ledger (Section 11-12).

---

## 15. Deterministic reproduction and test coverage

`python3 -m experiments.round17_spectral_status.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 of the results and all
owned source files.  `tests/test_round17_spectral_status.py` checks:
schema/prefix/owner/round; claim ledger (9 columns, allowed statuses,
owner/round, id set); no float/RNG/clock/numpy/sibling import; absence of
`Fraction(` leakage into JSON; manifest hashes match committed files;
deterministic rebuild equals committed JSON; and independent recomputation of
the catalogue profiles/flatness/balancedness, the `S_{1/5}` and `Q_{12/13}`
spectra and entropy brackets, the Choi obstruction ranks `(2,4,8)` and
`(1,1,1)`, the determinant-bound values `1/625` and `64/13^4` against
`1/256`, the exact `13^13 < 2^50` inequality, the all-`n` determinant formula
at `n=1,2`, the identity-filter entropy identity for `S^{x 2}`, the candidate
no-go certificates, the exact field unitarity certificates, and the open
ledger.  Bounded exact computations are certificates only and never promote a
finite check to an asymptotic theorem.
