# Round-18 Wave-14 lane `round18_orbit_separator` — exact orbit-closure / moment-polytope separators and determination (`M(T)` vs `Delta_T`)

Owner: `round18-orbit-separator` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18OSEP-` · directory `experiments/round18_orbit_separator/` ·
test file `tests/test_round18_orbit_separator.py` · base commit `645964e`.

Commands:

```bash
python3 -m experiments.round18_orbit_separator.run_all
python3 -m pytest -q tests/test_round18_orbit_separator.py
```

This lane owns only `experiments/round18_orbit_separator/**` and
`tests/test_round18_orbit_separator.py`.  Committed sibling lanes and root
documents are read at most as committed text; they are never imported, executed
or edited.  All central arithmetic is exact over `fractions.Fraction` (with
Gaussian-rational pairs for two cubic factorisation certificates); there is
**no floating point, no randomness, no wall clock, no third-party library and
no sibling-lane import** in `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `cited_data.py`, `data/results.json` or `manifest.json`.
Bounded computations carry declared caps and certify finite facts only.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response ids `my11fwoj3skbll` (six queries: the
moment polytope of matrix multiplication, Kronecker/unit-tensor polytope
equalities, the WDGC13 W-class inequality, CVZ Theorem 3.30, SDW26, BCFLN26)
and `my11fwr6cvbals` (six queries: CVZ universal points, SDW26 support
functionals, BCFLN26 upper/lower quantum functionals).  `fetch_content`
response ids `my11fzh5yidlab` (four arXiv abstracts: 2503.22633, 2510.08336,
1208.0365, 1709.07851), `my11g5di8h2qwm` (full text of `arXiv:2510.08336v1`,
69 pages, retrieved slice by slice including Tables A.1, B.1, C.2, C.4,
Sections 2.2–2.5, 5.1–5.4, 6.4, 6.5) and `my11hnmggrgo3g` (the accompanying
public dataset repository `qi-rub/tensor_moment_polytopes`, commit
`3de02e880e9eab442a3bdd23914758a2e6dc3b12`).  Exact versions, URLs, DOIs,
theorem labels, file SHA-256 digests and the transcription generator are in
`data/results.json["primary_sources"]`, `cited_data.py` and
`extract_cited_data.py`.  No priority or novelty over the cited authors or
committed sibling lanes is claimed.  **No unproved `omega > 2` claim is made
anywhere.**

Status labels: **proved** (exact argument/certificate in this lane),
**conditional** (an explicit cited external theorem/data set is a premiss),
**independently reproduced** (recomputed exactly in-lane, agreeing with a
committed sibling value), **open**, **negative**.

---

## 0. Short answer

The lane question is: *which of the declared matched pairs can be separated
(resp. proved equal) by exact orbit-suprema / moment-polytope functionals, and
what is the exact status of `M(T)` versus `Delta_T`?*  Headline results:

1. **Exact 1PS limit oracle (OS-1, proved).**  For a rational tensor `T`, a
   rational invertible pre-filter `S = (x)_i S_i` and integer exponent vectors
   `a = (a_i)`, the normalised Gram spectra of the *top-weight sub-tensor*
   `top_weight_tensor((x)_i S_i T, a)` are an exact certified point of
   `M(T)` (and its singleton part of `Delta_T`).  Implementation in
   `core.limit_profile`; validated on hand-checkable instances (C02).
2. **Determination of the declared 3x3x3 moment polytopes (OS-3,
   conditional).**  With the primary machine-readable vertex data of
   `arXiv:2510.08336v1` (Tables A.1/B.1 and the repository) and the cited
   Nurmiev classification (Theorem 5.7, Theorem 5.13, Corollary 5.20,
   Theorem 5.22, Prop 5.6) plus the standard Kempf–Ness equivalence
   "`SL`-semistable ⇔ uniform point `(1/3,...)` ∈ `Delta_T`":
   ```
   Delta(Y_3) = Delta(Delta_3) = Delta(S_prime) = Delta(U_3_cw2)
              = Kronecker_3x3x3 (33 vertices),
   Delta(T_sk) = Delta(D)                                     (21 vertices),
   ```
   where `T_sk = D = e_0 ∧ e_1 ∧ e_2` holds as an **exact tensor identity**.
   Because for `n = 3` the profile map `pi` is a bijection, this settles the
   `n = 3` pairs:
   * **`M(Y_3) = M(U_3_cw2)` — equality** (not a separation), and likewise
     `M(Y_3) = M(S_prime)`, `M(Y_3) = M(Delta_3)`;
   * **`M(T_sk) ≠ M(S_prime)` — strict separation** (a new determination
     result on a declared matched all-cuts-flat pair).
3. **Explicit rational support-functional separator `T_sk / S_prime` (OS-4,
   conditional on OS-3).**  With
   `w = (-1,-1,1,-1,-1,1,1,-1,-1)`:
   ```
   Lambda_w(T_sk)    = -1,      Lambda_w(S_prime) = 1/3,   gap = 4/3,
   ```
   certified by exact maximisation over the two cited vertex lists (C08), plus
   an explicit point of `Delta(S_prime)` outside `Delta(D)` (exact LP
   infeasibility certificate).  `Lambda_w` is an orbit-supremum and
   `M`-determined.  It is **not** claimed to be a universal spectral point.
4. **Explicit rational separator `Delta_4 / M_2` in `C^4 (x) C^4 (x) C^4`
   (OS-5, conditional).**  The inequality
   `h = (-1,0,0,-1 | 0,0,1,1 | 1,1,0,0)` of the source (Section 6.4) holds on
   `Delta(M_2)` (min over the 181 cited `M_2` vertices is `0`) and fails on the
   Kronecker polytope (min `-1/6`); `w = -h` gives
   `Lambda_w(Delta_4) = 1/6`, `Lambda_w(M_2) = 0`.  Exact LP certificates show
   `p_4` and the source's `p_paper` are vertices of the cited Kronecker
   polytope and are not in `Delta(M_2)`.  This converts the sibling's
   *non-constructive* rational separator into an explicit rational hyperplane
   (still conditional on the cited 4x4x4 vertex data, which the source labels
   "with high probability").
5. **Corrected two-qubit polytopes (OS-2, proved, conditional on the cited
   data).**  Primary data give `Kronecker_2x2x2` = **5 vertices** (`Delta(U_2)`
   = `Delta(GHZ_3)`) and `Delta(W_3)` = **4 vertices**; the descriptions in
   committed sibling text ("cube `[1/2,1]^3` with 8 vertices" and "upper
   pyramid `{sum >= 2}` with 7 vertices") are **imprecise**: the cube contains
   the physically impossible point `(1,1,1/2)` and the pyramid contains
   `(1,3/4,1/2)`.  The sibling separator values `-3/2` (GHZ class) and `-2`
   (W class) for `w = (-1,-1,-1)` are nevertheless correct, because the
   extreme values of that functional coincide (C12 lexicographic/2x2x2 audit).
6. **Slice invariants are not spectral points (OS-6, proved).**  The party-0
   slice invariant `maxrank(W)` is `GL`-invariant, normalised
   (`maxrank(W(<n>_3)) = n`), restriction-monotone and direct-sum additive but
   **fails tensor multiplicativity**: `T = |000>+|101>` and `S = |000>+|110>`
   have `maxrank = 1` each while `maxrank(W(T (x) S)) = 2` (exact element
   attaining rank 2, exact support upper bound 2).  Hence it is not a
   universal spectral point in the CVZ sense.  Its values on the declared
   3x3x3 tensors are `2` (`T_sk`) and `3` (`S_prime`, `U_3_cw2`, `Y_3`,
   `D+e111`, `D+W`), so it is *coarser* than the `M`-region separation.
7. **Honest negatives (OS-7).**  No determination is obtained for the
   four-party pairs `T_trivial/T_pauli`, `OA_plus/OA_minus`, `m0/m1` (no cited
   classification of 4-party 4-dimensional moment polytopes exists); only exact
   1PS limit catalogues are recorded.  The diagonal (torus) catalogues coincide
   for `T_trivial/T_pauli` and `OA_plus/OA_minus` (0 symmetric difference) and
   differ for `m0/m1` (418 points), consistent with committed sibling results;
   adding the Hadamard pre-filter splits the `T_trivial/T_pauli` catalogue by 9
   points (evidence, **not** a proof of `Delta`-inequality).  No new universal
   spectral point and no spectral-point separator of any declared pair is
   constructed; `omega > 2` remains open and is not claimed.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and
`sections.DEFINITIONS`.

| item | declaration |
|---|---|
| parties / masks | `[n] = {0,...,n-1}`; canonical masks contain party 0 (`n=2: (1,)`, `n=3: (1,3,5)`, `n=4: (1,3,5,7,9,11,13)`) |
| reduced state / Gram | `rho_A(T) = Tr_{A^c}|T><T|/<T,T>`; exact Gram on the smaller side; singleton Gram `G_i[a][b] = sum_rest T[a,rest] T[b,rest]` |
| profile `B(T)` | sorted non-increasing eigenvalue tuple at each canonical cut |
| `M(T)` | `closure{ B((A_1 (x) ... (x) A_n)T) : A_i ∈ GL(V_i) }`, compact, local-`GL`-invariant |
| `Delta_T` | moment polytope `closure{(spec rho_1(gT),...,spec rho_n(gT))}`, equal to `pi(M(T))`; for `n=3`, `pi` is a bijection so `M(T) = Delta_T` |
| 1PS limit oracle | top-weight sub-tensor of `(x)_i S_i T` for rational `S` and integer exponents `a` (Theorem OS-1) |
| support functional | `Lambda_w(T) = sup_{sigma ∈ Delta_T} <w,sigma>`, rational `w`; equals the orbit-supremum `sup_{mu ∈ M(T)} <w, pi(mu)>` |
| universal spectral point | CVZ17 §1.1 axioms (S1)–(S4) |
| det-cubic invariant | `F_T(x) = det(sum_a x_a M_a)` for dims `(3,3,3)`; `F_{T'}(x) = det(A_1) det(A_2) F_T(A_0^T x)` under `T ↦ (A_0 (x) A_1 (x) A_2)T` |
| fields | `int`, `fractions.Fraction`, Gaussian-rational pairs `Q(i)` (cubic factorisation certificates only) |
| caps | support ≤ 256; Gram side ≤ 16; charpoly side ≤ 16; 1PS exponent grids ≤ `8^3` (3-party) and `5^4` (4-party); pre-filter families ≤ 9 matrices; simplex pivot cap 4000; cited vertex lists ≤ 330 vertices |

---

## 2. Theorem OS-1 — exact 1PS limit lemma (`proved`)

**Statement.**  Let `T ∈ V_1 ⊗ ... ⊗ V_n` have rational coefficients, let
`S = (x)_i S_i` with `S_i ∈ GL(V_i)` rational, and let `a_i ∈ Z^{dim V_i}`.
Write `w(u) = sum_i a_i[u_i]`, `W = max{w(u) : u ∈ supp T}` and let
`T_top(S,a) = sum_{u : w(u) = W} S_u` be the corresponding top-weight
sub-tensor (support restricted, coefficients unchanged).  Then

1. `T_top(S,a) ∈ closure(GL · T)` (it is the limit `lim_{t→∞} t^{-W}
   (x)_i (S_i diag(t^{a_i})) T` up to the global scalar);
2. hence for every party `i` (and every canonical cut) the normalised spectrum
   of the singleton (cut) Gram of `T_top(S,a)` is a point of `M(T)`, and the
   tuple of singleton spectra is a point of `Delta_T`;
3. all computations are exact rational: the Gram entries of `T_top` are exact
   `Fraction`s, and the spectrum is computed exactly when it is rational
   (diagonal, rank-one, flat/projection, or via the exact rational roots of the
   Faddeev–LeVerrier characteristic polynomial).

*Proof.*  `(x)_i (S_i diag(t^{a_i})) T = sum_u c_u(S) t^{w(u)} |u>` with
rational, `t`-independent coefficients `c_u(S)`; dividing by `t^W` and letting
`t → ∞` leaves exactly the terms with `w(u) = W`.  The map
`t ↦ B((x)_i S_i diag(t^{a_i}) T)` is a rational curve in the compact space
`M(T)` (each of its values lies in `M(T)` since the filters are invertible for
`t ≠ 0`), hence its limit lies in `M(T)`.  Perturbing `S` by a scalar multiple
of the identity removes any degeneracy of the limit (the limit exists already
because the leading coefficient matrix has positive trace unless `T_top = 0`,
which cannot happen).  Part 3 is the exact arithmetic of `core.py`.  ∎

*Honest scope.*  The lemma produces **points** of `M(T)`; it does not
enumerate all boundary points, and a finite catalogue of such points can never
prove a `Delta`-inequality (cf. OPEN-OSEP-1..3).

*Exact check (`C02`).*  `GHZ_3` with `a_0=(2,0)`: `(1,0)^3`;
`GHZ_3` at identity: `(1/2,1/2)^3`; `W_3` with `a=((3,0),(0,3),(0,3))`:
`(1,0)^3`; `Y_3` at identity: `(1/3,1/3,1/3)^3`; rank upper semicontinuity
checked on 8 tensors (all limit ranks ≤ original singleton ranks); uniform
coordinate multiplicities verified for `Y_3, T_sk, S_prime, U_3_cw2`.

---

## 3. Theorem OS-2 — corrected two-qubit polytopes and the `D_2/W_3`
   separation (`proved`, conditional on cited data)

Primary vertex data (repository commit `3de02e8`, file
`data/tensors/polytopes_2x2x2.sage`; the rows carry a redundant trailing zero
coordinate which is dropped — recorded in `C03`):

* `Kronecker_2x2x2` (`= Delta(U_2) = Delta(GHZ_3)`): **5 vertices**
  `(1/2,1/2^3)`, `(1/2,1/2 | 1/2,1/2 | 1,0)`, `(1,0 | 1/2,1/2 | 1/2,1/2)`,
  `(1,0 | 1,0 | 1/2,1/2)`, `(1,0)^3`; in largest-eigenvalue coordinates these
  are `(1/2,1/2,1/2)`, `(1/2,1/2,1)`, `(1,1/2,1/2)`, `(1/2,1,1/2)`, `(1,1,1)`.
  The point `(1,1,1/2)` (a cube vertex) is **not** in it.
* `Delta(W_3)`: **4 vertices** `(1,0)^3`, `(1/2,1/2 | 1,0 | 1/2,1/2)`,
  `(1,0 | 1/2,1/2 | 1/2,1/2)`, `(1/2,1/2 | 1/2,1/2 | 1,0)`.

*Correction.*  Committed sibling text describes the three-qubit "GHZ class
polytope" as the full cube `[1/2,1]^3` (8 vertices) and the "W class polytope"
as the upper pyramid `{lambda ∈ [1/2,1]^3 : lambda_1+lambda_2+lambda_3 >= 2}`
(7 vertices).  Both descriptions are strictly too large: `(1,1,1/2)` cannot be
a triple of one-qubit marginal spectra of a pure three-qubit state (two pure
marginals force a product state), and `(1,3/4,1/2)` likewise.  The exact
regions are the 5- and 4-vertex polytopes above.

*Separator values (reproduced).*  With `w = (-1,0 | -1,0 | -1,0)` (i.e.
`-(lambda_A+lambda_B+lambda_C)`),
`Lambda_w(D_2) = -3/2` (attained at the flat point, `min sum = 3/2`) and
`Lambda_w(W_3) = -2` (attained at the three base vertices, `min sum = 2`);
gap `1/2 > 0`.  `D_2` has squared weights `(1,2)` and is `GL`-equivalent to
`GHZ_3` by the diagonal scaling `(diag(1, 2^{1/6}))^{x3}`, so
`Delta(D_2) = Delta(GHZ_3) = Kronecker_2x2x2` exactly.

---

## 4. Theorem OS-3 — determination of the declared 3x3x3 moment polytopes
   (`conditional`, exact in-lane certificates)

**Inputs (cited).**  `arXiv:2510.08336v1`: Theorem 5.7 (Nurmiev classification:
`C^3 ⊗ C^3 ⊗ C^3` is the disjoint union of families `F_1,...,F_5`),
Proposition 5.6 (`F_5` = `SL`-unstable tensors), Theorem 5.13 (families 1,2,3
have the Kronecker polytope), Corollary 5.20 (`Delta(U_3)` = Kronecker),
Theorem 5.22 and (5.7) (`Delta(D) ⊊ Delta(D+e_111) ⊊ Delta(D+W) ⊊ Kronecker`,
`Delta(D+T_u)` = Kronecker otherwise), plus the machine-readable vertex lists
of all 29 distinct 3x3x3 moment polytopes (28 nonempty + empty), and the
standard Kempf–Ness equivalence `SL`-semistable ⟺ uniform point ∈ `Delta_T`.

**In-lane exact certificates.**

1. **Uniform membership.**  The identity-filter profile of `Y_3`, `T_sk`,
   `S_prime`, `U_3_cw2` equals `(1/3,1/3,1/3)^3` exactly (`C02`, `C07`), so
   the uniform point `u = (1/3,...,1/3)` lies in each `Delta_T`.
2. **Uniform point classification of the cited polytopes (`C05`).**  Exact
   membership of `u` across all 30 cited names (29 distinct polytopes): `u` is
   a **vertex** of exactly the four distinct polytopes `Kronecker_3x3x3`
   (`= family4:other`), `family4:D`, `family4:D + 111`, `family4:D + W`, and
   is excluded from all 25 others (11 by exact LP infeasibility certificates,
   13 by coordinate bounds, 1 empty polytope).  Hence, given the cited
   completeness of the list, `Delta_T` for every tensor `T` with `u ∈ Delta_T`
   is one of those four.
3. **Inclusion chain (`C04`).**  Exact LP verification that all 21/30/54
   vertices of `D`, `D+e111`, `D+W` lie in the next polytope, with explicit
   strict witnesses (e.g. `(1/3,1/3,1/3|1/3,1/3,1/3|1,0,0) ∈ D+e111 \ D`),
   independently reproducing (5.7).
4. **Det-cubic exclusion (`C06`).**  For `dims = (3,3,3)` the ternary cubic
   `F_T(x) = det(sum_a x_a M_a)` satisfies
   `F_{(A_0 (x) A_1 (x) A_2)T}(x) = det(A_1) det(A_2) F_T(A_0^T x)` (verified
   exactly on a concrete invertible rational triple, `det = 1·3·2`), so its
   projective equivalence class is a `GL(C)`-invariant.  Exact expansions:
   ```
   F_{T_sk} = 0,                      F_{D+e111} = x_0^3,
   F_{D+W}  = 3 x_0^2 x_1,            F_{S_prime} = x_1 (x_0^2 + x_2^2),
   F_{U_3_cw2} = -x_0 (x_1^2 + x_2^2), F_{Y_3} = x_0 x_1 x_2.
   ```
   Over `Q(i)`: `x_1(x_0^2+x_2^2) = x_1(x_0+i x_2)(x_0-i x_2)` and
   `-x_0(x_1^2+x_2^2) = -x_0(x_1+i x_2)(x_1-i x_2)` are products of **three
   distinct** linear forms (squarefree), while `x_0^3` and `3x_0^2 x_1` are
   **not** squarefree and `F_{T_sk} = 0`.  Squarefreeness up to scalar and
   invertible variable changes is a projective invariant, so
   `Delta(S_prime)`, `Delta(U_3_cw2)` are neither `Delta(D)`, `Delta(D+e111)`
   nor `Delta(D+W)` (each of those three polytopes corresponds to a single
   `GL`-orbit of family 4, by Theorem 5.22).
5. **Conclusion.**  `Delta(S_prime) = Delta(U_3_cw2) = Delta(Y_3) =
   Delta(Delta_3) = Kronecker_3x3x3`, and `Delta(T_sk) = Delta(D)` (the
   21-vertex cited `D` polytope).  `T_sk = e_0∧e_1∧e_2 = D` as an exact
   tensor identity (support and coefficients agree).

*Consequences for `M`.*  For `n = 3`, `M(T) = Delta_T` as sets (the canonical
cuts are exactly the three singletons).  Hence

```
M(Y_3) = M(U_3_cw2) = M(S_prime) = M(Delta_3) = M('Kronecker'),
M(T_sk) ≠ M(S_prime),
```

i.e. **`M(Y_3) = M(U_3_cw2)` is an equality theorem** (closing the `n = 3`
version of sibling OPEN-M3 / OPEN-M7 / OPEN-SSP2-4), and the matched flat pair
`T_sk / S_prime` is **strictly separated** at the `M`-region level.

*Independently reproduced limit-point evidence (`C07`).*  The bounded 1PS
catalogues give 6 rational limit points for `Y_3`/`Delta_3`, 12 for `T_sk`,
49 for `S_prime` and 44 for `U_3_cw2`; intersecting the cited polytopes that contain all of them
leaves `{Kronecker, D, D+111, D+W}` (plus the `family4:other` alias), which is
consistent with, but weaker than, the argument above.

*Honest limit.*  This result is **conditional** on the cited Nurmiev
classification and the cited polytope computation (both external), and on the
Kempf–Ness equivalence.  It does not construct a universal spectral point.

---

## 5. Theorem OS-4 — explicit rational support-functional separator
   `T_sk / S_prime` (`proved` given OS-3)

With `w = (-1,-1,1 | -1,-1,1 | 1,-1,-1)`:

```
Lambda_w(T_sk)    = max_{v ∈ cited D}        <w,v> = -1,
Lambda_w(S_prime) = max_{v ∈ cited Kronecker} <w,v> =  1/3,
gap = 4/3 > 0.
```

`w` is the lexicographically first maximal-gap functional in `{-1,0,1}^9`
(6300 functionals separate the two polytopes; maximal gap `4/3`).  An explicit
witness point of `Delta(S_prime) \ Delta(D)` is
`(1/3,1/3,1/3 | 1/3,1/3,1/3 | 2/3,1/3,0)`, obtained as a 1PS limit of
`S_prime` and certified outside the cited `D` polytope by exact LP
infeasibility (`C08`).  `Lambda_w` is an orbit-supremum and `M`-determined;
it is **not** claimed to satisfy the CVZ multiplicativity/additivity axioms,
so it is not claimed to be a universal spectral point.

---

## 6. Theorem OS-5 — explicit rational separator `Delta_4 / M_2` (3-party
   `4x4x4`) (`conditional` on cited vertex data)

The source's inequality `h = (-1,0,0,-1 | 0,0,1,1 | 1,1,0,0)` (Section 6.4)
satisfies exactly

```
min_{v ∈ cited M_2}       <h,v> = 0,    max = 1      (h holds on Delta(M_2)),
min_{v ∈ cited Kronecker} <h,v> = -1/6, max = 7/6    (h fails on Kronecker),
```

reproducing the source's claim with exact rational arithmetic.  Hence
`w = -h = (1,0,0,1 | 0,0,-1,-1 | -1,-1,0,0)` gives

```
Lambda_w(Delta_4) = Lambda_w(Kronecker_4x4x4) = 1/6,   Lambda_w(M_2) = 0,
```

using `Delta(Delta_4) = Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)` (cited,
`arXiv:2503.22633v1` §1 remark and `arXiv:2510.08336v1` Proposition 2.14).
Exact LP certificates (`C09`):

* `p_4 = (1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4)`: a **vertex** of
  the cited Kronecker polytope, **not** in `Delta(M_2)` (`lp_infeasible`),
  `<h,p_4> = 1/3`;
* `p_paper = (1/2,1/6,1/6,1/6 | 1/2,1/2,0,0 | 1/4,1/4,1/4,1/4)`: a vertex of
  the cited Kronecker polytope, not in `Delta(M_2)`, `<h,p_paper> = -1/6 < 0`;
* both `p_4` and `p_paper` are also vertices of the cited
  `polytope_polynomial_mult` (`P_4`), consistent with the cited proof route
  through polynomial multiplication tensors.

*Honest limit.*  The 4x4x4 vertex data are stated in the source to be computed
"with high probability" (Remark 6.8); the lane certifies the arithmetic
consequences exactly but cannot certify the vertex lists themselves.  The
result is therefore the same kind of conditional statement as cited
`arXiv:2503.22633v1` Theorem 1.4, with the improvement that the separator is
an **explicit rational** functional.  No `omega > 2` claim is made.

---

## 7. Theorem OS-6 — slice invariants are not universal spectral points

`maxrank(W)` for the party-0 slice space `W(T) = span{M_a}`:

| tensor | `dim W` | `maxrank(W)` | exact upper-bound argument |
|---|---|---|---|
| `T_sk = D` | 3 | **2** | `F_T ≡ 0` ⇒ `det M = 0` for all `M ∈ W` |
| `S_prime`, `U_3_cw2`, `Y_3`, `D+e111`, `D+W` | 3 | **3** | rank ≤ `min(d_1,d_2) = 3` |

Axiom audit (C11):

* **(S1) normalised**: `maxrank(W(<2>_3)) = 2`, `maxrank(W(<3>_3)) = 3`. ✓
* **(S2) restriction-monotone** (proved): for `S = (A_0 (x) A_1 (x) A_2)T` the
  slices of `S` are `A_1 M A_2^T`-images of `W(T)`, whose ranks are at most
  `rank M ≤ maxrank(W(T))`; hence `maxrank(W(S)) ≤ maxrank(W(T))`. ✓
* **(S4) direct-sum additive**: verified exactly on a block-diagonal direct
  sum (`2 + 2 = 4`). ✓
* **(S3) tensor-multiplicative**: **fails**.  `T = |000>+|101>` (`W(T) =
  span{E_00,E_01}`: one nonzero row ⇒ `maxrank = 1`) and `S = |000>+|110>`
  (`W(S) = span{E_00,E_10}`: one nonzero column ⇒ `maxrank = 1`), yet
  `W(T (x) S)` contains the element `E_00 (x) F_00 + E_01 (x) F_10` of **rank
  2** (entries `(0,0)` and `(1,2)`), and every element has rank ≤ 2 because
  all support entries lie in rows `{0,1}` and columns `{0,2}`.  Hence
  `maxrank(W(T (x) S)) = 2 ≠ 1·1`. ✗

Therefore `maxrank(W)` is not a universal spectral point (CVZ axiom S3), and
on the declared pair it is *coarser* than the `M`-region separation of OS-3/4:
it separates only `T_sk` from the other 3x3x3 tensors (`2` vs `3`) and is
blind inside `{S_prime, U_3_cw2, Y_3, ...}`.  The committed sibling dual-slice
`maxrank(W^perp)` values for `m0/m1` (`3` vs `2`, SSP2-7) are recorded as
sibling text only and are not recomputed here.

---

## 8. Four-party pairs: exact limit catalogues and honest negatives

Declared families: diagonal pre-filters `{I, diag(1,2,3,5), diag(5,3,2,1),
diag(1,-1,1,-1)}` × exponent grid of size 5 per party, plus a Hadamard
pre-filter with a 3-element exponent grid (`C10`).

| tensor | diagonal limit points | total (with Hadamard) |
|---|---|---|
| `T_trivial` | 128 | 131 |
| `T_pauli` | 128 | 140 |
| `T_alternating` | 128 | 134 |
| `OA_plus` | 218 | 219 |
| `OA_minus` | 218 | 218 |
| `m0` | 243 | 249 |
| `m1` | 281 | 289 |

Pair comparisons (symmetric difference of the exact rational moment-point
sets):

| pair | diagonal sets | full sets |
|---|---|---|
| `T_trivial / T_pauli` | equal (0) | differ (9) |
| `T_trivial / T_alternating` | equal (0) | differ (5) |
| `OA_plus / OA_minus` | equal (0) | differ (1) |
| `m0 / m1` | differ (418) | differ (428) |

*Honest reading.*  Equal diagonal catalogues are consistent with the committed
sibling torus phase-blindness theorem; the non-empty symmetric differences
under a non-diagonal (Hadamard) pre-filter show that the two orbit-supremum
regions are *not proved equal* by this enumeration, but **do not prove**
`Delta(M_0) ≠ Delta(M_1)` (or `Delta(T_trivial) ≠ Delta(T_pauli)`): a missing
point in the other catalogue may simply be produced by a filter outside the
declared family.  No 4-party 4-dimensional moment-polytope classification is
cited or constructed in this lane, so all four-party equalities remain open
(OPEN-OSEP-1..3).

---

## 9. Orbit-supremum blindness and rank-determined flat values (`C12`)

* For equal moment polytopes, **every** support functional agrees:
  `Delta(Y_3) = Delta(S_prime) = Delta(U_3_cw2)` implies
  `Lambda_w(Y_3) = Lambda_w(S_prime) = Lambda_w(U_3_cw2)` for all rational `w`
  (verified on all `2851` declared `w ∈ {-1,0,1}^9` with at most 4 nonzero
  entries; `810` of them separate `Delta(D)` from the Kronecker polytope, in
  line with C08's 6300 out of the full `{-1,0,1}^9` grid).  Hence no
  orbit-supremum — and in particular no support functional, no quantum
  functional and no single-cut Rényi orbit-supremum — separates `Y_3` from
  `S_prime` or `U_3_cw2`.  This is a genuine **equality/no-go** result for
  those pairs (conditional on OS-3).
* Rank-determined flat values reproduced exactly in `Q[log_2 p]`
  (`M^theta = prod_b r_b^{theta_b}`): `T_trivial/T_pauli/T_alternating`
  uniform over 7 canonical cuts `18/7`; `OA_plus/OA_minus` `20/7`;
  `Y_3/T_sk/S_prime/U_3_cw2` uniform `log_2 3`; `Delta_4/M_2` `2`;
  2+2-cut uniform values `10/3` (`T_*`) and `4` (`OA_*`) — all equal within
  each matched pair, so these functionals are blind on every declared matched
  flat pair (consistent with committed siblings).

---

## 10. Primary sources (exact versions, URLs, repository, response ids)

Full metadata in `data/results.json["primary_sources"]`.

1. **VBCLNWZ25mp** — M. van den Berg, M. Christandl, V. Lysikov,
   H. Nieuwboer, M. Walter, J. Zuiddam, *Computing moment polytopes — with a
   focus on tensors, entanglement and matrix multiplication*,
   `arXiv:2510.08336v1` (9 Oct 2025), 69 pp., unrefereed preprint, DOI
   `10.48550/arXiv.2510.08336`, `https://arxiv.org/abs/2510.08336`;
   fetch ids `my11fzh5yidlab`, `my11g5di8h2qwm`.  Used: Section 2.2.3
   support/Franz description; Theorems 2.2/2.3, Proposition 2.5, Lemma 2.6;
   Propositions 2.13/2.14 (Kronecker polytope); Theorem 5.7, Proposition 5.6,
   Tables 5.5/5.28, Theorem 5.13, Corollary 5.20, Theorem 5.22, Remark 5.25,
   Table 5.30; Table A.1 (all 3x3x3 polytope vertices), Table B.1 (4x4x4
   selected vertices); Section 6.4 explicit inequality `h` and footnote 28
   excluded point; Table C.4 vertex counts.
   **Accompanying dataset**: `https://github.com/qi-rub/tensor_moment_polytopes`,
   commit `3de02e880e9eab442a3bdd23914758a2e6dc3b12` (2026-04-15); files
   `data/tensors/polytopes_3x3x3.sage`
   (sha256 `51c23d2351a15a51d2abc5b3ef33bf8f70706bcdc5558615a470103809d1e14b`),
   `data/tensors/polytopes_4x4x4.sage`
   (sha256 `a02610b41287328be08fcfcb2ae05d0b051ddbc9b786d2b7c339325bd096fc98`),
   `data/tensors/polytopes_2x2x2.sage`
   (sha256 `eb1cf783537fd375cf693b71b93890f1a6b7e6681a6218e9d861f925fe7f54ac`);
   clone response id `my11hnmggrgo3g`.
2. **VBCLNWZ25** — same authors, *The moment polytope of matrix multiplication
   is not maximal*, `arXiv:2503.22633v1` (28 Mar 2025), DOI
   `10.48550/arXiv.2503.22633`; fetch ids `my11fzh5yidlab`,
   `my11fwoj3skbll`.  Used: Theorem 1.4 (`p_4 ∉ Delta(M_2)`), Theorem 1.2
   (rationality), `Delta(U_4) = Delta(C^4 (x) C^4 (x) C^4)`.
3. **WDGC13** — M. Walter, B. Doran, D. Gross, M. Christandl, *Entanglement
   Polytopes*, `arXiv:1208.0365v4` (14 Nov 2014); Science 340(6137) (2013)
   1205–1208; DOI `10.1126/science.1232957`; fetch ids `my11fzh5yidlab`,
   `my11fwoj3skbll`.  Context for the W-class discussion; the exact two-qubit
   vertices used here come from the VBCLNWZ25mp repository instead.
4. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3`; J. Amer. Math. Soc.
   36(1) (2023) 31–79; DOI `10.1090/jams/996`; fetch ids `my11fwr6cvbals`,
   `my11fzh5yidlab`.  Used: §1.1 spectral-point axioms, Theorem 3.30.
5. **SDW26** (`arXiv:2601.21553v2`, FOCS 2026) and **BCFLN26**
   (`arXiv:2604.18283v2`) — context only (fetch id `my11fwr6cvbals`).
6. **Carried / cited through the primary source**: Franz 2002
   (`J. Lie Theory`), Mumford 1984, Brion 1987, Kempf–Ness 1979, Nurmiev 2000,
   Strassen (`Q~`, `R~`, `omega > 2` openness).  Not re-fetched; no `omega`
   claim is made.

**Data anomaly recorded.**  Every row of the primary `polytopes_2x2x2.sage`
carries a redundant trailing `0` coordinate (7 entries instead of 6); the lane
drops it and verifies that the remaining `2+2+2` blocks sum to `1` and are
sorted non-increasing (`C03`).

---

## 11. Open ledger, honest negatives, residual risks

**Open problems** (`data/results.json["open_problems"]`):

* **OPEN-OSEP-1** `M(T_trivial) = M(T_pauli)`? (4-party; no classification
  available; diagonal catalogues coincide, Hadamard-extended catalogues differ
  by 9 points)
* **OPEN-OSEP-2** `M(OA_plus) = M(OA_minus)`? (4-party; Hadamard-extended
  catalogues differ by 1 point)
* **OPEN-OSEP-3** `M(m0) = M(m1)`? (4-party non-flat pair; 418/428 point
  symmetric differences)
* **OPEN-OSEP-4** unconditional 4x4x4 polytopes: the source's 4x4x4 vertex
  data are "with high probability"
* **OPEN-OSEP-5** a universal spectral point separating `Delta_4` and `M_2`
  (equivalent to `omega > 2`)
* **OPEN-OSEP-6** identification of the 25 `SL`-unstable 3x3x3 polytopes for
  concrete rational tensors with non-squarefree det-cubic
* **OPEN-OSEP-7** `M`-region determination for the 4-party tensors

**Honest negatives.**

1. No new universal spectral point; no spectral-point separator of any
   declared pair.
2. The 3x3x3 determinations and both separators are **conditional** on cited
   external classifications/computations plus Kempf–Ness.
3. `maxrank(W)` is not a spectral point (explicit multiplicativity failure);
   whether it is an orbit-supremum is not decided here.
4. Four-party equalities are untouched; unequal finite limit-point catalogues
   are never promoted to `Delta`-inequalities.
5. The sibling "cube"/"pyramid" polytope descriptions are corrected as a
   wording fix; the sibling separator *values* stand.
6. No `omega > 2` claim, no asymptotic restriction separation, no `Q~`/`R~`
   computation, no priority or novelty over cited literature or committed
   sibling lanes.

**Residual risks** (`data/results.json["residual_risks"]`): cited Nurmiev
classification and Theorem 5.13/5.22/Cor 5.20 not re-proved; 4x4x4 vertex data
probabilistic in the source; 3x3x3 vertex transcription verified only against
published counts and internal consistency; bounded caps; factorization
certificates are displayed-factorization checks only (no general cubic
factorizer); Fraction simplex with pivot cap 4000 (cap hits checked absent);
transcription of the 2x2x2 trailing-zero anomaly.

---

## 12. Reproducibility

```bash
python3 -m experiments.round18_orbit_separator.run_all
python3 -m pytest -q tests/test_round18_orbit_separator.py
```

The runner is deterministic (re-running yields byte-identical
`data/results.json`), takes about 26 s, runs 13 checks (`C01`–`C13`) with 0
failures and 2622 exact LP membership tests, and writes `data/results.json`
(`sort_keys=True`, `indent=2`, trailing newline, ints/strings/lists/dicts/bools
only) plus `manifest.json` (`results_sha256`, `results_bytes`,
`check_count = 13`, `theorem_count = 7`, `open_problem_count = 7`,
`owned_source_sha256`, `test_file_sha256`, `lp_calls`).  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `cited_data.py`,
`extract_cited_data.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; tests `tests/test_round18_orbit_separator.py`.
