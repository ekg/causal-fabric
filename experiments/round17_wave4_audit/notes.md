# Round-17 Wave-4 independent audit lane `round17_wave4_audit`

Owner `round17-wave4-audit` · round 17 · claim prefix `R17W4AUD-` ·
directory `experiments/round17_wave4_audit/` · test file
`tests/test_round17_wave4_audit.py`.

Commands (from repo root):

```bash
python3 -m experiments.round17_wave4_audit.run_all
python3 -m pytest -q tests/test_round17_wave4_audit.py
python3 tools/verify_manifests.py
```

Charge: fresh independent proof/source/novelty audit of the Round-17 Wave-4
committed lanes `round17_fourparty_nonflat` (18 claims) and
`round17_spectral_exotic` (12 claims) at the Wave-4 integration commit
`0a5948dab1d4ff5e84e04e8d6cf0345caed048ff`, plus the post-remediation
`round17_isospectral` twisted-alternating correction. Owned paths are only
this lane directory and `tests/test_round17_wave4_audit.py`; sibling lanes are
read as committed JSON/TSV/notes data only (no imports).

All arithmetic in this lane is exact: Python integers, `fractions.Fraction`,
Gaussian rationals `Q(i)` as pairs of Fractions, the biquadratic field
`Q(sqrt(2), i)` as 4-tuples of Fractions, and GF(2) rows as 0/1 vectors.
There is **no floating point, no randomness, no wall clock, and no
sibling-lane import**. Bounded computations certify finite statements only.

Status labels: **replicated**, **replicated_with_qualification**,
**refuted**, **underdetermined**, **verified_corrected_post_remediation**.

---

## 0. Short verdict

Every recomputed exact certificate of both audited lanes agrees with the
committed values. Over the 30 audited claims the verdict ledger records
**20 replicated, 10 replicated_with_qualification, 0 refuted, 0
underdetermined**, plus 1 verified post-remediation correction note for
`round17_isospectral`. No arithmetic, profile, rank, cocycle, scan, invariant,
interval, big-integer or unitary discrepancy was found.

Recorded non-material discrepancies (D1-D6), qualifications (Q1-Q9) and open
risks (R1-R7) are listed in Section 6. The most substantive audit findings
are qualifications rather than errors:

* the rank-only spectral-point classification (`R17SPEC3-01`) is
  proof-schema sound and certified only for `k = 3` and `k = 4`; full rank of
  the achievable constraint vectors for general `k` is asserted, not proved;
* class-K complex-conjugation invariance (`R17FOUR2-09`) is sound, but the
  quantum-functional case is standard prior art and the `T_lq`/laminar clause
  rests on external structure;
* the non-LU to non-GL restriction upgrades (`R17FOUR2-06`, `R17FOUR2-12`)
  depend on the 1-uniform rigidity lemma (re-proved here) and on balance;
* the exotic lane's `Twisted_Z2xZ2` pair uses the alternating (coboundary)
  cocycle that `R17FOUR2-02` proves LU-equivalent to the trivial tensor, so
  its "LU status open" pair note is superseded (no separation was claimed);
* the claim/notes prose for pointwise max/min quotes intermediate profile
  vectors that differ from the lane's own committed data (conclusions
  unchanged).

Bounded novelty search supports the lanes' modest incremental novelty with no
priority overclaim; conjugation invariance of CVZ quantum functionals is prior
art, and adjacent unrefereed AI-generated packets exist that are not relied on.

---

## 1. Startup verification and sources

A `web_search` call was executed before any lane file edit:
provider `openai`, response id **`my0cvkd1zo5umg`**. Additional searches
`my0cxgsmkc2eel` (ALP HTML), `my0cy64g7vnmh8` (VZ/BCFLN/CVZ/SDW/Rather),
`my0cyk2iz3ku07` (classical/supporting references), `my0cz7a2ynugza` and
`my0czjpkj3butb` (bounded novelty) are recorded in
`results.json: additional_searches`.

