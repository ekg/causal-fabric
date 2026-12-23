# Round-17 Wave-6 lane `endpoint_exact` — exact asymptotic endpoints of the declared balanced matched-`B` pairs

Owner: `round17-endpoint-exact` · round 17 · claim prefix `R17EXACT-` ·
directory `experiments/round17_endpoint_exact/` · test file
`tests/test_round17_endpoint_exact.py`.

Commands:

```bash
python3 -m experiments.round17_endpoint_exact.run_all
python3 -m pytest -q tests/test_round17_endpoint_exact.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`,
Gaussian rationals `Q(i)` (pairs of `Fraction`), exact univariate
polynomials in a formal degeneration parameter `eps` over `Q(i)`, and GF(4)
support arithmetic. There is no floating point, no randomness, no wall clock
and no sibling-lane import in `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`. Bounded finite computations certify
finite identities and orderings only and never prove an unbounded or
asymptotic statement.

**Startup web-search verification.** `web_search` was executed before any
lane file was edited. Startup response ids: **`my0fx2v90glzpo`** and
**`my0fx9ucvts2ly`** (provider `openai`; queries on CVZ arXiv:1709.07851,
VZ arXiv:2611.34664, ALP arXiv:2604.01386, Strassen gauge points, W-state
asymptotic subrank, BCFLN arXiv:2604.18283). Follow-up response ids:
`my0fzbjhcsymtd`, `my0fzihgdoqfvc` (CVZ PDF fetch), `my0g2cbtptvmw2`,
`my0g3nkg8agrf6`, `my0g4xl1hapbrt`. Exact versions, URLs and theorem numbers
are in Section 8.

Status labels: **proved** (symbolic proof in these notes plus exact
certificates), **independently reproduced** (named external theorem with
exact version/theorem number and exact finite certificate), **conjectural**
(open problems only), **refuted** (unused).

---

## 0. Short verdict

This lane attacks the exact endpoints `Q~`, `R~` left open by Wave-5 for the
declared balanced matched-`B` pairs. It proves:

1. **Exact `R~(D4)=R~(Q8)=20`** (improving `[20,512]` to a single value) and
   the exact reduction **`Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8]`** (improving
   `[2,8]`), where `K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)>`
   is the four-party trace-of-four-matrices tensor with support 16, cut
   ranks `[4,4,16,4,4,4,4]`, `R~(K_4)=16` exact and `Q~(K_4) in [2,4]`.
2. **OA/AME phase pair:** an exact monomial box restriction
   `<3>_4 <= OA_plus` and `<3>_4 <= OA_minus` (new exact small
   certificate), hence single-copy `Q(OA_plus)=Q(OA_minus)=3` exactly and
   sharpened `Q~ in [3,4]` (improving `[2,4]`; `R~=16` exact both).
3. **Rectangle conjugate pair:** an exact formal Laurent/polynomial
   degeneration `T_rect -> W_4` and `T_rect_conj -> W_4` over `Q(i)`, where
   `W_4` is the four-party one-excitation tensor; using the external exact
   theorem `Q~(W_4)=4/3^(3/4)=2^{h(1/4)}` this sharpens
   `Q~(T_rect)=Q~(T_rect_conj) in [4/3^(3/4),2]` (improving `[1,2]`).
4. **Scoped no-go and honest negatives:** no declared balanced matched-`B`
   pair is proved to have different `Q~` or `R~`; no unconditional universal
   spectral point or GP1–GP7 price separator is produced. Monomial box
   restrictions cannot sharpen `T_trivial/T_pauli` beyond `Q~>=2` (exact
   translate-packing lemma `r<=2^n` for all `n`). Balanced polystability
   blocks any strict balanced degeneration of `T_rect` to `<2>_4`, so
   degeneration methods cannot prove `Q~(T_rect)=2`. Failure to construct a
   restriction is explicitly not treated as proof of equality.

---

## 1. Definitions, fields and conventions

- A `k`-tensor `T` is in `V_1 (x) ... (x) V_k`; restriction `S <= T` iff
  `S = (A_1 (x) ... (x) A_k) T` with linear maps `A_i`. Unit tensor
  `<r>_k = sum_{j=1}^r e_j^{otimes k}`. Tensor rank `R(T)`, subrank `Q(T)`,
  asymptotic rank `R~(T)`, asymptotic subrank `Q~(T)` as in CVZ.
