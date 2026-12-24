# Round-18 wave-2 lane `round18_heterodox2` — independent heterodox audit (second pass)

Owner: `round18-heterodox2` · prefix `R18HET2-` · round 18 ·
directory `experiments/round18_heterodox2/` ·
runner `python3 -m experiments.round18_heterodox2.run_all` ·
tests `python3 -m pytest -q tests/test_round18_heterodox2.py` ·
base/audited head `a4a3a61`.

This lane is the continuing standing independent heterodox auditor for goal
`my0rmxio-n1hkoc`. It owns only `experiments/round18_heterodox2/**` and
`tests/test_round18_heterodox2.py`. Committed sibling lanes and root documents
are read at most as text/JSON/TSV for hashing, reconciliation and provenance;
they are never imported, executed or edited. All lane arithmetic is exact
(`int`, `Fraction`, GF(3)/GF(5) linear algebra, GF(2) bit-mask cyclic
polynomials, Gaussian rationals `Q(i)`, exact multivariate integer
polynomials). There are no floats, RNG, clocks, third-party libraries or
sibling imports. Bounded searches certify finite facts only.

---

## 0. Short verdict

The Round-18 Wave-1/2 program contains several genuinely stronger exact
results. This audit confirms the central new theorems, refutes one committed
subclaim, resolves a literature/border-subrank contradiction, and shows that
the headline "intensive/extensive causal separation" is a fixed-coordinate,
range-weighted presentation statement rather than an intrinsic invariant:

1. **`Q(T_pauli) = 2` survives independent audit.** The three sibling normal
   forms were recomputed exactly and agree; the repaired Case A/B proof of
   `q2_proof`, the independent two-cover/coset proof of `q2_adv`, and the
   symbolic compression theorem of `geometry_compression` all close the value
   over characteristic not 2. The 72-case `Q(i)` coset enumeration, Case-A
   pattern count (`60 = 24 + 36`), GF(3) exhaustive compression classification
   (`1600` classes, `0` `D_3`-type) and the box `<2>_4 <= T_pauli` reproduce
   with zero discrepancies. No gap was found in the repaired proofs; the two
   gaps the sibling lanes themselves flag in the sketch (nilpotent conjugation,
   rank-one spanning) are verified as real gaps of the sketch, not of the
   theorem.
2. **`Q(M_2) = 2` survives independent audit; the literature contradiction is
   resolved.** `mm_connection`'s slice block form, two-cover branch argument,
   box and exhaustive monomial box search (`3375` families, max `2`, exactly
   `16` maximisers) were checked. The contradictory committed Round-17 note
   `Compare M_2: Q = 3 < Q~ = 4` is a border-subrank conflation: KMZ20
   (Discrete Analysis 2023 Theorem 3; CCC 2020 Theorem 17) proves
   `Q_bar(M_2) = GR(M_2) = 3` and only `Q(M_2) <= Q_bar(M_2) = 3`. A secondary
   search summary claiming `Q(M_2) = 4` is ruled out already by KMZ Theorem 1
   (`Q <= GR = 3`) and by the new proof. Committed Round-17 `claims.tsv`
   `R17K4-08` (`Q(T_pauli) in [2,3]`) is consistent and now sharpened.
3. **Refuted committed subclaim.** `R18COMP-18` claims `A_pauli` is not
   balanced. Exact computation shows both `A_triv` and `A_pauli` have singleton
   marginals `4 I_4` on all three parties, canonical profile `[4,4,4]`, all
   cuts flat. Hence `A_triv/A_pauli` **is** a balanced matched complete-spectrum
   pair (slice minrank `1` vs `2`; cited exact rank `4` vs `7`). The no-spectral-
   separator conclusion is unaffected (`Q~=4` for both, endpoints intersect at
   `4`; minrank is not a spectral point).
4. **CA spacetime: all-`n` inverse radius theorem confirmed, "intrinsic"
   extensive separation refuted as coordinate/layout-relative.** The exact
   all-`n` identities for `P_n = 1+S+S^{-1}` and `Q_n = P_n^{-1}` were verified
   for all `38` declared `n in [4,60]`, `3` not dividing `n`. However the unit
   `m = k` (`n = 3k+1`) or `m = k+1` (`n = 3k+2`) is always coprime to `n` and
   maps `supp(Q_n)` exactly onto the centered ball of radius
   `floor((n-1)/3)`. The layout-invariant minimum radius of `T_{Q_n}` over ring
   automorphisms is `floor((n-1)/3)`, not `floor((n-1)/2)`. At `n = 5` the cell
   permutation `i -> 2i mod 5` conjugates `P_5` exactly to `Q_5`: the matched
   pair is the **same abstract boundary tensor** under cell relabeling and both
   layout-minimal radii are `1`; the table row `1 vs 2` is an artifact. At
   `n = 11` the decimated coordinate reverses the ordering (`rho(Q) = 3 <
   rho(P) = 4` versus standard `1 vs 5`). On `N = 2^m`, the `Q`-optimal
   coordinate gives radii `(3,2),(5,5),(11,10),(21,21)` for `N = 8,16,32,64`:
   the claimed extensive gap collapses to `1` or `0`. Moreover every
   separating coordinate is linear in declared range; unweighted gate count
   `V_min = n` and unconstrained depth `1` tie. The qualitative divergence
   survives only if one minimizes each tensor over layouts separately (`1` vs
   `floor((n-1)/3)`, still `~n/3`).