| source | version | verified items | not independently verified |
|---|---|---|---|
| CVZ | arXiv:1709.07851v3, JAMS 36(1) 31-79 | Example 1.4, Definition 3.16, Theorem 3.24, Corollary 3.31 | Def 3.3/3.14, Lemmas 3.2/3.6, Thm 2.4/3.35 |
| ALP | arXiv:2604.01386v2 (FOCS 2026, 27 Sep 2026) | full HTML: Thm 1.1/Cor 8.7, Thm 1.2/Cor 8.8, Cor 1.8/Thm 3.9, Lemma 3.19, Prop 3.21, Prop 1.9/Thm 3.22 (min(p,q)>2(sqrt p+sqrt q)), Thm 8.11 | none of the cited items |
| BCFLN | arXiv:2604.18283v2 (18 Sep 2026) | Prop 3.2, Claim D.3, Remark D.4 | Def 4.1, Prop 4.3, Thm 3.14 |
| VZ | arXiv:2611.34664v1 (25 Nov 2026) | contractibility; interval values; [4, 2^omega] at <2,2,2>; Delta(W) = [3*2^{-2/3}, 2] | full proof text |
| SDW | arXiv:2601.21553v2 (2 Oct 2026) | Theorem 1.1 (F_theta = zeta^theta) | Cor I.2, Thm I.3 |
| AL26 | arXiv:2605.21738v2 | metadata only | Theorems 1.2/1.3 |
| 2503.22633 | arXiv:2503.22633v1 | metadata/context | no theorem used |
| Verstraete et al. | quant-ph/0109033, PRA 65 052112 (2002) | nine SLOCC families | not used as theorem |
| Rather et al. | arXiv:2212.06737v2, PRA 108 032412 (2023) | Eq.(21) LU invariant; P_16(theta) = 8(29+3 cos theta) | Thm 1-2 full text |
| Goyeneche-Zyczkowski | arXiv:1404.3586, PRA 90 022316 (2014) | Theorem 2 | Eq.(9) |
| Alder-Strassen | TCS 15(2) 201-211 (1981) | metadata, lower bound 2 dim A - t(A) | proof text |
| Strassen/Winograd/Shitov | 1969 / 1971 / 2019 | rank(MM_2) = 7; seven-term decomposition re-verified exactly | Shitov 2019 proof |
| STR88 / WZ26 | Crelle 384 (1988) / book | not fetched | Prop 3.3, Eq 3.10, Cor 6.6-6.8; WZ Thm 4.16 |
| Houlberg packet | Zenodo DOI 10.5281/zenodo.25205987 v1.1.0 | caution only | everything |
| Hexagon | arXiv:2612.05054v1 (20 Dec 2026) | adjacent novelty context (AI-generated, unchecked) | everything |

ALP theorem numbering was verified against the v2 HTML text: Corollary 1.8
(asymptotic commutative rank is a minimization of spectral points, via
Theorem 3.9), Proposition 1.9 (informal; Theorem 3.22: for `d >= 4` the
asymptotic spectrum of `d`-mode tensors has points beyond the quantum
functionals, proof assuming `min(p,q) > 2(sqrt p + sqrt q)` and giving
`min_{phi in Z cap Q} phi(T_{p,q}) = ACR_{({3,4})}(T_{p,q}) = 2(sqrt p + sqrt q)`),
Lemma 3.19 (`ACR_{({3,4})}(T_{p,q}) = 2(sqrt p + sqrt q)`), Proposition 3.21
(`ACR_{1,2}(T_{p,q}) = min_rho 2(p^rho + q^{1-rho})`), Theorem 8.11
(`ACR(T) = min_rho zeta^{(rho,1-rho,0)}(T)` over any field), Theorem 1.1 /
Corollary 8.7 (edge support functionals universal over every field).
BCFLN Claim D.3 was confirmed as `E^theta(U_2) >= 3/2 t + (1-t) =
1 + t/2 > 1` with Remark D.4 noting order dependence (the reverse product
vanishes). VZ26 was confirmed to give `[4, 2^omega]` at `<2,2,2>` and
`Delta(W) = [3*2^{-2/3}, 2]`.

---

## 2. Independent recomputation methodology

Everything is recomputed with this lane's own code (`core.py`), never by
importing a sibling lane:

* **Exact bipartition profile (Gaussian tensors).** For a labelled cut
  `A | A^c`, the sparse flattening is built over the nonzero rows/columns;
  identical patterns are grouped with multiplicities and the exact identity
  `K = G diag(m)` (with `G` the Gram matrix of distinct patterns) carries
  exactly the nonzero spectrum of `M M^dagger`. Rank is exact Gauss-Jordan
  over `Q(i)`; the characteristic polynomial is Faddeev-LeVerrier over `Q(i)`;
  flatness is tested by `K^2 = (tr K / rank) K` (rigorous for the Hermitian-up-
  to-similarity compression) and confirmed by the exact characteristic
  polynomial `x^{s-r}(x-c)^r` whenever the compressed dimension is at most 20.