- Universal spectral points `phi`: restriction-monotone, additive under
  direct sum, multiplicative under tensor product, normalized
  `phi(<r>_k)=r` (CVZ Section 1.2). Strassen/CVZ duality:
  `Q~(T)=min_phi phi(T)`, `R~(T)=max_phi phi(T)` (CVZ Proposition 1.6;
  STR88 Theorem 3.8). Degeneration monotonicity: if `S` is in the closure of
  the local-GL orbit of `T`, then `phi(S) <= phi(T)` for every universal
  spectral point `phi` (CVZ Remark 1.2), hence `Q~(S)<=Q~(T)` and
  `R~(S)<=R~(T)`.
- Flattening ranks `R_S` across every nontrivial bipartition `S|S^c` are
  universal spectral points (Strassen gauge points, CVZ Example 1.4 / STR88
  Eq. 3.10). Bipartitions: canonical masks with bit 0 set; `k=4` masks
  `1,3,5,7,9,11,13`.
- Singleton quantum functionals `F^theta` are universal spectral points
  (CVZ Theorem 3.30 and Corollary 3.31); for a balanced tensor
  (`rho_i = I_{d_i}/d_i` at every party) every singleton `theta` has value
  `F^theta(T)=prod_i d_i^{theta_i}`.
- Fields: exact certificates over `Q(i)` (and `Q`); symbolic spectral
  points over `C`. Caps (`results.json.parameters.caps`): 12 catalog
  tensors, 2 group tensors, 7 flattenings per profile, 4 box certificates,
   6 n=1 monomial searches, 2 degeneration certificates, 2 character-table
  verifications.

---

## 2. Theorem A — Wedderburn direct-sum identity and exact D4/Q8 endpoints

Let `G` be an order-8 group with group tensor
`T_G = sum_{abcd=e} |a,b,c,d>` on `C^8 (x) ... (x) C^8`. Let

`K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)> in (M_2(C))^{otimes 4}`,

the tensor of the four-linear form `tr(XYZW)` on `2 x 2` matrices (local
dims `(4,4,4,4)`).

**Theorem A.** For `G in {D4, Q8}` and every universal spectral point `phi`:

`phi(T_G) = 4 + phi(K_4)`.

Consequently `R~(D4)=R~(Q8)=4+R~(K_4)=20` exactly and
`Q~(D4)=Q~(Q8)=4+Q~(K_4) in [6,8]`.

*Proof.* By Maschke/Wedderburn, `C[D4] = C^4 (+) M_2(C)` and
`C[Q8] = C^4 (+) M_2(C)` (four 1-dimensional characters and the unique
2-dimensional irreducible representation; verified exactly in
`core.character_tables`/`character_orthogonality`: characters are
orthonormal, `sum_rho d_rho chi_rho = 8 delta_e`, and the 2-dimensional
irrep matrices span `M_2(C)` with exact rank 4). The Fourier/Wedderburn
change of basis `U in GL_8(C)` applied on all four parties sends `T_G` to
the block direct sum

`(U^{otimes 4}) T_G = (+)_{rho} T_rho`,

where each 1-dimensional block `T_rho` is a nonzero scalar multiple of the
unit tensor `<1>_4` on a 1-dimensional space and the 2-dimensional block is
`(1/4) K_4` in matrix-unit coordinates (local invertible change of basis
from the representation basis to matrix units). Universal spectral points
are invariant under local invertible maps and nonzero scalar multiples and
additive under direct sums, so

`phi(T_G) = 4 phi(<1>_4) + phi(K_4) = 4 + phi(K_4)`.

Taking `max_phi` and `min_phi` over universal spectral points gives the
endpoint formulas (CVZ Prop. 1.6). ∎

**Exact values for `K_4`.** `core.k4_tensor` has support 16 and exact
`Q(i)` flattening ranks `[4,4,16,4,4,4,4]` in mask order
`[1,3,5,7,9,11,13]`; all cuts are flat. Since max cut rank `16` equals
support size `16`, the rank/support squeeze (Wave-5 Theorem 1) gives
`R~(K_4)=R(K_4)=16`. A box restriction `<2>_4 <= K_4` (subsets
`[[0,1],[0,3],[0,3],[0,2]]`, verified exactly) gives `Q~(K_4)>=2`, while
min cut rank `4` gives `Q~(K_4)<=4`. Thus `Q~(K_4) in [2,4]` and the
endpoint reduction is exact.