5. **Gauge-mismatch response and coherent/operator-algebra campaigns.** The new
   lanes sharpen orbit inequivalence to single-copy restriction-incomparability
   on balanced concise pairs via PT rank (verified values `4,16,20,32,64,81`
   and the spectator-filter non-GL witness `4 -> 16`), and construct a
   local-GL-invariant slice minrank (`1` vs `2`). Neither yields a restriction-
   monotone universal spectral point or a price: class-K points remain blind,
   PT rank is not GL-invariant in general, and minrank fails normalisation and
   monotonicity. The coherent target equivalence is Fekete-definitional; the
   n=2 Pauli obstruction (`Q(T_pauli^{x2}) <= 12 < 13`) is real; the 3-party
   algebra rank gap `4` vs `7` is a genuine monotone, but the 4-party boundary
   tensors `T_trivial/T_pauli` keep identical spectra and exact/asymptotic
   rank `16`.

---

## 1. Scope, method, exact arithmetic, primary provenance

Audited committed artifacts (read-only text/JSON/TSV, SHA-256 recorded in
`manifest.json`): `ROUND18_BRIEF.md`, the prior `round18_heterodox` lane,
`round18_q2_proof`, `round18_q2_adv`, `round18_geometry_compression`,
`round18_mm_connection`, `round18_algebraic_sep`, `round18_ca_spacetime`,
`round18_ca_bridge`, `round18_coherent_obstruction`, and relevant Round-17
`round17_k4_subrank`/`round17_balcon` text.

Startup web activity (before any lane edit): `web_search` response ids
`my0stxai302q9a` and `my0swcgufm2ni6`; `fetch_content` CVZ ar5iv response
`my0sx7une7613p`; direct `fetch_content` of KMZ ar5iv HTML
(`https://ar5iv.labs.arxiv.org/html/2002.09472`, response id not surfaced by
the tool); one failed fetch of `https://hexagonmath.org/2612.04515v1`
(DNS `EAI_AGAIN`, recorded unused).

Primary facts verified directly:

* **CVZ17** arXiv:1709.07851v3 (26 May 2018), J. Amer. Math. Soc. 36(1) (2023)
  31–79, DOI 10.1090/jams/996. Example 1.4 states there are exactly `k`
  universal spectral points ("gauge points")
  `zeta_(i)(f) = dim V_i`, `V_i = {v : f(v, F^{n_2}, ..., F^{n_k}) != 0}`.
  On a concise `k`-party tensor `dim V_i = n_i`, so all four gauge points
  equal `4` on both 4-party `T_trivial` and `T_pauli` at `n=1` and `4^n` on
  powers — `R18COBS-06` is confirmed. Proposition 1.6: `Q~(a) = min_xi xi(a)`,
  `R~(a) = max_xi xi(a)`.
* **KMZ20** arXiv:2002.09472v3 (26 Apr 2023), Discrete Analysis 2023:1, DOI
  10.19086/da.73322 (CCC 2020: LIPIcs 169, Article 35, DOI
  10.4230/LIPIcs.CCC.2020.35). Theorem 1: `Q(T) <= GR(T) <= SR(T)`. Theorem 2:
  `Q_bar(T) <= GR(T)`. Theorem 3 (journal; CCC Theorem 17): for `e <= h <= l`,
  `Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4)` if `e+h >= l`,
  else `eh`. In particular `Q(<m,m,m>) <= Q_bar(<m,m,m>) =
  GR(<m,m,m>) = ceil(3m^2/4)`. The equality is for the **border** subrank only;
  PDF text extraction sometimes loses the underline, which is the source of
  the committed `Q(M_2)=3` slip. `Q(M_2)=2` is consistent with all of this.
* **Hexagon 2612.04515v1** (G. Vengrovski, 20 Dec 2026) failed DNS; search
  snippet bound `(a+1)bc/(b+c)` gives `r(r+1)/2 = 3` at `r=2`, consistent
  with `Q(M_2) <= 3`, not an exact `Q(M_2)=3`. Not used as evidence.

Exact quote hashes and full metadata are in `data/results.json.primary_sources`.

---

## 2. `Q(T_pauli) = 2`: audit of the three proof routes

### 2.1 Slice normal forms (exact, reproduced)

With `omega(a,b) = (-1)^{a_1 b_2}` (labels `a = 2a_1 + a_2`), the four
`q2_proof` slices `S_c[a][b] = omega(a,b) delta_{a^b,c}` have determinants
`-1` each. Exact identities verified in `core.slice_normal_form_report`:

* `q2_proof`: `Q0^T S_c Q1s = 2 (X_c tensor I_2)` for `c = 0..3`, where
  `X_c` runs over `{I_2, Z, X, ZX}`; `det Q0 = 4`, `det Q1s = -4`.
* `q2_adv`: `M_c CZ = W_c`; `W = span{I_2(x)I_2, I_2(x)X, X(x)Z, X(x)XZ}`
  has dimension `4` and contains all four `W_c`; the integer matrix `K`
  (det `4`) satisfies `K W_i = T_i K` with matching `T_i in {I(x)I, X(x)I,
  Z(x)I, XZ(x)I}` (verified indices `[0,1,2,3]`).
* `geometry_compression`: `P^{-1} M_a P = I_2(x) rho_a` with `det P = -4`,
  `rho_a in {I_2, diag(1,-1), [[0,1],[1,0]], [[0,-1],[1,0]]}`.

