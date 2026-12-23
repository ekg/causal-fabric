# Round-17 Wave-8 lane `ftilde_status`

Owner: `round17-ftilde-status` · round 17 · claim prefix `R17FSTAT-` ·
owned paths `experiments/round17_ftilde_status/` and
`tests/test_round17_ftilde_status.py`.  No sibling-lane import is used.

Commands:

```bash
python3 -m experiments.round17_ftilde_status.run_all
python3 -m pytest -q tests/test_round17_ftilde_status.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction`, symbolic
quadratic data in `Q(sqrt(2)) subset Q(sqrt(2), i)` (the diagonal filter
`diag(1, sqrt(2))` is recorded both symbolically and by its exact rational
squared norm), and symbolic formulas.  No floating point, randomness, clock,
third-party numerical library or sibling-lane import occurs in `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded exact computations certify finite identities and orderings only; they
never promote a finite check to an unbounded or asymptotic theorem.

**Startup web-search verification.**  A `web_search` call was executed before
any lane file was written.  Main response id: **`my0j9t5v114cew`** (provider
`openai`; queries on CVZ quantum functionals and their regularisation, BCFLN
`T_lq`, VZ26 non-crossing quantum functionals, and BV25 operator geometric
means).  Background fetch id `my0j9t5viicnr5`; follow-up search response ids
`my0jbc0iphhgbv` and `my0jh1ifmv4j53`; `fetch_content` ids `my0jacvxj2g0wu`
(BCFLN abstract), `my0jad1gtwn2tj` (VZ26 abstract), `my0jage1lcbtpi` (BCFLN
HTML).  Primary sources and exact theorem numbers are listed in Section 1.
No priority over these sources is claimed.

---

## 0. Short verdict

The multiplicativity/additivity and spectral status of the regularised lower
quantum functional `F~_theta = 2^{R_theta}`, `R_theta(T) = sup_n (1/n)
E_theta(T^{x n})`, for laminar non-singleton `theta` and `k >= 4` is **not
settled in either direction** by this lane.  What the lane establishes is a
new order-theoretic reduction plus exact obstruction certificates that sharply
localise what a future proof or counterexample must do:

1. **Minimal spectral-envelope theorem.**  Let `X_theta := {F in X(T^k) :
   F >= F_theta pointwise}`.  Every such spectral point dominates
   `F~_theta`; `F~_theta` is a spectral point iff this upper cone has a least
   element, which must then be `F~_theta`.  If `F` is spectral with
   `F_theta <= F <= F^theta`, then `F~_theta <= F` and
   `epsilon_theta(T) >= log_2(F^theta(T)/F(T))`.  In particular a strict
   spectral extension `F(T) < F^theta(T)` at some `T` forces strict
   `epsilon_theta(T) > 0` and `F~(T) < F^theta(T)`.
2. **Localisation.**  `F~_theta = F_theta = F^theta` on the robust
   sub-semiring `T_lq^k`, which is closed under `(x)` and `(+)`.  Therefore
   **every counterexample to multiplicativity or additivity must have at
   least one input outside `T_lq^k`**.  All six declared balanced matched-`B`
   pairs remain blind conditionally: if `F~` is spectral, it still takes
   equal values on each pair and separates none of them.
3. **Spectrality dichotomy.**  Since VZ26 Theorem 1.9/6.8 proves `F^theta` is
   a universal spectral point and BCFLN Theorem 3.14 proves `F_theta` is not
   spectral for non-singleton laminar `theta`, a spectral `F~_theta` is
   either `F^theta` (no new spectral point) or a genuinely new spectral point
   strictly between the known lower and upper functionals.  In particular the
   BCFLN Section 1.2 existence question for an extension
   `F_theta <= F <= F^theta` now has the trivial witness `F^theta`; the
   substantive residual question is existence of a strict extension or a
   least spectral point above `F_theta`.
4. **Exact tensor and entropy certificates.**  Integer representatives of
   `S_{1/5}` and `Q_{12/13}` are built from scratch; all seven canonical cut
   rank profiles are `[2,4,2,2,4,2,2]` and `[2,4,4,2,4,2,2]`, and every cut
   characteristic polynomial is matched over `Q`.  Exact entropy powers
   `2^{10 H(S)} = 5^{10}/4^3` and `2^{13H(Q)} = 13^{13}/2^{24}` are
   certified; `E_theta(Q_{12/13}) = H = log_2 13 - 24/13` via BCFLN Appendix B
   / Proposition A.1 saturation; `0 < Delta_1(Q) < 1/5` and
   `0 < Delta_1(S) < 3/10`.
5. **Exact single-copy filter improvement for `S_{1/5}`.**  The diagonal local
   filter `diag(1, sqrt(2))` on parties `A,B` (identity on `C,D`) changes the
   mask-3 squared weights from `[1,4,4,1]` to `[1,8,8,4]`, raising entropy
   from `H_S` to `log_2 21 - 8/3 > H_S`.  Combined with the determinant upper
   bound `S_4(1/625) < 2`, this brackets `E_theta(S_{1/5})` in
   `[log_2 21 - 8/3, 2)` (lower endpoint non-strict).
6. **Determinant/Pinsker ladder (`n <= 2`).**  Exact rational ladders certify
   `eps_n = (256 c_1)^{n4^{n-1}} < 1` and positive lower bounds
   `Delta_n >= (1-eps_n)^2/(8*16^n) > 0` for `n=1,2`, with the per-`n` bound
   tending to `0`; no finite determinant certificate can decide
   `F~_theta = F^theta` or the value of `epsilon_theta`.
7. **Axiom-package no-go sharpened.**  The exact toy semiring `N[s,t]` with
   `w(s^a t^b) = 2^{a + min(a,b)}` has **power-multiplicative generators**
   (`w(s^n)=w(s)^n`, `w(t^n)=w(t)^n`) yet `F_w(st)=4 != 2 = F_w(s)F_w(t)`
   and `F_w(s+t) >= 45^{1/3} > 3 = F_w(s)+F_w(t)`.  Thus even
   power-multiplicativity at generators plus the whole axiom package cannot
   prove multiplicativity/additivity; tensor-specific structure is essential.

No proof and no exact counterexample to multiplicativity or additivity is
obtained.  Every tensor on which `F~_theta` is exactly computable in this lane
lies in `T_lq` (or is `F^theta`), where both axioms hold.

---

## 1. Sources with exact versions, URLs and theorem numbers

| source | exact version / URL | used statements |
|---|---|---|
| **CVZ** | M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996; <https://arxiv.org/abs/1709.07851> | Definition 3.3 / 3.14 (`E^theta`, laminar supports); Definition 3.16 (`E_theta`); Theorem 3.19 (supermultiplicativity, degeneration monotonicity, flattening-rank bounds); Theorem 3.24 (`E_theta <= E^theta`); Theorem 3.30 / Corollary 3.31 (`k=3` or singleton `theta` equality) |
| **BCFLN** | M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, *On quantum functionals for higher-order tensors*, arXiv:2604.18283v2 (18 Sep 2026); <https://arxiv.org/abs/2604.18283> | Definition 4.1 and Proposition 4.2 (`T_lq` sub-semiring; `F^theta=F_theta` spectral on it); Proposition 4.3 and Theorem 4.6 (Strassen extension; `W_4 in T_lq`); Theorem 3.1 and Theorem 3.14 (upper/lower separation; lower `F_theta` not spectral); Proposition 3.2, Corollary 3.5, Lemma 3.9, Proposition A.1 / Eq (A.2), Appendix B `Q_gamma`; Section 1.2 open question on an extension `F_theta <= F <= F^theta` |
| **VZ26** | J. Zuiddam, *The asymptotic spectrum of tensors is connected*, arXiv:2611.34664v1 (25 Nov 2026); <https://arxiv.org/abs/2611.34664> | Definition 2.1 (`A`-decomposable); Definition 2.2(a) (`A`-good requires multiplicativity `w(ab)=w(a)w(b)`); Definition 2.3 and Theorem 2.4 (`F_w` spectral point); Lemma 2.5(iv) (uses multiplicativity); Theorem 1.9 / Theorem 6.8 (non-crossing upper quantum functionals are spectral points) |
| **SDW26** | R. Sakabe, M. Dogan, M. Walter, *Strassen's support functionals coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026, FOCS 2026); <https://arxiv.org/abs/2601.21553> | Theorem 1.1 / I.1 (singleton support functionals equal quantum functionals) |
| **ALP26** | J. Alman, J. Li, B. Pratt, FOCS 2026; arXiv:2604.01386v2 (27 Sep 2026); <https://arxiv.org/abs/2604.01386> | Proposition 8.15 (`zeta~_theta = zeta^theta` on 3-mode edges); Corollary 8.7, Corollary 8.9 |
| **BV25** | D. Bugar, P. Vrana, *Interpolating between Renyi entanglement entropies for arbitrary bipartitions via operator geometric means*, arXiv:2208.14438; Annales Henri Poincare 26(8) (2025) 2779-2826; <https://arxiv.org/abs/2208.14438> | cited by BCFLN Section 1.2 as a possible technique for spectral extensions; no theorem used as a black box here |
| **STR88** | V. Strassen, *The asymptotic spectrum of tensors*, J. Reine Angew. Math. 384 (1988) 102-152; Proposition 3.3; <https://doi.org/10.1515/crll.1988.384.102> | extension of spectral points from a sub-semiring |
| **STR91** | V. Strassen, *Degeneration and complexity of bilinear maps*, J. Reine Angew. Math. 413 (1991) 127-180; <https://doi.org/10.1515/crll.1991.413.127> | upper/lower support functionals as quoted in ALP26 Section 8.5 |

---

## 2. Definitions and fixed conventions

For a complex `k`-tensor `T` and laminar `theta in P_lam^k`:

* `E_theta(T) = max_{[phi] in cl(GL.T)} H_theta(phi)`, `F_theta = 2^{E_theta}`;
* `E^theta` upper quantum functional, `F^theta = 2^{E^theta}`; `F^theta` is
  a universal spectral point by VZ26 Theorem 1.9/6.8;
* `R_theta(T) = sup_n (1/n) E_theta(T^{x n})`, `F~_theta = 2^{R_theta}`;
* `Delta_n(T) = n E^theta(T) - E_theta(T^{x n})`,
  `epsilon_theta(T) = E^theta(T) - R_theta(T) = inf_n Delta_n(T)/n`;
* `T_theta = {T : F_theta(T) = F^theta(T)}`,
  `T_lq^k = {T : F_theta(T) = F^theta(T) for every laminar theta}`.

Canonical masks for `k=4` are `(1,3,5,7,9,11,13)`; mask 3 is `AB|CD`, mask 5
is `AC|BD`, mask 9 is `AD|BC`.  Exact integer tensor representatives are used
throughout (global nonzero scaling does not change normalized spectra).

---

## 3. Theorem A — minimal spectral-envelope characterisation

**Theorem A.**  Fix laminar non-singleton `theta` and let `X(T^k)` be the set
of universal spectral points.  Put
```
X_theta := { F in X(T^k) : F(T) >= F_theta(T) for all T }.
```
Then:

1. `F~(T) <= F(T)` for every `F in X_theta` and every `T`, hence
   `F~ <= inf_{F in X_theta} F <= F^theta`.
2. `F~_theta` is a universal spectral point **if and only if** there exists a
   spectral point `F* in X_theta` with `F*(T) = F~(T)` for all `T`; in that
   case `F* = F~_theta` is the least element of `X_theta`.
3. If `F in X_theta` and `F <= F^theta`, then for every `T`,
   `F~(T) <= F(T)` and
   `epsilon_theta(T) >= log_2(F^theta(T)/F(T))`.
   In particular, if `F(T) < F^theta(T)` for some `T`, then
   `F~(T) < F^theta(T)` and `epsilon_theta(T) > 0`.
4. If `F~_theta = F^theta`, then `F^theta` is the least element of
   `X_theta`: every spectral point `F` with `F >= F_theta` also satisfies
   `F >= F^theta`.

*Proof.*  (1) For fixed `T`, every `n >= 1` and every `a <= T^{x n}`,
multiplicativity and restriction monotonicity of a spectral point `F` give
`F(T)^n = F(T^{x n}) >= F(a)`.  For `a` arbitrary this gives
`F(T) >= F_theta(T^{x n})^{1/n}` because `F >= F_theta` pointwise.  Taking
the supremum over `n` yields `F(T) >= R_theta(T) = log_2 F~(T)`.
(2) If `F~_theta` is spectral, then `F~_theta in X_theta` (the `n=1` term
gives `F~_theta >= F_theta`) and (1) makes it the least element.  Conversely
if `F* in X_theta` equals `F~_theta`, then `F~_theta = F*` is spectral.
(3) Apply (1) to `F` and use `log_2 F(T) <= log_2 F^theta(T)`:
`epsilon_theta(T) = E^theta(T) - R_theta(T) >= log_2 F^theta(T) -
log_2 F(T)`.
(4) Immediate from (1) and `F~_theta = F^theta`. ∎

**Exact finite checks** (`checks.minimal_spectral_envelope`).  Unit tensors
`<r>_4` for `r=2,3,5` have support `r`, rank profile `[r,r,r,r,r,r,r]`,
are all-cuts-flat, and have `F~_theta = F_theta = F^theta = r` exactly.
The direct sum `<2>_4 (+) <3>_4` has support exactly equal to `<5>_4`;
the product `<2>_4 (x) <3>_4` has 6 support terms, is all-cuts-flat and has
profile `[6^7]`.  These certify exact additivity/multiplicativity equalities
on `T_lq`; they are finite checks, not a proof of the open axioms.

---

## 4. Theorem B — spectrality dichotomy and relation to the literature

**Theorem B.**  Let `k >= 4` and `theta in P_lam^k \ P_s^k`.

1. `F_theta` is not a universal spectral point (BCFLN Theorem 3.14).
2. `F^theta is a universal spectral point` (VZ26 Theorem 1.9/6.8), so
   `X_theta` is nonempty and `F~_theta <= F^theta`.
3. If `F~_theta` is spectral then exactly one of the following holds:
   (a) `F~_theta = F^theta` and no new spectral point arises;
   (b) `F~_theta` is a genuinely new spectral point distinct from both
       `F_theta` and `F^theta`.
4. The BCFLN Section 1.2 question "does there exist `F in X(T^k)` with
   `F_theta <= F <= F^theta` on all tensors?" is answered positively by
   `F = F^theta` once VZ26 Theorem 1.9/6.8 is available.  The residual
   open questions are: does there exist a **strict** spectral extension
   `F != F^theta`, and is the infimum over `X_theta` attained at
   `F~_theta`?

*Proof.*  (1) BCFLN Theorem 3.14 for every `theta in P^k \ P_s^k`, hence
also for every laminar non-singleton `theta`.  (2) VZ26 Theorem 6.8 gives
spectrality of non-crossing upper quantum functionals; the inequality
`F_theta <= F~_theta <= F^theta` is Wave-7 Theorem 1(7).  (3) Case (a) is
immediate; in case (b), if `F~_theta != F_theta` then `F~_theta` cannot equal
`F_theta` because the latter is not spectral, and `F~_theta != F^theta` is the
negation of (a).  (4) `F^theta` itself satisfies `F_theta <= F^theta <=
F^theta`; a strict extension or the least-element property is not provided
by the cited theorems. ∎

**Status.**  Proved conditional on the cited VZ26/BCFLN theorems and the
Wave-7 sandwich.  No proof or disproof of spectrality of `F~_theta` is
claimed.

---

## 5. Exact tensors and entropy certificates

### 5.1 `S_{1/5}`

Integer representative (obtained by multiplying
`S_p = sqrt(p/2)(e1^4+e2^4) + sqrt((1-p)/2)(e1e2e1e2+e2e1e2e1)` by
`sqrt(10)` at `p=1/5`):
```
S = |0000> + |1111> + 2|0101> + 2|1010>,   ||S||^2 = 10.
```
Exact checks:

* canonical rank profile `[2,4,2,2,4,2,2]`, not all-cuts-flat;
* mask-3 (`AB|CD`) characteristic polynomial certified against rational
  spectrum `(2/5, 2/5, 1/10, 1/10)`;
* all seven canonical mask-3-equivalent spectra are certified by exact
  characteristic-polynomial equality over `Q`;
* `2^{10 H(S)} = 5^{10}/4^3` exactly; `17/10 < H(S) < 9/5` certified by
  `2^{17} < 5^{10}/64 < 2^{18}`;
* Choi matrix `M = [[1,2],[2,1]]`, entrywise square `[[1,4],[4,1]]` has
  determinant `1*1 - 4*4 = -15` and rank `2`; `c_1(S) = 1/625 < 1/256`, so
  `S not in T_theta` (theta=delta_AB|CD; robust class {F_theta=F^theta}, BCFLN uses T_lq) and `Delta_1(S) in (0, 3/10)`.

### 5.2 `Q_{12/13}`

Integer Bell-basis representative: with unnormalized Bell vectors
`Phi+ = e0e0 + e1e1`, `Phi- = e0e0 - e1e1`, `Psi+ = e0e1 + e1e0`,
`Psi- = e0e1 - e1e0`,
```
Q_raw = (Psi- x Psi-) + 2(Phi+ x Phi+ + Phi- x Phi- + Psi+ x Psi+).
```
Here the Bell-product coefficients are `1` and `2`; after expanding the
unnormalized Bell vectors into the computational basis, the six support
amplitudes are `(4,4,3,3,1,1)` and `||Q_raw||^2 = 52` (`Q_raw = 2 sqrt(13)
Q_norm`).

Exact checks:

* canonical rank profile `[2,4,4,2,4,2,2]`, not all-cuts-flat;
* mask-3 characteristic polynomial certified against
  `(4/13, 4/13, 4/13, 1/13)`;
* all seven cut spectra certified by exact characteristic-polynomial match;
* `2^{13H(Q)} = 13^{13}/2^{24}` exactly;
* the optimizer product `(4/13)^3 (1/13) = 64/13^4 = c_Q < 1/256` saturates
  BCFLN Proposition A.1/Eq (A.2) at `gamma = 12/13` in Appendix B, so
  `E_theta(Q) = H(Q) = log_2 13 - 24/13` exactly;
* `Delta_1(Q) = 50/13 - log_2 13` with exact comparisons
  `13^13 < 2^50` and `13^65 > 2^237`, so `0 < Delta_1(Q) < 1/5`.

---

## 6. Theorem C — exact diagonal-filter entropy improvement for `S_{1/5}`

Let `theta = delta_{AB|CD}` and apply diagonal local filters with squared
entries `(1,2)` on parties `A` and `B`, and `(1,1)` on `C` and `D`.  The
filter entries are `diag(1, sqrt(2))` in `Q(sqrt(2)) subset Q(sqrt(2), i)`.

The mask-3 diagonal squared weights transform as
```
[1,4,4,1]  ->  [1,8,8,4].
```
Therefore
```
E_theta(S_{1/5}) >= H(1/21, 8/21, 8/21, 4/21) = log_2 21 - 8/3.
```
Exact certificates (`checks.filtered_entropy_certificate`):

* `H_after > H_before` via exact rational entropy powers
  `2^{21 H_after} = 21^{21}/2^{56}` and `2^{10 H_before} = 5^{10}/2^6`;
* `17/10 < log_2 21 - 8/3 < 9/5` via `21^{30} > 2^{131}` and
  `21^{15} < 2^{67}`;
* combined with BCFLN Proposition A.1 (`c_1(S)=1/625 < 1/256`), this gives
  the exact finite bracket
  `log_2 21 - 8/3 <= E_theta(S_{1/5}) <= S_4(1/625) < 2` (lower non-strict).

This does not prove optimality over all complex local GL filters and says
nothing about `R_theta(S_{1/5})`.

---

## 7. Theorem D — deficit criteria and finite determinant ladder

**Theorem D.**  With `Delta_n` and `epsilon_theta` as above:

1. `F~_theta(T) = F_theta(T)` **iff** `Delta_n(T) = n Delta_1(T)` for every
   `n >= 1`.  If `Delta_n(T) < n Delta_1(T)` for some `n`, then
   `F_theta(T) < F~_theta(T)`.
2. `F~_theta` is multiplicative under `(x)` iff `epsilon_theta` is additive
   on products.
3. `F~_theta` is additive under `(+)` iff
   `2^{R_theta(A (+) B)} = 2^{R_theta(A)} + 2^{R_theta(B)}`.
4. The earlier R-additivity formulation is false: for `A=<2>_4`,
   `B=<3>_4`, `F~_theta(A)=2`, `F~_theta(B)=3`,
   `F~_theta(A+B)=5=2+3` (additive), but
   `R_theta(A+B)=log_2 5 != log_2 6 = R_theta(A)+R_theta(B)`.

*Proof.*  (1) `epsilon_theta(T)=inf_n Delta_n(T)/n`; `F~=F_theta` iff
`epsilon_theta=Delta_1` iff `Delta_n/n >= Delta_1` for all `n`; subadditivity
`Delta_n <= n Delta_1` gives equality.  (2)-(3) same F-scale computation as
Wave-7 Theorem 2.  (4) exact unit tensor values. ∎

Exact rational determinant/Pinsker ladder (`n = 1,2`):
```
d_n = 4^n,  c_n = c_1^{n 4^{n-1}},  eps_n = c_n d_n^{d_n}
    = (256 c_1)^{n 4^{n-1}},