**Finite certificates.** `results.json: d4_q8_endpoints` and `wedderburn`
record the exact profiles `D4`, `Q8`: ranks `[8,8,20,8,8,8,8]` with mask 5
non-flat, equal to `4 +` the `K_4` ranks; and the exact character/irrep
checks. The symbolic Wedderburn identity is not expanded as a 4096-entry
matrix; the finite checks certify the character data and the exact
cut-rank relation, while the identity itself is the symbolic proof above.

---

## 3. Theorem B — OA/AME phase pair: exact single-copy subrank and sharpened `Q~`

For `OA_plus = sum_{i,j in GF(4)} |i,j,i+j,i+omega j>` and `OA_minus` (the
same support with coefficient `-1` at `(0,0,0,0)`):

**Theorem B.** `<3>_4 <= OA_plus` and `<3>_4 <= OA_minus` over `Q`;
single-copy `Q(OA_plus)=Q(OA_minus)=3` exactly; and
`Q~(OA_plus), Q~(OA_minus) in [3,4]` (sharpening the Wave-5 interval
`[2,4]`), with `R~=16` exact for both.

*Proof.* Exact box certificate (`core.box_restriction_certificate`,
subsets `S_1=S_2=(0,1,2)`, `S_3=(1,2,3)`, `S_4=(0,1,3)`): the only support
terms inside `S_1 x S_2 x S_3 x S_4` are

`(0,2,2,3)`, `(1,0,1,1)`, `(2,1,3,0)`,

with coefficients `+1` in both `OA_plus` and `OA_minus`, and every chosen
basis vector appears exactly once on each leg. The coordinate maps sending
the chosen values to `e_1,e_2,e_3` therefore give `<3>_4` (the matching
coefficients are all 1). Restriction monotonicity of `Q~` gives
`Q~(OA) >= Q~(<3>_4)=3`.

Conversely, `<4>_4 <= OA_plus` would force every local map `A_i` to be
invertible (local dimension 4 equals `rank_i(<4>_4) <= rank(A_i) <= 4`),
making `OA_plus` locally GL-equivalent to `<4>_4` and forcing every cut rank
to equal 4; but the `2|2` cut `{0,1}|{2,3}` has rank 16. Hence
`<4>_4` is not a restriction and `Q(OA_plus)<=3`; with `<3>_4 <= OA_plus`,
`Q(OA_plus)=3`, and `Q~>=3`. The min cut rank is 4 (singleton cuts) and
every singleton quantum functional has value 4 (CVZ Thm 3.30/Cor 3.31), so
`Q~<=4`. The same argument applies to `OA_minus`. `R~=16` is exact because
max cut rank 16 equals support 16. ∎

**Exact n=1 monomial box search.** `core.max_monomial_box_n1` exhaustively
enumerates subset families (exact finite search, no optimisation). Results:
`T_trivial` 2, `T_pauli` 2, `OA_plus` 3, `OA_minus` 3, `K_4_trace4` 2,
`T_rect` 1 (no `<2>_4` box at all). This certifies that the new OA box is
the largest single-copy monomial box.

---

## 4. Theorem C — Rectangle pair: exact degeneration to `W_4` and sharpened `Q~`

Let `W_4 = |1000>+|0100>+|0010>+|0001>` be the four-party one-excitation
tensor. Externally (Christandl–Gesmundo–Zuiddam, arXiv:2212.01668v2,
Section 1 p. 3): `Q~(W_n) = n/(n-1)^((n-1)/n) = 2^{h(1/n)}`; for `n=4`,
`Q~(W_4)=4/3^(3/4)=2^{h(1/4)}`.

**Theorem C.** Over `Q(i)((eps))` there are invertible matrices
`A_1=A_2=A_3=[[1,1],[0,eps]]`, `A_4=[[1,-1],[0,-eps]]` such that, for
`T in {T_rect, T_rect_conj}`,

`(A_1 (x) A_2 (x) A_3 (x) A_4) T = eps * T_1 + O(eps^2)`

with `T_1` locally diagonal-equivalent over `Q(i)` to `W_4`. Hence `T_rect`
and `T_rect_conj` both degenerate to `W_4`, and