* **Integer-tensor profile.** Same construction with fraction-free integer
  rank, exact `r G^2 = tr G` flatness test and (for compressed dimension at
  most 20) the characteristic-polynomial confirmation.
* **Fields.** `Q(i)` pairs of Fractions for the fourparty lane; integers and
  Fractions for the exotic lane; `Q(sqrt(2), i)` 4-tuples for the D4/Q8
  Fourier unitaries; GF(2) 0/1 rows for the cocycle/gauge spaces.

One internal bug was caught by cross-checking during development (a
non-normalised pivot in the first Fraction rank routine); it was fixed before
any artifact was written and all affected values were recomputed. The final
integers in `results.json` are the post-fix recomputations and agree with the
audited lanes.

---

## 3. Recomputation of `round17_fourparty_nonflat`

### 3.1 Twisted order-4 pair and cocycle enumeration (claims 01-08, 13)

*Coboundary and LU map.* `alpha(a,b) = (-1)^{a1 b2 + a2 b1}` satisfies
`alpha(a,b) = f(a) f(b) f(a+b)` with `f(a) = (-1)^{a1 a2}` for all 16 pairs,
and the diagonal unitary `(D_f, D_f, D_f, I_4)` maps `T_trivial` exactly to
`T_alternating` (entrywise on all 16 support terms).

*Twisted group algebras.* `q_alt`: symmetric structure constants, centre
dimension 4, and the four characters `(1, s1, s2, omega(1,2) s1 s2)` verify
all 16 products, so the algebra is `C^4`. `q_pauli = a1 b2`: non-symmetric
constants, centre dimension 1, and the explicit Pauli assignment
`e_1 -> X, e_2 -> Z, e_3 -> XZ` verifies all 16 products with matrix-basis
rank 4, so the algebra is `M_2(C)`. (The generic character form uses
`omega(1,2)`: `+1` for the trivial cocycle and `-1` for the alternating one.)

*Profiles.* All 14 labelled cuts of `T_trivial`, `T_alternating`, `T_pauli`
agree, including full characteristic polynomials: singletons and 3|1 cuts
rank 4 flat `1/4`; the aligned `2|2` cut `{01}|{23}` rank 4 flat `1/4`;
the crossing `{02}|{13}`, `{03}|{12}` rank 16 flat `1/16`. All cuts are flat,
balanced, concise and connected; the aligned cut has rank `4 < 16`, so the
tensor is **not** maximal-rank flat. Support 16 gives rank `<= 16` and the
crossing flattening rank 16 gives rank `>= 16`, hence exact tensor rank =
border rank = 16; all 16 normalised `+-1` cocycles share one labelled profile
and have max cut rank 16.

*Partial transpose.* `rho_{01}` partial-transposed on party 1 has rank 4
(`T_trivial`, `T_alternating`) and 16 (`T_pauli`) with distinct characteristic
polynomials. Rank/charpoly transform by unitary similarity under local
unitaries (with `U_1^*` on party 1) and are unchanged by nonzero scalars.

*Cocycle enumeration.* The normalised `+-1` 2-cocycle equations over `F_2`
have exactly 16 solutions; the `+-1` local-diagonal gauge space
`{f(a)+g(b)+l(a+b)}` has `F_2` rank 8; the 16 cocycles fall into 8 classes of
size 2; the partial-transpose invariant splits them 8/8 (four classes rank 4,
four classes rank 16); there are exactly two `F_2` coboundaries (zero and
`q_alt`); `T_trivial` and `T_alternating` share a class and `T_pauli` is in a
different class.

*Rank sums.* `(4*2 + 2 + 4 + 4)/7 = 18/7` uniform over the seven
bipartitions, `(2 + 4 + 4)/3 = 10/3` uniform over the three `2|2` cuts and
`2` uniform over the four singletons.

### 3.2 Non-flat rectangle pair (claims 09-14)