**Conflation/qualification.** The `q2_proof/q2_adv` 4-party diagonal-slice
space `V = span{S_c}` and the `geometry_compression` 3-party A-slice space
`W = span{M_a} = span{S_c CZ}` are **distinct** 4-dimensional subspaces of
`M_4` (`geom_slice_space_eq_pauli_slice_space = false` in the report); each is
left-right equivalent to `M_2 tensor I_2`. Thus the phrase "the slice space is
equivalent to `M_2(C) tensor I_2`" must always be read with its normal-form maps;
literal equality in the raw bit basis is false (as `q2_adv` D3 itself notes).

### 2.2 Rank structure and the core obstruction

Exact multivariate polynomial computation (`core.determinant_polynomial_report`):
with `X(c) = [[c0+c1, c2-c3],[c2+c3, c0-c1]]` and `B(c)=I_2 tensor X(c)`,
`det B(c) = (c0^2 - c1^2 - c2^2 + c3^2)^2` (`10` monomials), and for
`sum_c coeff_c S_c` the determinant is `-Delta^2`. Since
`rank(I_2 tensor X) = 2 rank(X)`, every nonzero element of `W_pauli` has rank
`2` or `4`: no rank-1 and no rank-3 elements. Exact GF(3)/GF(5) histograms:
`p=3: {0:1, 2:32, 4:48}`, `p=5: {0:1, 2:144, 4:480}`, matching
`#rank2=(p-1)(p+1)^2`.

**Lemma 3 / Theorem 2 (no rank-3 diagonal compression).** For rank-3
`U,V: k^4 -> k^3` there is no way that `U (X tensor I_2) V` is diagonal for
every `X in M_2(k)` over char `k != 2`. The sibling symbolic proofs
(`q2_proof` Lemma 2/3; `geometry_compression` Theorem 2; `q2_adv` coset
argument) were re-derived line-by-line. Independent finite reproduction:

* **Case A** of `q2_proof`: all `60` valid label patterns (4 indices into 3
  labels) split `24` with a zero `w_c` and `36` all-nonzero; all `60` contain
  a singleton label. Verified exactly (`core.case_A_pattern_report`).
* **F_2 2x2 orthogonality** (`q2_proof` Lemma 2 sanity): `729` assignments,
  exactly `3` satisfying off-diagonal orthogonality, all `3` having all cross
  products zero. Verified exactly.
* **`q2_adv` 72-case `Q(i)` enumeration**: `6` coordinate pairs × `2` roots
  (`±1` or `±i` from `det(P_a - t P_b)=0`) × `6` block assignments = `72`
  configurations; every configuration has exactly **two** all-invertible affine
  cosets, precisely at the two singleton-block indices. Distribution
  `{"2:0,1": 24, "2:0,2": 24, "2:1,2": 24}`, `0` bad. The `(1,1,1)` subcase
  is excluded because the unused coordinate gives `R = P_{x0}` of rank `2`
  (determinants `[1,-1,-1,1]`), contradicting `rank(R)=1`. Verified exactly.
* **Sketch gaps verified as real**: the nilpotent matrix `E_12` (trace `0`)
  cannot be conjugated to `E_11` (trace `1`), while left-right transformations
  preserving `M_2(x)I_2` act transitively on rank-one `X`; the identity
  `(A(x)B)^T (X(x)I_2)(C(x)(B^T)^{-1}) = (A^T X C)(x)I_2` was checked on an
  exact integer instance (`true`). The rank-one spanning counterexample
  `E_01, E_10, E_11` lies in `{M : M_{00}=0}`, has ranks `1,1,1`, spans a
  3-dimensional space, and refutes the sketch's naive final inference.
* **`q2_adv` C09 counterexample**: `A_0=[[1,0],[0,0]]`, `A_1=[[0,1],[0,0]]`,
  `A_2=[[0,0],[1,0]]` have ranks `1,1,1`, span dimension `3`, and sum
  `[[1,1],[1,0]]` with det `-1`, rank `2`; the invalid inference "every
  individual `A_p` singular ⇒ 3-dim span singular" is refuted. Verified.

**Conclusion.** `q2_proof`'s repaired Case A (singleton label + Sylvester rank
`>= 2` for an invertible slice) and Case B (`span{x_c}=D_3` + Lemma 3) are
airtight; `q2_adv`'s independent two-cover + coset proof and
`geometry_compression`'s reduction are consistent and complete. No counterexample
to `Q(T_pauli)=2` was found.

### 2.3 Cross-lane status reconciliation

`round18_q2_adv` C13 ("sibling `q2_proof` uncommitted") is now resolved: the
committed proofs agree. `round18_coherent_obstruction` `R18COBS-12/13` still
lists `Q(T_pauli) in {2,3}` as open and `Q(T_pauli) <= 3`; the bound is true
but non-sharp and the open entry is **outdated** relative to `R18Q2P-07`,
`R18Q2A-08` and `R18COMP-03/09`.

---

## 3. `Q(M_2) = 2` and the literature contradiction

### 3.1 Slice block form and monomial boxes (independent reproduction)

For `M_2 = sum_{i,j,k} |(i,j),(j,k),(k,i)>` over GF(2) labels
`a=2i+j`, `b=2j+k`, `c=2k+i` (`T_2(C_3)`), the four A-slices `S_a` satisfy
after row permutation `(0,2,1,3)`:

```
S(c)  ->  blockdiag(N, N),   N = [[c0,c2],[c1,c3]],
rank S(c) = 2 rank(N) in {0,2,4}.
```