g_n = (1 - eps_n)^2 / (8 * 16^n) > 0,
Delta_n(T) >= g_n,  Delta_n(T)/n >= g_n/n.
```
For `S_{1/5}` (`c_1=1/625`), `eps_1=256/625` and
`eps_2=(256/625)^8`; for `Q_{12/13}` (`c_1=64/13^4`),
`eps_1=16384/28561` and `eps_2=(16384/28561)^8`.  Both are `< 1` and both
`g_n > 0`.  Since `g_n/n -> 0` exponentially (`g_n ~ 1/(8·16^n)`; only `eps_n` is double-exponentially small; audit D2), these
finite bounds cannot decide `epsilon_theta>0` or `Delta_n=o(n)`.

---

## 8. Localisation, declared pairs and conditional evaluation

**Theorem E (localisation).**  For `theta in P_lam^k`, `F~_theta =
F_theta = F^theta` on `T_lq^k`, and `T_lq^k` is closed under `(x)` and
`(+)`.  Hence any counterexample to multiplicativity or additivity of
`F~_theta` has at least one input outside `T_lq^k`.

**Conditional declared-pair blindness.**  If `F~_theta` is spectral it is
restriction monotone.  The five all-cuts-flat declared balanced matched-`B`
pairs (`Delta_4/M_2`, `OA+/OA-`, `T1_m1/T2_m1`, `T1_m2/T2_m2`, twisted
`Z_2 x Z_2`) have matched rank profiles and every functional
`F_theta <= F <= F^theta` takes the profile value there, with uniform-theta
values `2^2`, `2^{20/7}`, `2^{16/7}`, `2^{40/15}=2^{8/3}`, `2^{18/7}`.
`D4/Q8` have rank profile `[8,8,20,8,8,8,8]` with product
`5242880 = 20 * 2^18` and are mutually restricting via the committed exact
`Q(sqrt(2),i)` unitary `R17SPEC3-08`; therefore `F~(D4)=F~(Q8)`.  No
declared pair can be separated by `F~`, spectral or not; no new spectral
value is produced on this catalogue.

---

## 9. Theorem F — axiom-package no-go sharpened (exact toy)

In the commutative semiring `N[s,t]` define
`w(s^a t^b) = 2^{a + min(a,b)}` and `v(s^a t^b) = 2^{a+b}`, extended
additively to formal sums.  Then (exact checks with `a,b <= 3` and the
symbolic inequalities):

* `w` is monotone, normalized (`w(m)=m`), supermultiplicative
  (`min` is superadditive) and additive (hence superadditive);
* `v` is monotone, multiplicative, additive and normalized, and `w <= F_w <= v`;
* `w(s^n) = w(s)^n = 2^n` and `w(t^n) = w(t)^n = 1`: both generators are
  **power-multiplicative**;
* `F_w(s)=2`, `F_w(t)=1`, `F_w(st)=4 != 2*1`: `F_w` is **not multiplicative**;
* `w((s+t)^{x 3}) = sum_{k=0}^3 C(3,k) 2^{k+min(k,3-k)} = 45 > 27 = 3^3`,
  so `F_w(s+t) >= 45^{1/3} > 3 = F_w(s)+F_w(t)`; the bound
  `k + min(k,n-k) <= n` gives `w((s+t)^{x n}) <= 4^n` and
  `F_w(s+t) <= 4`: `F_w` is **not additive**.

In the one-generator toy `N[s]`, `w_1(s^n) = 2^{n + floor(n/2)}` satisfies
`w_1(s)=2`, `w_1(s^2)=8`, `w_1(s^3)=16`, and
`w_1(s^n)^{1/n} -> 2^{3/2}`; `F_{w_1}` is linear, hence multiplicative and
additive.

**Consequence.**  No proof from the axiom package (even supplemented by
power-multiplicativity at generators) can decide OPEN-1/OPEN-2.  The
tensor-specific restriction structure `(star)` / `T_theta`-decomposability is
indispensable.

---

## 10. Honest negative findings, open ledger, and what would decide it

### Negative findings

* **No proof** of multiplicativity or additivity of `F~_theta` for `k >= 4`
  laminar non-singleton `theta`.
* **No exact counterexample** to multiplicativity or additivity.  The finite
  exact catalogue (`S_{1/5}`, `Q_{12/13}`, flat/unit tensors) is consistent
  with both outcomes.  Every tensor where our methods compute `F~_theta`
  exactly lies in `T_lq` or is `F^theta`, where both axioms hold.
* The determinant/Prop A.1 method gives only positive lower bounds
  `Delta_n >= g_n` with `g_n -> 0`; no `n`-independent gap is available.
* The abstract `N[s,t]` toy rules out any axiom-only proof, even with
  power-multiplicativity of generators.
* A positive resolution or a strictness result cannot separate any of the six
  declared balanced matched-`B` pairs; any counterexample must lie outside
  `T_lq`.

### Open ledger

1. **OPEN-1** Multiplicativity of `F~_theta` under `(x)` for `k >= 4`,
   non-singleton laminar `theta` (`epsilon_theta` additive on products).
2. **OPEN-2** Additivity of `F~_theta` under `(+)`
   (`2^{R_theta(A(+)B)} = 2^{R_theta(A)} + 2^{R_theta(B)}`).
3. **OPEN-3** Whether `F~_theta = F^theta`, i.e. `Delta_n(T)=o(n)` for all
   `T`.
4. **OPEN-4** Whether `F~_theta` is a universal spectral point, i.e. whether
   the infimum over `X_theta` is attained at `F~_theta` (equivalently least
   spectral point above `F_theta`).
5. **OPEN-5** Exact value of `epsilon_theta(Q_{12/13}) in [0,50/13-log_2 13]`
   and `epsilon_theta(S_{1/5}) in [0,3/10]`.
6. **OPEN-6** Existence of a strict spectral extension
   `F_theta <= F <= F^theta` with `F != F^theta`.
7. **OPEN-7** Whether every spectral point `F >= F_theta` dominates
   `F^theta` (equivalently `F^theta` is least in `X_theta`).

### What would decide it

* **Spectral strict extension.**  Exhibit any spectral `F` with
  `F_theta <= F <= F^theta` and `F(T) < F^theta(T)` at some `T`: by Theorem A
  this forces `F~(T) < F^theta(T)` and `epsilon_theta(T) > 0`.  A method
  candidate cited by BCFLN is the operator-geometric-mean interpolation of
  BV25, but we do not invoke it as a black box.
* **Exact power-additivity.**  Prove `E_theta(T^{x n}) = n E_theta(T)` for all
  `n` at some `T not in T_lq`; then `F~(T) = F_theta(T) < F^theta(T)`,
  deciding OPEN-3/OPEN-5 at the lower endpoint.
* **Uniform asymmetry defect.**  Prove `Delta_n(T) >= c n` for some `c > 0`
  and all `n`; then `epsilon_theta(T) >= c > 0` and `F~(T) < F^theta(T)`.
* **Counterexample to axioms.**  Find `S,T` outside `T_lq` with
  `epsilon_theta(S(x)T) < epsilon_theta(S)+epsilon_theta(T)` or
  `2^{R_theta(A(+)B)} != 2^{R_theta(A)}+2^{R_theta(B)}`, using an exact
  computation of `R_theta` on a non-robust family.
* **Least spectral point.**  Construct the least element of `X_theta`
  directly; if it exists it must equal `F~_theta` and settle spectrality.

---

## 11. Claim mapping and reproducibility

* `claims.tsv`: 12 claims `01`-`12` with prefix `R17FSTAT-` when merged by
  `tools/build_claims.py`.
* `data/results.json`: 8 exact checks (`sources_and_status`,
  `minimal_spectral_envelope`, `exact_tensor_catalog`,
  `filtered_entropy_certificate`, `deficit_bounds_and_criteria`,
  `declared_pairs_and_localization`, `axiom_insufficiency_toy`,
  `open_ledger_and_deciders`), deterministic rerun.
* `manifest.json`: `results_sha256`, `results_bytes`, `source_sha256` over all
  lane sources, test command, parameters/caps and lane/owner/prefix metadata.
* Bounded caps: 6 declared pairs, determinant ladder `n <= 2`, toy grid
  `a,b <= 3`, toy power `n <= 3`.  Finite checks certify finite identities
  only and are never promoted to unbounded or asymptotic statements.