*Balance lemma.* For each party the two bit-value classes have disjoint
"other-bit" supports, so all single-party off-diagonal coherences vanish; the
two independent diagonal equations give `|c0|^2 = |c3|^2` and
`|c1|^2 = |c2|^2`. Checked equivalent to the four singleton-cut balance
conditions for all 4096 states of the Gaussian cap.

*Pair.* `T = (1+i, 1, 1, 1+i)`, `conj(T) = (1-i, 1, 1, 1-i)`: matched complete
labelled profile; balanced, concise, connected; the three `2|2` cuts are
non-flat with ranks 2, 4, 4 and unnormalised characteristic polynomials
`x^2 - 6x + 5` and `x^4 - 6x^3 + 13x^2 - 12x + 4` (normalised eigenvalues
`5/6, 1/6` and `1/3, 1/3, 1/6, 1/6`); exact tensor rank = border rank = 4 for
both (support 4 upper bound, `02|13` flattening rank 4 lower bound).

*Degree-(3,3) invariant.* `I_pi(T) = 42 + 4i`, `I_pi(conj T) = 42 - 4i`;
`I_pi(conj T) = conj(I_pi(T))`; scaling `T -> (1+i)T` multiplies by
`|1+i|^6 = 8`; the rational orthogonal `Q = [[3/5,-4/5],[4/5,3/5]]` and the
diagonal phase unitary `diag(i,1)` on party 0 both leave `I_pi` invariant.
Invariance under `U(2)^{tensor 4}` follows because each party anyway pairs
each of its three upper indices bijectively with one lower index, so the sum
factorises into `sum_x U_{a x} conj(U_{b x}) = delta_{ab}`. The nonzero
imaginary part rules out `conj(T) = lambda (x U_i) T`; by 1-uniform rigidity
`T` and `conj(T)` are not GL-equivalent and are restriction-incomparable.

*Scans.* Rectangle cap `{0, +-1, +-i}`: 4096 combinations, 1024 balanced,
6 matched-B classes (256, 256, 128, 128, 128, 128), 4 non-flat, 4 separated
(2 non-flat): the `42 +- 4i` class of size 256 splits 128/128, the second
non-flat class splits by real `I_33` 12 vs 96 (PT rank 4 for all). Symmetric
cap `{-1,0,1}`: 242 combinations, 38 balanced, 6 classes (20, 4, 4, 4, 4, 2),
5 non-flat, 0 non-flat separated, one all-flat class of size 20 split into 4
invariant profiles; the counts are unchanged when the PT characteristic
polynomial is added to the invariant key.

### 3.3 Analytic audit (claims 06, 08, 09, 16, 17)

The 1-uniform restriction rigidity lemma is re-derived: if `S = (x A_i) T`
with all `A_i` invertible and both `T, S` balanced then
`A_i A_i^dagger = (Tr(A_i A_i^dagger)/d_i) I`, so `A_i` is a nonzero scalar
times a unitary; hence for balanced tensors restriction is equivalent to LU
up to scalars, and non-LU implies non-GL and restriction-incomparability. The
flat matched-pair evaluation is correctly scoped: all-theta equality for the
lower quantum functional, laminar equality for the upper functional, and
maximal-rank flatness for crossing upper equality (consistent with the Wave-3
refutation of the unqualified crossing-upper claim). Complex conjugation
`C(T) = conj(T)` is additive, multiplicative, preserves restriction and fixes
unit tensors; it preserves cut ranks and Gram spectra, bijects local
invertible filters and leaves the (real) Schur-Weyl projectors and Schur-Weyl
entropies unchanged, so class K is blind on complex-conjugate pairs. The
scope warning (no assertion for exotic points outside K) is appropriate.

---

## 4. Recomputation of `round17_spectral_exotic`

### 4.1 Axioms and rank-only classification (claims 01-02)

Cut-rank axiom certificates were recomputed on the same catalogue with
identical counts: 9 normalisation, 300 multiplicativity, 300 additivity,
378 restriction-monotonicity checks over 126 restriction pairs (plus the
`k = 4` subset: 7 normalisation, 63 multiplicativity, 63 additivity, 385
restriction checks, all passing).