Verified for all `81` coefficient tuples in `{0,1,-1,2}^4` (`core.m2_report`).
No rank-one slice exists, so no 4-term rank decomposition can span the
4-dimensional slice space: `R(M_2) >= 5`. The box
`A=[0,1], B=[0,3], C=[0,2]` selects exactly `(0,0,0)` and `(1,3,2)`, a
size-2 matching, certifying `<2>_3 <= M_2`. The exhaustive nonempty monomial
box search checks `3375` families and finds maximum `2` with `16` maximisers,
reproducing `mm_connection`.

### 3.2 Audit of the two-cover proof of `Q(M_2) <= 2`

Re-derived in `mm_connection` Theorem 3: target `<3>_3 <= M_2` forces
`rank B = rank C = 3` (since `I_3` is in the target diagonal slice space);
setting `B' = B P^{-1}`, `V = C^T`, `B'(I_2(x)N_p)V = E_pp` forces
`rank(N_p) = 1` (otherwise `rank B'(I_2(x)N_p)V >= 3 - 1 = 2`); factoring
`N_p = u_p v_p^T` gives `A_p = B'(I_2(x)u_p)`, `C_p = (I_2(x)v_p^T)V` with
`E_pp = A_p C_p`, rank-one product; Sylvester forces `min(rank A_p, rank C_p)
= 1`; at most one `p` can have `rank A_p=1` (else `ker B'` lies in two
intersecting `Q(u)` 2-planes, forcing the same line to equal two distinct
`span e_p`), and at most one `p` can have `rank C_p=1` (symmetrically, row
spaces `span e_p^T` forced equal); three indices cannot be covered by two
branches. No gap and no hidden coefficient assumption found; valid over any
field. Note this `W_std = I_2(x)M_2` slice space is exactly the same
compression obstruction as `geometry_compression` Theorem 2 and `q2_proof`
Lemma 3; three independent proofs agree.

### 3.3 Literature contradiction resolution

* **KMZ20**: `Q(M_2) <= Q_bar(M_2) = GR(M_2) = 3`. Only an upper bound on
  ordinary subrank; the equality is for border subrank. Therefore the
  committed `round17_k4_subrank` notes line `Compare M_2: Q = 3 < Q~ = 4`
  is a **refuted** border/ordinary subrank conflation and not supported by the
  cited source.
* **Search summary `Q(M_2)=4`** (also dismissed by `q2_adv` D4): impossible by
  KMZ `Q <= GR = 3`; also contradicted by the new proof.
* **Committed Round-17 `claims.tsv`** `R17K4-08` records
  `Q(T_pauli) in [2,3]` and remediation D5 records the product-pairing
  `d_B=3` gap; Round-17 notes Section 0 item 4 still claims `Q(T_pauli)=2`
  via the incomplete product-pairing proof (stale notes vs authoritative
  claims). The Round-18 q2 lanes now prove the value properly.
* **`Q(M_2)=2 < 3 = Q_bar(M_2)`** is a strict exact/border subrank gap at
  `m=2`, consistent with KMZ's general statement that exact and border
  subrank need not coincide.

Any secondary claim that exact subrank of square matrix multiplication is
known to be `3` is unsupported by the fetched primary text. The exact value
for `Q(M_m), m>=3` remains open (see redirected questions).

---

## 4. Refutation of the `A_pauli` unbalanced subclaim (`R18COMP-18`)

`R18COMP-18` states: "`A_triv/A_pauli` are not a balanced matched pair
(`A_pauli` is not balanced), so the equal-`Q~=4`/different-minrank phenomenon
does not contradict any balanced-pair criterion."

Exact computation (`core.balance_refutation_report`):

| tensor | singleton marginals (parties 0,1,2) | balanced | canonical profile | flat all cuts | slice minrank (grid scan) | exact rank (cited sibling) |
|---|---|---|---|---|---|---|
| `A_triv` | `4 I_4, 4 I_4, 4 I_4` | yes | `[4,4,4]` | yes | `1` | `4` |
| `A_pauli` | `4 I_4, 4 I_4, 4 I_4` | yes | `[4,4,4]` | yes | `2` | `7` |

Normalised singleton marginals are `I_4/4` (trace `16`); every 3-party cut
Gram satisfies `G^2 = (trace/rank) G` exactly (`flat=true` for masks 1,3,5).
`(F(x)F(x)F) A_triv = 16 <4>_3` with `F = H_2(x)H_2` verified (4 nonzero
entries, all `16` on the diagonal). Thus `A_triv/A_pauli` **is** a balanced
matched complete-spectrum pair. The correct statement is not "unbalanced" but:

* Exact rank `R(A_triv)=4` vs `R(A_pauli)=7` is a genuine **restriction-monotone**
  single-copy difference on a balanced matched-B pair (rank is normalised and
  GL-invariant but not multiplicative/additive, hence not a spectral point).
* Slice minrank `1` vs `2` is a local-GL invariant of the slice space but
  fails normalisation (`minrank(D_r)=1 != r`) and restriction monotonicity
  (sibling certificate), so it yields no spectral point or price.
* `Q~(A_triv)=4=Q~(A_pauli)` and `R~(A_triv)=4`, `R~(A_pauli)=2^omega`; the
  endpoint intervals `[4,4]` and `[4,2^omega]` intersect at `4`, so no
  universal endpoint separator exists without `omega>2`.