`4/3^(3/4) = Q~(W_4) <= Q~(T_rect) = Q~(T_rect_conj) <= 2`.

*Proof.* `core.rect_degeneration_certificate` expands the polynomial tensor
exactly in `eps` over `Q(i)`; the constant term vanishes identically
(`T_at_eps0_zero = true`) and the coefficient of `eps` has support
`{(0,0,0,1),(0,0,1,0),(0,1,0,0),(1,0,0,0)}` with coefficients

- for `T_rect` (`1+i` diagonal): `-2-i`, `-2-i`, `-i`, `-i`;
- for `T_rect_conj` (`1-i` diagonal): `-2+i`, `-2+i`, `i`, `i`.

All four coefficients are nonzero. Diagonal local maps (`d_{l,0}=1` and
`d_{l,1}` equal to the inverse coefficient of the unique term with a 1 in
leg `l`) send `T_1` exactly to `W_4` (verified in code). The `A_i` have
determinants `±eps`, so they are invertible over `Q(i)((eps))` and the
identity is a formal degeneration. Degeneration monotonicity of universal
spectral points (CVZ Remark 1.2) gives `Q~(W_4) <= Q~(T)`, and conjugation
invariance gives `Q~(T_rect_conj)=Q~(T_rect)`. The upper bound `Q~<=2`
comes from the min cut rank 2 and the singleton quantum functionals (value
2). Exact integer certificates bracket `7/4 < 4/3^(3/4) < 9/5`
(`7^4 * 27 = 64827 < 256^2 = 65536` and `9^4 * 27 = 177147 > 5^4 * 256 =
160000`). ∎

**No `<2>_4` restriction and no balanced degeneration.** `T_rect` has Q(i)
cut ranks `[2,2,4,2,4,2,2]` and support 4, so `R~(T_rect)=4` exact. Any
`<2>_4 <= T_rect` would force invertible local maps (target and source
local dims both 2, singleton rank 2) and hence all cut ranks equal 2,
contradicting rank 4; so `Q(T_rect)=1`. Both `T_rect` and `<2>_4` are
balanced (singleton marginals flat of rank 2); by the Kempf–Ness
polystability lemma (external GIT; Section 6) balanced tensors have closed
local-GL orbits, so `<2>_4` cannot be a degeneration of `T_rect` (their cut
profiles already show they are not GL-equivalent). Thus degeneration
methods cannot prove `Q~(T_rect)=2`; they can only yield lower bounds via
non-balanced limits such as `W_4`.

---

## 5. Theorem D — Monomial box packing for `T_trivial/T_pauli`

**Theorem D.** For every `n >= 1`, every monomial box restriction
`<r>_4 <= T_trivial^{otimes n}` (equivalently `T_pauli^{otimes n}`) satisfies
`r <= 2^n`.

*Proof.* The support code of `T_trivial^{otimes n}` is
`C_n = {(x,y,x+y,x+y) : x,y in F_2^{2n}}` (write GF(4)^n additively as
`F_2^{2n}`). A monomial box with coordinate sets `S_1,S_2,S_3,S_4` can give
a diagonal matching of size `r` only if `S_3=S_4=Z`, `S_1=A`, `S_2=B` and
the selected sums are `Z = {a_i+b_i}` with all other sums `a+b`
(`a in A`, `b in B`) outside `Z`.  If `a+b = a'+b'` with `a,a' in A`,
`b,b' in B`, then both pairs lie in the box and match to the same sum in
`Z`; injectivity of the matching forces `(a,b)=(a',b')`, hence `b=b'`.
Therefore the translates `A+b` (`b in B`) are pairwise disjoint in
`F_2^{2n}`.  There are `|B|` such translates of `A`, so
`|A| |B| <= 2^{2n}`, i.e. `r^2 <= 2^{2n}` and `r <= 2^n`. ∎

Consequently monomial boxes alone cannot raise the asymptotic subrank lower
bound for `T_trivial/T_pauli` above 2 (product boxes built from `<2>_4`
achieve `r=2^n`). Their interval remains `Q~ in [2,4]`, `R~=16` exact.

---

## 6. Theorem E — scoped no-go for balanced degenerations (GIT)