Rank-only classification: the `k = 3` profiles of
`|000>+|011>`, `|000>+|101>`, `|000>+|110>` are `(1,2,2), (2,2,1), (2,1,2)` in
mask order `(1,3,5)`; the three pairwise constraint vectors `(p_i-p_j)(q_i-q_j)`
span `Q^3`; and the formal polynomial identity
`(c.p)(c.q) - c.(p box q) = -sum_{i<j} c_i c_j (p_i - p_j)(q_i - q_j)` was
verified under `c_1 + c_2 + c_3 = 1` by exact symbolic expansion. For `k = 4`
the fourteen tensors (two diagonal units, the twisted tensor, three Bell-pair
products, `T1_m1`, `OA_plus`, two and four party permutations) give 14
distinct profile vectors and rank 21/21 for the constraint matrix on the 21
pairwise products `c_i c_j` (66 of the 91 profile pairs have a nonzero
constraint vector). Hence the only rank-only universal spectral points are the
cut-rank points, **for `k = 3` and `k = 4`**.

### 4.2 Pointwise operations and algebra functionals (claims 03-04)

Geometric mean: `phi_cubed` values `4, 8, 48`; `(159/100)^3 = 4.019679 > 4`
gives `(4^{1/3}+2)^3 < 12 + 6*(159/100)^2 + 12*(159/100) = 462486/10000 < 48`,
so additivity fails. Pointwise max: profiles `[3,2,2]` and `[2,2,3]`, product
`[6,4,6]` (max 6 != 9), direct sum `[5,4,5]` (max 5 != 6). Pointwise min:
`[2,3,3]` and `[3,3,2]`, product `[6,9,6]` (min 6 != 4). Sum (`4` on `<2>_3`,
`4` vs `9` on the product), product (`9` vs `4` under direct sum, `4 != 2` on
`<2>_3`), convex combination (`2` vs `9/4`) and inverse (`1/2 > 1/4` on the
verified restriction `(pi x pi x pi) M_2 = <2>_3`) all fail at least one
axiom. Note D1: the claim/notes prose quotes different intermediate vectors
(`(2,3,2)`, `(6,6,4)`, `(5,5,4)`; `(3,2,3)`, `(6,6,9)`) than the committed
data; the conclusions are identical.

Algebra functionals: `C^2 (x) C^3 = C^6` and `M_2 (x) M_2 = M_4` (after the
explicit local basis permutation swapping `j_1` and `i_2`) are verified tensor
identities; `t` fails monotonicity on `(pi x pi x pi) M_2 = <2>_3` (`2 > 1`);
`AS(A) = 2 dim A - t(A)` gives `AS(M_2) = 7`, `AS(M_4) = 31 != 49 = 7*7`;
`S(A) = sum of block degrees` passes normalisation, additivity and
multiplicativity with `S(M_2) = 2 < 4 = Q~(M_2)`, so monotonicity fails
nonconstructively as labelled.

### 4.3 Finite value witnesses and ALP witness (claims 05-06)

`U_2^4`: all seven cuts rank 2 flat -> value `[2,2]`. `W`: profile ranks
`(2,2,2)`, support antichain `{(0,0,1),(0,1,0),(1,0,0)}`; the polynomial
identity `((e_1+eps e_2)^{x3} - e_1^{x3})/eps = W + eps B + eps^2 e_2^{x3}` is
verified coefficientwise (eps^0 cancels identically, eps^1 equals `W`, eps^2
support `{(0,1,1),(1,0,1),(1,1,0)}`, eps^3 support `{(1,1,1)}`), giving
`R~(W) = 2`; `(1889/1000)^3 < 27/4 < (1890/1000)^3` and
`(19/10)^3` strictly between `27/4` and `8`. `M_2`: all cuts rank 4 flat.
`theta -> F^theta(W)` is continuous on the connected simplex with minimum
`3*2^{-2/3}` at the uniform point and maximum `2` at the vertices, so the
image is exactly `[Q~(W), R~(W)]` and every value at `W` is attained by a CVZ
quantum functional.

ALP witness: `T_{36,25}` has dims `(63,63,63,63)`, support 122, ranks
`[63,122,52,63,74,63,63]` on masks `(1,3,5,7,9,11,13)`, is flat only at mask 3
(`1/122`) and is not balanced. `min(36,25) = 25 > 22 = 2(6+5)` and the exact
big-integer comparisons `(519/100)^25 < 6^23 < (520/100)^25` and
`(568/100)^25 < 5^27 < (569/100)^25` give
`2(36^{23/50} + 25^{27/50}) < 2*(520+569)/100 = 1089/50 < 22`, hence
`ACR(T_{36,25}) < 22 = min over the quantum/support class`. The prior
`(3^12, 2^12)` witness gives `2(81+256) = 674 < 1586 = 2(729+64)` at
`rho = 1/3` with `4096 > 1586`.