The refutation is therefore a correction of a committed factual premise, not a
reversal of the programme's no-separator conclusion. It also directly answers
heterodox concern H4: a balanced matched-B pair with a monotone (rank) gap
exists, but it is invisible to every class-K spectral point.

---

## 5. GF(3) compression classification and negative control

Exact independent enumeration (`core.gf3_compression_report`) over GF(3):

* `40` projective kernel lines in `F_3^4` per side; `40 x 40 = 1600` rank-3
  pair classes (rank-3 maps up to left `GL_3` are classified by their kernel
  line, so the check is exhaustive).
* Image dimension histogram: `{"3": 64, "4": 1536}`.
* Maximum independent diagonal-type rank-one batch histogram:
  `{"0": 576, "1": 768, "2": 256}`; no triple with independent left and right
  factors ever occurs; `D_3`-type classes: `0`.

All numbers match `geometry_compression`. This is a finite GF(3) certificate
only; the all-field theorem rests on the sibling symbolic case proof, which
was re-read and found sound (kernel/image geometry of rank-3 `P,Q` and
`W_std = I_2(x)M_2`, `char != 2`).

**Rational negative control** (`core.negative_control_report`): with
`P=[[1,2,-1,2],[1,-1,2,-2],[1,2,0,1]]`,
`Q=[[-2,0,-1,-1],[-2,0,-2,-2],[0,0,-1,1]]` `dim(P W_std Q^T)=4`; exact scan of the coefficient grid
`{-4..4}^4` (`6561` tuples) finds `152` rank-one elements and an explicit
triple with coefficients `(-4,-4,-4,-4)`, `(-1,3,-1,3)`, `(0,-4,0,-3)` that
are linearly independent in the image yet have left-factor rank `2` and
right-factor rank `2`. Thus the condition "three independent rank-one
matrices" is strictly weaker than containing a `D_3`-type 3-space and cannot
replace the diagonal hypothesis.

---

## 6. Cellular spacetime: all-`n` theorem confirmed, layout critique

### 6.1 All-`n` inverse and matched spectrum (confirmed)