**Theorem E (external GIT; scoped).** Over `C`, a balanced `k`-tensor (all
one-party marginals equal to `I_{d_i}/d_i`) has moment map zero for the
local `GL` action and is polystable (Kempf–Ness), so its orbit in projective
tensor space is closed. If `T` and `S` are both balanced and `S` lies in the
closure of the local-GL orbit of `T`, then `S` is locally GL-equivalent to
`T`. In particular `<2>_4` is not a degeneration of `T_rect`.

*Scope caveat.* This is an external standard theorem (Kempf–Ness /
polystability; see also CVZ Remark 1.2 for degeneration). The finite
certificates check that `T_rect` and `<2>_4` are balanced and have different
cut profiles, not the GIT theorem itself. The no-go applies over `C` and
requires both tensors balanced.

---

## 7. Theorem F — pair endpoint ledger and no declared separator

Updated endpoint table (`results.json: endpoint_table`; 7 declared pairs):

| pair | arity | `Q~` | `R~` | endpoint difference |
|---|---|---|---|---|
| `Delta_4 / M_2` | 3 | `4 / 4` | `4 / 2^omega` | iff `omega>2` (open) |
| `Delta_3 / U_3` | 3 | `3 / 3` | `3 / [3,3931/1000]` | iff `R~(U_3)>3` (open) |
| `OA_plus / OA_minus` | 4 | `[3,4] / [3,4]` | `16 / 16` | only if `Q~` differs inside `[3,4]` (open) |
| `T_trivial / T_pauli` | 4 | `[2,4] / [2,4]` | `16 / 16` | only if `Q~` differs inside `[2,4]` (open) |
| `T_rect / T_rect_conj` | 4 | `[4/3^(3/4),2]` both (conj.) | `4 / 4` | impossible (equal `Delta`) |
| `T1_m / T2_m` | `m+3` | `2 / 2` | `[4*2^m,2^{omega+m}] / 4*2^m` | requires `R~(T1_m)>4*2^m`; implies `omega>2` |
| `D4 / Q8` | 4 | `[6,8] / [6,8]` (LU and `4+phi(K_4)`) | `20 / 20` exact | impossible (all spectral points equal) |

**Verdict.** No declared balanced matched-`B` pair has provably different
`Q~` or `R~`. Hence the exact-endpoint method yields no unconditional
universal-spectral-point separator and no unconditional GP1–GP7 price
separator on any declared pair. All interval pairs intersect; `D4/Q8` are
locally unitarily equivalent and now exact-equal endpoints; the rectangle
pair has identical `Delta` by conjugation invariance.

**Open reductions retained.** `Delta_4/M_2`: endpoint difference iff
`omega>2`. `Delta_3/U_3`: iff `R~(U_3)>3` (`omega>2` implies it by
Alman–Li Theorem 1.2). `D4/Q8`: exact `Q~` iff exact `Q~(K_4)` in `[2,4]`.
`T1_m/T2_m`: endpoint difference requires `R~(T1_m)>4*2^m`, implying
`omega>2`.

---

## 8. Sources with exact versions, URLs and theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018); J.
   Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996.
   <https://arxiv.org/abs/1709.07851>. Used: Theorem 1.1 (spectral theorem);
   Proposition 1.6 (`Q~=min phi`, `R~=max phi`); Example 1.4 / STR88 Eq.
   3.10 (gauge points = flattening ranks); Remark 1.2 (degeneration
   monotonicity); Theorem 3.30 (`E^theta=E_theta` for singleton `theta`);
   Corollary 3.31 (singleton `F^theta` universal spectral point); Corollary
   5.7 (asymptotic slice rank = min singleton quantum functionals); Section
   2.4 (support functionals spectral on oblique tensors).
2. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026).
   <https://arxiv.org/abs/2611.34664>. Used: Theorem 1.1 (`Delta(T)` is the
   closed interval `[Q~(T),R~(T)]`, spectrum path-connected); Theorem 6.8
   (= Theorem 1.9) laminar upper quantum functionals are spectral points
   (Wave-5 audit D5 correction).
3. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used: Theorem
   3.8 (`Q~=min`, `R~=max`); Eq. 3.10 (gauge points); Theorem 3.10 (field
   extension invariance); original text paywalled and cited via CVZ/VZ26.