### 4.4 Declared pairs, D4/Q8 LU, collapse (claims 07-11)

Six pairs rebuilt independently; all profiles equal and all balanced; ranks
match the claim exactly (`[4,4,4]`, `[4,16,16,4,16,4,4]`,
`[8,8,20,8,8,8,8]`, `[8,8,8,2,4,4,4]`, the 15-cut `T1_m2` list,
`[4,4,16,4,16,4,4]`); uniform flat lower-quantum exponents `20/7`, `16/7`,
`8/3`, `18/7` and singleton-uniform exponent `2` reproduced; twisted pair
`R~ = 16` (support 16 and crossing flattening rank 16). D4/Q8: group axioms
hold; the exact `Q(sqrt(2), i)` Fourier unitaries `U_D4`, `U_Q8` and
`U = U_Q8^dagger U_D4` are unitary and `(U^{tensor 4}) T_D4 = T_Q8` on all
512 entries (0 mismatches); the crossing cut has rank 20 and is non-flat.
Collapse: 48/48 finite cut-rank multiplicativity checks; twisted squares have
support 256 and max cut rank 256 (`16^2`). D4/Q8 also gives an all-spectral-
point equality by LU.

### 4.5 Analytic audit (claims 01, 05, 09, 10, 11)

The rank-only proof schema is sound: additivity of `F` on the profile monoid
extends to a group homomorphism on its Grothendieck group inside `Z^m`, hence
to a linear functional `c.x`; normalisation gives `sum c_i = 1`; multiplicativity
is exactly `-sum_{i<j} c_i c_j (p_i - p_j)(q_i - q_j) = 0`; if the achievable
constraint vectors span `R^{C(m,2)}` then all `c_i c_j` vanish and one
`c_i = 1`. The only gap is the general-`k` spanning assertion (certified for
`k = 3, 4`). The `M_2` reduction (separator from `Delta_4` iff `omega > 2`)
follows from `[Q~(M_2), R~(M_2)] = [4, 2^omega]` and `phi(Delta_4) = 4`. The
tensor-power collapse and sub-semiring criteria are sound; the real-vs-complex
and interval-family clauses depend on the cited extension theorems.

---

## 5. Isospectral post-remediation correction