For all `38` declared `n in [4,60]`, `3` not dividing `n`, exact GF(2)
Gaussian inversion verifies `P_n Q_n = 1`, `Q_n = P_n^{-1}`, the residue
support `{e : e mod 3 in {0, n mod 3}}` of size `2k+1` (`n = 3k+r`),
`rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, and `P_n != Q_n` iff `n >= 5`.
The sibling duality proof (`C_{Q_n}=C_{P_n}^\perp`;
`lambda_{C^\perp}(A)=lambda_C(A)`; flat spectrum determined by `lambda`) is
correct, so `B(T_{P_n}) = B(T_{Q_n})` on all labeled cuts. No error found in
these theorems.

### 6.2 Layout/ring-coordinate counterexample (new)

Model G uses the standard ring coordinate `i` and measures radius by circular
distance in `Z_n`; K8/G7 claim invariance only under dihedral relabeling
`i -> ±i + b`. But the cyclic group `Z_n` also has unit automorphisms
`i -> m i mod n` (`gcd(m,n)=1`), which are ring isomorphisms (changing the
choice of generator) but not dihedral relabelings. Exact computation gives:

**Unit decimation theorem (verified for all 38 declared `n in [4,60]`,
`3` not dividing `n`).** Let `n = 3k+1` or `n = 3k+2`, and set
`m = k` (`n = 3k+1`) or `m = k+1` (`n = 3k+2`). Then `gcd(m,n)=1` and

```
m * supp(Q_n) mod n  =  { e in Z_n : min(e, n-e) <= floor((n-1)/3) } .
```

Since the ball of radius `R` has `2R+1` elements and `|supp(Q_n)| = 2k+1`,
this achieves the support-size lower bound, so the minimum over ring
automorphisms of `rho(Q_n)` is exactly `floor((n-1)/3)` (not
`floor((n-1)/2)`). Exact table for declared `n`:

| `n` | `rho(P)` std | `rho(Q)` std | layout-min `rho(Q)` | argmin unit `m` | `(rho(P),rho(Q))` under `m` |
|---:|---:|---:|---:|---:|---|
| 5 | 1 | 2 | 1 | 2 | (2, 1) |
| 7 | 1 | 3 | 2 | 2 | (2, 2) |
| 8 | 1 | 3 | 2 | 3 | (3, 2) |
| 10 | 1 | 4 | 3 | 3 | (3, 3) |
| 11 | 1 | 5 | 3 | 4 | (4, 3) |
| 13 | 1 | 6 | 4 | 4 | (4, 4) |
| 16 | 1 | 7 | 5 | 5 | (5, 5) |
| 32 | 1 | 15 | 10 | 11 | (11, 10) |
| 64 | 1 | 31 | 21 | 21 | (21, 21) |

Consequences:

* **`n = 5` is a counterexample to "distinct matched pair".** With cell
  permutation `pi(i) = 2i mod 5`, exact matrix conjugation gives
  `Pi P_5 Pi^{-1} = Q_5`. Thus `T_{P_5}` and `T_{Q_5}` are the **same abstract
  boundary tensor** with parties relabeled; both layout-minimal radii are
  `1`; the standard row `A_min: 1 vs 2` is purely a coordinate artifact. Any
  statement that the pair is non-LU/non-isomorphic or that `n=5` exhibits a
  separation needs an explicit layout convention; none is invariant.
* **Ordering flips.** At `n=11`, the decimated coordinate gives `rho(Q)=3 <
  rho(P)=4`, reversing the standard inequality `1 < 5`. The sign of "which
  tensor is cheaper" is coordinate-dependent; only the layout-minimized pair
  `(1, floor((n-1)/3))` is coordinate-independent (still extensive, slope
  `1/3`, for `n >= 7`; ties at `n=5`).
* **`N = 2^m` family collapses in the `Q`-optimal coordinate.** Exact values
  for `m = 3..6`:

| `m` | `N` | `m` unit | `rho_P` under `m` | `rho_Q` under `m` | abs gap | standard gap `N/2-2` |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 8 | 3 | 3 | 2 | 1 | 2 |
| 4 | 16 | 5 | 5 | 5 | 0 | 6 |
| 5 | 32 | 11 | 11 | 10 | 1 | 14 |
| 6 | 64 | 21 | 21 | 21 | 0 | 30 |

So the claimed "extensive separation `N^2` vs `4N`" is an artifact of keeping
`P`'s own coordinate (where `P` is local) while measuring `Q` in that same
coordinate; in the coordinate natural for `Q`, both maps have radius
`~N/3`. The layout-invariant minimal radius of `T_{Q_n}` is still
`floor((n-1)/3) ~ n/3` and of `T_{P_n}` is `1`, so a qualitative linear
divergence survives if costs are minimized over layouts separately, but every
displayed constant `floor((n-1)/2)`, `N/2-1`, `N^2` vs `4N`, `D_1=d-1` is
coordinate-specific. The sibling ca_bridge cost `D_1` (shortest product of
radius-one masks) is likewise coordinate-specific: under decimation the
radius-one semigroup changes.

### 6.3 Cost-coordinate critique

Exact tables (`core.ca_cost_compare_report`) show for every declared `n`:

* unconstrained minimum depth `tau = 1` for both (radii `1` and `rho(Q)`);
* minimum cell-update volume `V_min = n` for both;
* depth-1 peak interlayer memory `0` for both;
* separating coordinates are `A_min = rho`, one-layer radius, range-capped
  depth, `Omega = n(2 sum R_s + tau)`, `W_R = N sum(2R_s+2)` — all linear in
  the declared range radius.

The two sibling lanes use different formulas for the "same" pair:
`ca_spacetime` has `Omega = n(2 Sigma + tau)` (e.g. `n=8`: P `24`, Q `56`;
`n=16`: P `48`, Q `240`), while `ca_bridge` has `W_R = N sum(2R_s+2)`
(`n=8`: P `32`, Q `64`; `n=16`: P `64`, Q `256`). Both exact in their models;
the coordinate names and constants must not be conflated. The no-go
`R18CA-06` ("any function of `B` agrees on the pair") is tautological once
`B(T_P)=B(T_Q)` is proved; it is the gauge-mismatch fact that `B` does not
determine the tensor. `R18CAB-06`'s `Delta_c/2` error bound is likewise a
tautological consequence of matched `B`.

**Verdict on campaign 4.** Substantive only as a declared-model presentation
and range-pricing complexity theory; not an intrinsic boundary-spectrum cost.
A physically meaningful version needs a layout-invariant cost (Q1 below) or a
range-free operational resource (Q2).

---

## 7. Gauge-mismatch response; coherent and operator-algebra campaigns

### 7.1 PT rank, balance rigidity, and the spectator filter

Exact recomputation (`core.pt_audit_report`):

| tensor | support | profile canonical | rank `rho_01` | PT rank `rho_01` | balanced |
|---|---:|---|---:|---:|---|
| `T_trivial` (F_2^2, trivial) | 16 | `[4,4,16,4,16,4,4]` | 4 | 4 | yes |
| `T_pauli` (F_2^2, Pauli) | 16 | `[4,4,16,4,16,4,4]` | 4 | 16 | yes |
| `T_{C_4,trivial}` | 16 | `[4,4,16,4,16,4,4]` | 4 | 4 | yes |
| `T_{D_4,cocycle,trivial}` | 64 | `[8,8,64,8,64,8,8]` | 8 | 20 | yes |

* **Spectator filter non-GL witness**: applying `diag(1,2,1,1)` on party 2 of
  `T_trivial` leaves `rank rho_01 = 4` but changes `PT-rank(rho_01)` from `4`
  to `16`. So PT rank is not a GL invariant in general.
* **Balanced 1-uniform rigidity** (proof restated, not machine-formalized): if
  `S = (x_i A_i) T` with `A_i` invertible and both `S,T` have all singleton
  marginals proportional to identity, tracing out all parties but `i` gives
  `A_i A_i^dagger = c_i I`; polar decomposition makes `A_i` a nonzero scalar
  times a unitary. Hence on concise balanced tensors non-LU implies non-GL and
  single-copy restriction-incomparability. `algebraic_sep`'s 11 pairs are
  therefore stronger than mere orbit inequivalence.
* **Still no monotone/price gap**: incomparability in the restriction preorder
  does not produce a value gap for a monotone function; PT rank is only an LU
  invariant, and all class-K spectral points agree on the flat profiles.
* **Notation collision**: `algebraic_sep`'s `T_{D4,1}` (support `64`, profile
  `[8,8,64,8,64,8,8]`) is a different tensor from the Round-17 trace tensor
  `sum_{abcd=e}|a,b,c,d>` (`mm_connection` `D_4/Q_8`, support `512`, canonical
  ranks `[8,8,20,8,8,8,8]`, mask 5 non-flat; cited from committed text, not
  recomputed here). Both claims stand; the names must not be equated.

### 7.2 Coherent targets and group algebra

Exact integer checks (`core.coherent_report`):

* `target_n = min{r in Z>0 : 16^n r^3 > 729^n}` gives
  `target_1..8 = 4, 13, 46, 163, 582, 2076, 7415, 26483`; each verified by
  `16^n target_n^3 > 729^n` and `16^n (target_n - 1)^3 <= 729^n`.
* `c = (729/16)^{1/3}`: `3571/1000 < c < 3572/1000` (integer cube check),
  `3 < c < 4`.
* KMZ bound `Q(T_pauli^{x n}) <= 3*4^{n-1}`: `n=1 -> 3 < 4`,
  `n=2 -> 12 < 13`; for `n>=3`, exact integer check
  `27*1024^n > 64*729^n` for `n=3..8` (and all `n` since `1024/729 > 1`).
* Twisted group algebra of `F_2^2`: trivial has centre dim `4`, Pauli has
  centre dim `1`; all `16` Pauli products `P_a P_b = omega(a,b) P_{a^b}`
  verified exactly.
* **Definitional content**: `Q~>c` iff some `target_n` is attained is
  Fekete/sup definitional given the monomial lower bound `c`. The spectral
  equivalence `Q~=c` iff a universal spectral point attains `c` is valid only
  because `Q~>=c` is already known (Kleinberg monomial bound, conditional) and
  `Delta` is compact (so the minimum is attained). It constructs no spectral
  point.
* **Operator-algebra cost**: the 3-party algebra tensor rank gap
  `R(A_triv)=4` vs `R(A_pauli)=7` is a real single-copy monotone difference;
  but the 4-party boundary tensors `T_trivial/T_pauli` have equal exact rank
  and asymptotic rank `16` (support `16^n`, crossing flattening rank `16^n`),
  and identical complete spectra. So "noncommutativity cost" lives only in the
  internal 3-party algebra contraction, not in the 4-party tensor monotones.
* `T_alt` is a diagonal coboundary twist of `T_trivial`, hence equivalent by a
  local diagonal unitary; no new invariant.

---

## 8. Hidden assumptions and conflation register

* **H1 layout/ring generator**: party leg labels are tied to ring cells and
  radius to the standard generator `±1`; K8/G7 only protect dihedral
  relabeling, not unit automorphisms. Result: CA costs change; `n=5` pair is
  relabeling-equivalent.
* **H2 range-weighted cost**: only range-linear coordinates separate; gate
  count/depth tie.
* **H3 balance false premise**: `A_pauli` is balanced; `R18COMP-18` wording
  wrong though its no-spectral conclusion survives.
* **H4 gauge mismatch**: `B` is LU-invariant only; matched `B` allows differing
  rank/minrank/support/cost.
* **H5 border vs ordinary subrank/rank**: KMZ gives border subrank equality
  `3` and ordinary upper bound `3`; not exact `Q=3`. Similarly border rank 7
  needs a separate rank lower bound to give `R(M_2)=7`.
* **H6 monomial vs coherent**: monomial box subrank is basis-dependent and not
  GL-invariant; only a lower bound for coherent `Q~`.
* **H7 four levels**: orbit inequivalence < restriction incomparability <
  monotone value gap < universal spectral-point/price gap. New wave reaches at
  most the second (algebraic_sep) and sometimes the third (exact rank `4 vs 7`
  on `A_triv/A_pauli`), never the fourth on a balanced matched pair.
* **H8 finite certificates**: GF(3)/GF(5)/grid results certify finite facts
  only; all-field statements depend on symbolic proofs audited in text.
* **H9 naming collisions**: support-64 `D_4` cocycle tensor vs support-512
  Round-17 trace tensor; `A_pauli` (3-party) vs `T_pauli` (4-party).
* **H10 spectral equivalence precondition**: `Q~=c` iff a point attains `c`
  requires `Q~>=c` and compactness/attainment; not stated unconditionally.

---

## 9. Redirected high-value questions

* **Q1 Layout-invariant causal cost.** Minimize over ring generators / cyclic
  layouts (or general graph layouts). The ring-automorphism minimum radius of
  `T_{Q_n}` is exactly `floor((n-1)/3)` (proved/verified here). What is the
  general cycle-bandwidth/graph-bandwidth formula, and does any
  layout-invariant cost retain an extensive separation? (`n=5` becomes a tie.)
* **Q2 Range-free operational resource.** Is there a gate-count, depth or
  streaming-state separation for a matched-`B` CA pair in a nonlinear or
  partitioned class, or is every known separation range-priced?
* **Q3 Exact `Q(M_m)` for `m >= 3`.** The two-cover/rank-one obstruction gives
  `Q(M_2)=2`; extend to `m=3` (where `Q_bar=GR=7`) and general `m`, separating
  exact from border subrank.
* **Q4 Characteristic 2 and general cocycles.** Extend the `Q(T_pauli)=2`
  compression obstruction beyond `char != 2` and beyond the single Pauli
  cocycle on `F_2^2`.
* **Q5 Balanced matched-`B` monotone separation.** `A_triv/A_pauli` is balanced
  matched-`B` with exact rank `4 vs 7`, yet `Q~=4` for both. Can any balanced
  matched-`B` pair have a normalized restriction-monotone separation without
  constructing an exotic spectral point or resolving `omega>2`?
* **Q6 Sharper finite coherent targets.** Does `Q(T_pauli)=2` or `Q(M_2)=2`
  improve finite bounds beyond `Q(T_pauli^{x n}) <= Q(M_{2^n}) <= 3*4^{n-1}`
  (e.g. is `<=12` at `n=2` tight)?
* **Q7 Grouping monotones.** Can the 3-party rank gap `R(A_triv)=4` vs
  `R(A_pauli)=7` be promoted to a monotone on 4-party tensors under
  restriction, or is the grouping/contraction fundamentally non-monotone?
* **Q8 Wedderburn spectral points.** Do centre dimension/Brauer
  class/representation dimension yield any normalized restriction-monotone
  universal spectral point, or only single-copy algebra invariants?

---

## 10. Verdict ledger summary

Machine-readable 22-entry ledger in `data/results.json.verdict_ledger`
(counts in `verdict_counts`). Summary:

* **Confirmed theorems:** `Q(T_pauli)=2` (three lanes), `Q(M_2)=2` (two-cover
  proof), all-`n` Rule-150 inverse/support/radius and duality-spectrum theorem,
  72-case coset enumeration, GF(3) 1600-class compression classification,
  balanced matched-`B` `A_triv/A_pauli` profiles, PT-rank formula values, CVZ
  gauge points `4^n`, coherent target thresholds and n=2 Pauli obstruction,
  polystability/rank=border=16^n.
* **Confirmed with qualification/counterexample/reframing:** CA "intrinsic"
  costs and `N^2` vs `4N` extensive separation (layout-dependent; `n=5`
  conjugacy; `N=2^m` tie/gap1 in decoupled coordinate; slope `1/3` invariant);
  `R18CA-06/R18CAB-06` no-gos (tautological from matched `B`); noncommutativity
  cost (3-party rank only); spectral equivalence (conditional on `Q~>=c`);
  `omega>2` equivalence (conditional cited); `Q(M_2)=2` novelty (unrefetched
  2026 caveat).
* **Refuted:** `R18COMP-18` subclaim "`A_pauli` is not balanced"; secondary
  summary `Q(M_2)=4`; committed Round-17 note `M_2: Q=3` (border/ordinary
  subrank conflation).
* **Outdated:** `R18COBS-12/13` open `Q(T_pauli) in {2,3}` (and non-sharp
  `<=3`), superseded by the committed q2 proofs.
* **No theorem refuted:** 0 of the audited target theorems were refuted; one
  committed subclaim and two unsupported literature/notes statements were
  refuted; heterodox content is refutation of subclaims, reconciliation,
  layout counterexamples and redirected questions.

---

## 11. Deterministic reproduction

```
python3 -m experiments.round18_heterodox2.run_all
python3 -m pytest -q tests/test_round18_heterodox2.py
```

The runner writes `data/results.json` (canonical sorted JSON, no floats) and
`manifest.json` with SHA-256 hashes of all owned sources, audited committed
targets, primary-source quote hashes, results bytes and check count. It runs
13 deterministic checks with 0 failures in about 3 seconds, including one
GF(3) exhaustive enumeration (`1600` classes), one `Q(i)` 72-case enumeration,
one 3375-box scan, one 6561-point rational negative-control grid, GF(2)
inversions for 38 values of `n`, and exact PT-rank computations up to `64x64`.
Deterministic reruns reproduce `results.json` byte for byte.

Owned files: `__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv` (14 claims, prefix `R18HET2-`), `manifest.json`,
`data/results.json`; tests `tests/test_round18_heterodox2.py`.

---

## 12. Honest limits and residual risks

1. `Q(T_pauli)=2` and `Q(M_2)=2` proofs are audited line-by-line and by exact
   finite certificates but not formalized in a proof assistant; GF(3)
   exhaustive compression verification is finite only. The symbolic proofs
   over `C` (or char `!= 2`) are the load-bearing universal arguments.
2. Layout-invariant CA cost analysis covers one-dimensional additive ring CA
   under ring-automorphism relabeling; arbitrary graph layouts, nonlinear
   layers and partitioned classes are not covered.
3. `R(A_pauli)=7`, `R(M_2)=7`, `R~(M_2)=2^omega`, `Q~(M_2)=4` and the support-
   512 `T_{D4}` profile are cited from committed siblings/external theorems,
   not recomputed here (except the support-64 `D_4` cocycle profile and the
   `A_triv`/`A_pauli` balance/profile/minrank).
4. `Hexagon 2612.04515v1` failed DNS; 2026 preprints (`VZ26`, `AL26`, etc.) are
   unrefetched/unrefereed; original Strassen 1987/1988/1991 and Landsberg 2006
   texts are cited via fetched KMZ/CVZ or siblings.
5. Open problems remain open: `Q~` in `[c,4]`, targets `n>=3`, `Q(T_trivial^{x2})`,
   exact `Q(M_m)` for `m>=3`, `omega>2`, `R~(U_3)>3`, exotic spectral points
   outside class K, range-free causal separations, and general-`N` CA fiber
   rigidity.
6. No priority or novelty over CVZ, KMZ20, Strassen, Landsberg or committed
   sibling lanes is claimed; the load-bearing mechanisms audited are prior or
   classical.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The restated balanced 1-uniform rigidity lemma is **refuted** by GHZ_3/GHZ_4 nonunitary stabilizers (R18AR-04). PT non-GL witness 4->16 remains valid; matched-pair non-GL uses R18AR-06/08.