4. **M. Christandl, F. Gesmundo, J. Zuiddam**, *A Gap in the Subrank of
   Tensors*, arXiv:2212.01668v2; SIAM J. Matrix Anal. Appl. (2023), DOI
   10.1137/22M1543276. <https://arxiv.org/abs/2212.01668>. Used: Section 1
   (p. 3), `Q(W_n^{boxtimes N})=2^{h(1/n)N-o(N)}`, i.e.
   `Q~(W_n)=n/(n-1)^((n-1)/n)=2^{h(1/n)}` (used for `n=4`).
5. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026).
   <https://arxiv.org/abs/2604.01386>. Used: Proposition 1.9 / Theorem 3.22
   (higher-mode spectral points outside grouped quantum functionals for
   `d>=4`) as scope boundary only; no values on declared pairs available.
6. **J. Alman, B. Li**, *Asymptotic Rank Speedup Theorems, Revisited*,
   arXiv:2605.21738v2 (CCC 2026, LIPIcs vol. 383). Used: Theorem 1.2
   (`R~(cw_2)=3 => omega=2`); Theorem 1.3 (`R~(cw_2)<3.931`).
7. **A. Botero, M. Christandl, T. C. Fraser, S. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2 (18
   Sep 2026). <https://arxiv.org/abs/2604.18283>. Used: Theorem 3.1,
   Theorem 3.14 (lower quantum functionals not spectral outside singleton
   regime); Wave-5 audit D5 correction noted.
8. **GIT polystability / Kempf–Ness**: standard Kempf–Ness theorem for
   reductive group actions; cited for Theorem E. Not re-proved here.

**Bounded novelty (no priority overclaim).** The audited literature supplies
spectral duality, quantum/support functionals, gauge points and the exact
`W_n` asymptotic subrank. This lane contributes: the Wedderburn direct-sum
identity `phi(T_G)=4+phi(K_4)` and exact `R~(D4)=R~(Q8)=20`; the reduction
`Q~(D4)=Q~(Q8)=4+Q~(K_4)` and the `K_4` profile; the exact `<3>_4` boxes
and `Q=3` for the OA pair; the exact `T_rect -> W_4` formal degeneration and
sharpened lower bound; the exact monomial-box packing lemma; and the scoped
no-go/ledger. No broad priority claim is made over CVZ/VZ/STR/CGZ/ALP.

---

## 9. Open ledger and honest negatives

**Open problems.** (1) `omega>2`; (2) `R~(U_3)>3`; (3) exact
`Q~(K_4) in [2,4]`, equivalently exact `Q~(D4)=Q~(Q8)=4+Q~(K_4)` in
`[6,8]`; (4) exact `Q~(OA_plus), Q~(OA_minus) in [3,4]` and whether they
differ; (5) exact `Q~(T_trivial), Q~(T_pauli) in [2,4]` and equality;
(6) exact `Q~(T_rect) in [4/3^(3/4),2]`; (7) exact
`R~(T1_m) in [4*2^m,2^{omega+m}]`; (8) exotic spectral points (ALP) values
on declared pairs; (9) exact `R(T1_m)` and `GP1–GP8` for `k>=4`.

**Honest negatives.** No declared pair endpoint separation; no unconditional
universal-spectral-point or GP1–GP7 price separator; no exact `Q~` inside
`[3,4]`, `[2,4]`, `[2,4]`, `[4/3^(3/4),2]` or `R~(T1_m)` inside its
interval; monomial box methods cannot sharpen `T_trivial/T_pauli` beyond 2;
balanced polystability rules out proving `Q~(T_rect)=2` by degeneration to
`<2>_4`; failure to construct a restriction is not endpoint equality.

---

## 10. Deterministic reproduction and test coverage

`python3 -m experiments.round17_endpoint_exact.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 hashes of the results
and of all owned source files (`__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`) plus
`tests/test_round17_endpoint_exact.py`. The test file checks:
schema/prefix/owner/round; the 16-claim ledger (9 columns, allowed
statuses, owner/round, numeric ids); no float / RNG / clock / numpy / scipy
/ sibling import in the lane modules and no float or `Fraction(` leakage in
`results.json`; manifest hashes against committed files; deterministic
rebuild equality with the committed JSON; and independent recomputation of
the tensor profiles, box certificates, monomial box search, character
orthogonality, Wedderburn cut-rank relation, rectangle degeneration
certificates, exact integer bracket, endpoint table and open ledger.
Bounded exact computations are finite certificates only and never promote a
finite check to an asymptotic theorem.