`experiments/round17_isospectral` was verified at HEAD: `claims.tsv` row 12
states the coboundary, the `C^4` algebra, the LU equivalence and the
correction of the prior `M_2(C)` label together with the separate genuine
Pauli `M_2(C)` class; `data/results.json: twisted_family` carries
`cocycle_algebra = "C^4 (alternating cocycle is a coboundary via
f(a)=(-1)^{a1 a2}; LU-equivalent to trivial)"`, an `honest_note` recording the
correction, `complete_labelled_profiles_equal = true` and
`eq21_invariant_trivial = eq21_invariant_cocycle = 256` with
`eq21_separates = false`; `notes.md` states the correction ("`C^4`, NOT
`M_2(C)`; corrected by Wave-4 `R17FOUR2-02/03`"). The committed twisted
canonical profile ranks `(4,4,16,16,4,4,4)` match this lane's recomputation,
and the recomputed coboundary/LU/C^4/Pauli-`M_2`/partial-transpose (4 vs 16)
certificates agree with `R17FOUR2-02..06`. The only remaining `M_2(C)` strings
in the isospectral artifacts are the correct `C[D4] = C[Q8] = C^4 + M_2(C)`
statements and the correction notes.

---

## 6. Registers

### 6.1 Discrepancy register

* **D1 (documentation).** `R17SPEC3-03` prose (and notes Sec. 4.2) quotes
  intermediate pointwise max/min profiles `(2,3,2)`/`(6,6,4)`/`(5,5,4)` and
  `(3,2,3)`/`(6,6,9)`; the lane's own `results.json` and the recomputation give
  `[2,2,3]`/`[6,4,6]`/`[5,4,5]` and `[3,3,2]`/`[6,9,6]`. Value-level
  conclusions (`6 != 9`, `5 != 6`, `6 != 4`) are unchanged.
* **D2 (cross-lane metadata).** The exotic lane's `Twisted_Z2xZ2` pair is the
  alternating-cocycle pair, which `R17FOUR2-02` proves LU-equivalent to the
  trivial tensor; the exotic lane's "LU status open" note is superseded. No
  separation is claimed in either direction; the blindness is stronger (exact
  LU).
* **D3 (metadata).** Exotic `claims.tsv` uses bare ids `01..12` while the
  manifest prefix is `R17SPEC3-` (root `claims.tsv` registers them as
  `R17SPEC3-01..12`); root `claims.tsv` registers the fourparty claims as
  `R17FOUR2-R17FOUR2-01..18` (doubled prefix) while the lane file uses
  `R17FOUR2-01..18`.
* **D4 (documentation).** The `k = 4` constraint certificate is reported as
  shape `[91, 21]`; 91 = C(14,2) profile pairs, 66 with a nonzero constraint
  vector; rank 21/21 either way. The general-`k` statement is certified only
  for `k = 3, 4`.
* **D5 (source verification).** Some listed theorem numbers were not
  independently fetched (CVZ Def 3.3/3.14, Lemmas 3.2/3.6, Thm 2.4/3.35; BCFLN
  Def 4.1/Prop 4.3/Thm 3.14; GZ Eq.(9); AL26 2605.21738v2; WZ26 Thm 4.16;
  STR88 Prop 3.3). SDW's theorem is `Theorem 1.1` in the paper; the lane
  writes `Theorem I.1`.
* **D6 (benign).** No arithmetic, profile, rank, cocycle, scan, invariant,
  interval, big-integer or unitary discrepancy was found.

### 6.2 Qualification register

* **Q1.** `R17SPEC3-01` rank-only classification: certified for `k = 3, 4`;
  general `k` unproved.
* **Q2.** `R17FOUR2-09` conjugation invariance: quantum-functional case is
  prior art (Zuiddam thesis Sec. 1.2); the `T_lq`/laminar clause is asserted
  via external structure.
* **Q3.** `R17FOUR2-06/12` non-LU -> non-GL upgrades use the 1-uniform
  rigidity lemma and balance.
* **Q4.** `R17FOUR2-16` scoped no-go relies partly on cited prior-lane
  certificates (order-8 group facts, Bell-lift construction).
* **Q5.** `R17SPEC3-05/09/10` depend on external theorems (VZ26 interval,
  Q~(MM_2) = 4, R~(MM_2) = 2^omega; STR88 Prop 3.3 / WZ Thm 4.16).
* **Q6.** `R17SPEC3-06` is a single-tensor minimization-set statement with a
  nonconstructive external separator; no matched-B separation.
* **Q7.** `R17SPEC3-04` `S(A)` obstruction is nonconstructive; explicit
  monotonicity witness open.
* **Q8.** Scanned classes are not claimed to be single local orbits; no-go
  statements stay inside declared finite families.
* **Q9.** All bounded certificates are finite; asymptotic statements are
  symbolic or cited.

### 6.3 Open-risk register

* **R1.** Sibling runners were not re-executed (they would overwrite target
  artifacts); determinism is inferred from canonical JSON, manifest SHA-256
  matches and the lanes' own rebuild tests.
* **R2.** 2026 preprints (ALP, BCFLN, VZ, SDW, AL26) are unrefereed; ALP
  Theorem 3.22 is nonconstructive.
* **R3.** Adjacent unrefereed AI-generated items exist (Houlberg packet
  claiming a four-party matched-Schmidt-spectrum family with non-flat `2|2`
  cuts; Hexagon arXiv:2612.05054v1); not relied on, and no priority claim can
  be robust to them.
* **R4.** Class-K blindness on the non-flat conjugate pair is structural; an
  exotic separator outside K is not excluded.
* **R5.** `omega > 2` and `R~(U_3) > 3` remain open.
* **R6.** General-`k` rank-only classification open; the `k = 4` certificate
  is a spanning set, not a census.
* **R7.** Novelty verification is a bounded query-based search.

### 6.4 Underdetermined findings

Whether any exotic spectral point outside K separates the non-flat conjugate
pair or the flat `T_trivial/T_pauli` pair; and what the exotic lane's
"twisted" pair would have been had the Pauli cocycle been used (the genuine
non-LU Pauli pair is certified separately in `R17FOUR2-04..06`).

---

## 7. Verdict ledger

`results.json: verdict_ledger` has 31 rows: 18 for
`round17_fourparty_nonflat`, 12 for `round17_spectral_exotic`, and 1
correction note for `round17_isospectral`. Tallies: 20 replicated, 10
replicated_with_qualification, 0 refuted, 0 underdetermined, 1
verified_corrected_post_remediation. Each row records the basis with the
recomputed certificate or the audited proof step; the qualification reasons
are those of Section 6.2.

---

## 8. Novelty (bounded)

A query-based search found **no prior source** for (i) the rank-only
classification of universal spectral points, (ii) class-K complex-conjugation
blindness for a non-flat matched-profile four-party pair, or (iii) the exact
partial-transpose separation of the trivial and Pauli `Z_2 x Z_2` cocycle
tensors. Prior art was found for: conjugation invariance of CVZ quantum
functionals (Zuiddam thesis Sec. 1.2); the Pauli `M_2(C)` projective
representation and the coboundary status of the alternating sign choice
(standard); geometric-mean spectral constructions via the greatest spectral
point below a pointwise geometric mean (Hexagon arXiv:2612.05054v1, unrefereed
AI-generated, consistent with geometric means themselves failing additivity);
and a claimed four-party matched-Schmidt-spectrum family with non-flat `2|2`
cuts (Houlberg packet, unrefereed). The lanes' modest incremental novelty
claims are supported; no broad priority is claimed and none should be.

---

## 9. Determinism, hygiene and no-substitution

* Own lane: canonical JSON (sorted keys, 2-space indent, trailing newline);
  `core.py` imports only the standard library (`ast`, `fractions`, `hashlib`,
  `itertools`, `json`, `pathlib`, `typing`, `math.gcd` inside one function);
  zero float or complex literals; no RNG/clock/subprocess.
* Sibling lanes read as data only: `pathlib` bytes/text reads and
  `json.loads`; no `experiments.round17_*` imports anywhere in this lane.
* Target artifacts: results SHA-256 equals each manifest value, every source
  hash matches, claims tables parse cleanly, statuses are within the allowed
  label set, manifests' `claim_count` equals the table row count.
* The audited commit `0a5948d...` is recorded statically (no git subprocess
  and no wall clock), so re-running this lane reproduces `results.json`
  byte-for-byte on the same tree.

---

## 10. Test coverage

`tests/test_round17_wave4_audit.py` checks: manifest hashes and schema;
own claims ledger; summary and checks all passing; startup web search and
sources; audited target manifests, claim schema and static hygiene; the
verdict ledger (31 rows, tallies); the discrepancy, qualification, open-risk
and underdetermined registers; direct calls to the recomputation routines
(twisted order-4, non-flat pair, both scans, gauge axioms, rank-only
classification, operations, algebra functionals, finite values + ALP, six
pairs, D4/Q8 exact LU, collapse, isospectral correction); the recorded values
in `results.json`; the no-substitution audit (0 own float literals, no
forbidden or sibling imports); and a deterministic rebuild of `results.json`
equal to the committed bytes.

## 9. Post-audit target remediation (after Wave-4 integration)

Target lanes were repaired after this audit: `round17_spectral_exotic` corrected
the pointwise max/min witness profiles to match committed data
((3,2,2)/(2,2,3), product (6,4,6), direct sum (5,4,5); min (2,3,3)/(3,3,2),
product (6,9,6)), updated the alternating twisted Z2xZ2 pair LU note to cite
R17FOUR2-02 (LU-equivalent via coboundary; Pauli cocycle non-LU via
R17FOUR2-04..06), documented the k=4 constraint shape [91,21] with 66 nonzero
rows, and corrected the SDW citation to Theorem 1.1 (cited as I.1 in earlier
notes); `round17_fourparty_nonflat` likewise corrected the SDW theorem wording;
`tools/build_claims.py` no longer double-prefixes already-prefixed claim IDs,
so root claims are R17BALADV-01..12, R17FOUR2-01..18, R17W3AUD-01..12,
R17W4AUD-01..12. Audit lane results/claims/notes refreshed; no arithmetic,
profile, rank, cocycle, scan, invariant, interval or unitary discrepancy was
found in either audited lane.
