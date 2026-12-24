# Round-18 Wave-4 lane `round18_spectral_exotic2` — exotic spectral candidates beyond class K: exact evaluation and sharp no-gos

Owner: `round18-spectral-exotic2` · round 18 · claim prefix `R18SPX2-` ·
directory `experiments/round18_spectral_exotic2/` ·
runner `python3 -m experiments.round18_spectral_exotic2.run_all` ·
tests `python3 -m pytest -q tests/test_round18_spectral_exotic2.py`.

Owned paths only: `experiments/round18_spectral_exotic2/**` and
`tests/test_round18_spectral_exotic2.py`.  Committed sibling lanes are read as
committed text only and are never imported, executed or edited.  All lane
arithmetic is exact: Python `int` and `fractions.Fraction`; no floats, RNG,
wall clock, third-party library or sibling-lane import occurs in any owned
module.  Bounded computations have declared caps and certify finite facts
only.

**Startup primary-literature verification (before any lane file was written).**
`web_search` response id: **`my0y4ci7hvnert`** (Koszul/Young flattenings,
Landsberg–Ottaviani, Strassen support functionals and edge functionals).
`fetch_content` response id: **`my0yfs23v5xghw`** (arXiv:1510.00886v2 abstract,
Guan, Flattenings and Koszul Young flattenings).  Exact source versions, URLs,
DOIs and theorem/definition labels are in Section 8 and in
`data/results.json.checks.sources_and_status`.

Status labels: **proved** (argument here plus exact certificates),
**independently reproduced** (external statement with exact provenance),
**refuted** (explicit exact counterexample), **open / conjectural**.

---

## 0. Short verdict

The lane attacks the campaign target "construct genuinely new universal
spectral points beyond class K/support/rank-only points, or prove sharp no-gos"
by evaluating, in-lane and exactly, four candidate families on
`T_trivial, T_pauli, K4, OA_plus, OA_minus, M2, Delta_4, T_sk, S_prime`:
representation-theoretic (Koszul flattening ranks), algebraic/matroid
(commutator span, 111-algebra, Cayley hyperdeterminant, column-matroid basis
count, slice-space maxrank/ncrank), polynomial/invariant and
regularised/moment rank-product candidates.

**No new universal spectral point is constructed and no spectral separator of
any matched-B pair is obtained.**  New exact contributions:

1. **Exact Koszul flattening ranks on the declared catalogue (new).**  For
   `p <= 3` and exact rational arithmetic:
   - 3-party: `M2 K1=16` vs `Delta_4 K1=12`; `T_sk K1=9` vs `S_prime K1=8`;
     units `K1(<r>_3)=r(r-1)` (2, 6, 12 for `r=2,3,4`).
   - 4-party grouped `(A,B,C)=(leg0,leg1,(leg2,leg3))`: `K1(T_trivial)=12`
     vs `K1(T_pauli)=16`; `OA_plus=OA_minus=[4,16,24,16]`; `K4=16`.
   These are GL-invariant algebraic separators of the matched-spectrum pairs
   `M2/Delta_4`, `T_sk/S_prime` and `T_trivial/T_pauli` at canonical
   representatives; they are refuted as spectral points by exact axiom
   failures: raw `K1` fails normalization (`K1(<4>_3)=12 != 4`), additivity
   (`K1(W3 (+) Tx)=12 != 4`) and multiplicativity (`K1(W3 (x) W3)=6 != 4`);
   the unit-normalised candidate `phi_K=(1+sqrt(1+4K1))/2` fails
   multiplicativity (`phi_K(W3)=2`, `phi_K(W3 (x) W3)=3 != 4`).
2. **Exact primary-slicing commutator and 111-algebra data.**  Commutator
   dimensions: `T_trivial 0, T_pauli 6, K4 6, OA ± 15, M2 3, Delta_4 0,
   T_sk 3, S_prime 2`.  111-algebra dimensions: `M2 1, Delta_4 4, T_sk 1,
   S_prime 1, <2>_3 2, W3 2, Tx 3`.  Exact no-gos: `commutator_dim` is not
   GL-invariant (`<2>_3` under `I ⊗ [[1,1],[1,2]] ⊗ I`: `0 -> 1`);
   `k111_dim` is not monotone (`<2>_3 <= M2` via exact coordinate selection,
   but `2 > 1`).
3. **Exact slice-space operator no-go re-verified in-lane.**  `dim_W` is a
   class-K gauge point; `maxrank` and `ncrank` are normalized, monotone and
   additive but fail multiplicativity (`(1,1) -> 2` on `W_row ⊗ W_col`);
   Derksen–Makam `maxrank <= ncrank < 2 maxrank` holds on all rows;
   `T_sk` attains `ncrank/maxrank = 3/2` via an explicit rank-6 `d=2`
   blow-up.
4. **Polynomial and matroid candidate no-gos (exact).**  Cayley
   hyperdeterminant: `Det(<2>_3)=1`, `Det((2I⊗I⊗I)<2>_3)=16`, `Det(W3)=0`,
   and the GL law `(det A)^2` is verified exactly; the candidate
   `phi_Det=1+|Det|^{1/4}` passes dim-2 unit normalization but fails GL
   invariance/monotonicity (`2 -> 3` on `<2>_3` and its invertible image
   `(2I⊗I⊗I)<2>_3`).  Column-matroid basis count for the `W3` flattening is
   `2` and becomes `5` after an invertible shear, proving GL-variance.
5. **Moment/regularisation no-go re-verified.**  `M^theta` is normalized,
   monotone and multiplicative but fails additivity for mixed theta:
   exact `sqrt(108) > 10 = 2 + 8` on `<2>_4 (+) T_trivial` with
   `theta = 1/2 delta_{mask3} + 1/2 delta_{mask5}`.  Rank-product and
   max-flattening regularisations are fixed points; support size fails
   monotonicity (`2 -> 8`).
6. **Complete evaluation and no-go ledger.**  All nine targets are balanced
   and all-cuts-flat; class K is blind on the four matched-spectrum pairs
   `T_trivial/T_pauli`, `OA_plus/OA_minus`, `M2/Delta_4`, `T_sk/S_prime`.
   Positive separations are exactly by the non-spectral invariants listed
   above; `OA_plus/OA_minus` remains blind for all computed in-lane
   invariants.  Honest open ledger and residual risks are preserved.

---

## 1. Definitions, fields, hypotheses and caps

- **Tensor** `(dims, supp)`: legs with positive integer dimensions and a
  finite support dict of nonzero exact rational amplitudes; global nonzero
  scaling is irrelevant to all stated invariants.
- **Primary schemes**: 4-party `(row, col, fixed) = (0, 1, (2, 3))`;
  3-party `(row, col, fixed) = (1, 2, (0,))`.  Slice space `W(T)` is the
  exact `Q`-span of slice matrices.
- **Universal spectral point** (CVZ Section 1.1): map `phi` on `k`-tensors
  with (S1) `phi(<r>_k)=r`; (S2) `S <= T => phi(S) <= phi(T)`;
  (S3) `phi(S (x) T)=phi(S)phi(T)`; (S4) `phi(S (+) T)=phi(S)+phi(T)`.
  Immediate consequence: spectral points are invariant under invertible
  local maps and homogeneous of degree 0.
- **Complete labelled bipartite spectrum**: normalized reduced-density
  spectra `rho_b = G_b / tr(G_b)` on every canonical bipartition; exact
  signature is `(rank, flatness, charpoly(G_b/tr))`.  Raw unnormalized Gram
  charpolys differ when norms differ (`M2` norm² 8 vs `Delta_4` norm² 4),
  while normalized spectra agree.
- **Class K**: cut-rank gauge points `R_b`, minimum cut rank, and rank
  product `M^theta = prod_b R_b^{theta_b}` which equals every laminar
  lower/upper quantum functional and every Strassen/SDW support functional
  on all-cuts-flat tensors.
- **maxrank / ncrank**: Derksen–Makam Definition 1.3 (`rk(X)`);
  Fortin–Reutenauer / IQS Definition 1.1 formula
  `ncrank(W) = n - max{c : exists c-shrunk U}` and blow-up characterization
  `max_d rk(W{d})/d`.
- **Commutator span**: `dim span{[X,Y] : X,Y in W}`; **111-algebra**
  `{(X,Y,Z) : X._A T = Y._B T = Z._C T}` (Landsberg Definition 7.3 /
  Theorem 7.4).
- **Koszul flattening** `K_p(T): Lambda^p A tensor B* -> Lambda^{p+1} A tensor C`
  (Landsberg–Ottaviani; Landsberg Section 2.4.1).
- **Cayley hyperdeterminant** on 2×2×2 tensors (degree 4), generating the
  `SL_2^3` invariant ring (Bremner–Hu).
- **Fields**: `Q` for every exact certificate (`int`, `Fraction`); `C` only
  for quoted functional statements.
- **Caps** (`results.json.parameters.caps`): 9 catalogue tensors; charpoly
  Gram max dim 16 (4-party) / 9 (3-party); greedy maxrank witness scan;
  blow-up `d <= 2`; Koszul `p <= 3` and dims `<= 4` direct (grouped C dim
  16); column-matroid ground set `<= 8` columns and basis enumeration cap
  5000; at most 6 matroid GL maps tried.  Bounded computations certify finite
  facts only.

---

## 2. Catalogue, matched spectra and class-K values

All values exact (`data/results.json: checks.catalog_profiles_and_class_k`).

| tensor | dims | supp | canonical ranks | flat all | balanced |
|---|---|---|---|---|---|
| `T_trivial` | 4^4 | 16 | `[4,4,16,4,16,4,4]` | yes | yes |
| `T_pauli` | 4^4 | 16 | `[4,4,16,4,16,4,4]` | yes | yes |
| `K4` | 4^4 | 16 | `[4,4,16,4,4,4,4]` | yes | yes |
| `OA_plus` | 4^4 | 16 | `[4,16,16,4,16,4,4]` | yes | yes |
| `OA_minus` | 4^4 | 16 | `[4,16,16,4,16,4,4]` | yes | yes |
| `M2` | 4^3 | 8 | `[4,4,4]` | yes | yes |
| `Delta_4` | 4^3 | 4 | `[4,4,4]` | yes | yes |
| `T_sk` | 3^3 | 6 | `[3,3,3]` | yes | yes |
| `S_prime` | 3^3 | 6 | `[3,3,3]` | yes | yes |

Matched complete labelled spectra (normalized `rho_b` charpoly, rank,
flatness): `T_trivial/T_pauli` equal on the 7 canonical 4-party masks;
`OA_plus/OA_minus` equal; `M2/Delta_4` equal on all masks 1..7 (raw Gram
charpolys differ because norms differ); `T_sk/S_prime` equal on all masks
1..7.  `K4` is distinct from `T_trivial`.

Class-K flat values (canonical nontrivial masks): `T_trivial=T_pauli`
`262144^(1/7)`, `OA_plus=OA_minus` `1048576^(1/7)`, `K4` `65536^(1/7)`,
`M2=Delta_4` `64^(1/3)=4`, `T_sk=S_prime` `27^(1/3)=3`; minimum cut rank is
`4` on the 4-party/4-dimensional targets and `3` on `T_sk/S_prime`.
Class K is blind on all four matched pairs.

---

## 3. Slice-space operator invariants and multiplicativity no-go

`data/results.json: checks.slice_operator_axioms_and_witnesses`.

| tensor | dim W | maxrank | ncrank | commutator dim |
|---|---|---|---|---|
| `T_trivial` | 4 | 4 | 4 | 0 |
| `T_pauli` | 4 | 4 | 4 | 6 |
| `K4` | 4 | 4 | 4 | 6 |
| `OA_plus` | 16 | 4 | 4 | 15 |
| `OA_minus` | 16 | 4 | 4 | 15 |
| `M2` | 4 | 4 | 4 | 3 |
| `Delta_4` | 4 | 4 | 4 | 0 |
| `T_sk` | 3 | 2 | 3 | 3 |
| `S_prime` | 3 | 3 | 3 | 2 |

Derksen–Makam `maxrank <= ncrank < 2 maxrank` holds on every row; `T_sk`
attains `ncrank = 3` via an explicit `d=2` blow-up matrix of exact rank 6.

**Axiom audit.** `dim W` is normalized, GL-invariant, monotone,
multiplicative and additive (class-K gauge point).  `maxrank` and `ncrank`
are normalized, GL-invariant, monotone and additive but fail
multiplicativity: `W_row=span{E00,E01}` and `W_col=span{E00,E10}` each have
`(dim W, maxrank, ncrank)=(2,1,1)`, while `W_row (x) W_col` has
`(4,2,2)` with an explicit rank-2 element (coeffs `(1,1,1,-1)`; support rows
`{0,1}`, cols `{0,2}`) and 2-shrunk subspace `U=Q^4` (`dim WU=2`).  Hence
both are new monotone invariants but not universal spectral points.

Monotonicity proof: for a declared-scheme restriction the slice space
satisfies `W(S) subset A_row W(T) A_col^T`; rank cannot increase under
constant left-right multiplication, giving `maxrank(S)<=maxrank(T)`.
For ncrank use monotonicity under inclusion/left-right multiplication in the
blow-up characterization.

---

## 4. Commutator span and 111-algebra no-go

`data/results.json: checks.commutator_111_and_algebra_no_go`.

- Exact coordinate selection `keeps = [[0,1],[0,3],[0,1]]` restricts `M2`
  to `<2>_3` exactly.  `k111_dim("<2>_3") = 2 > 1 = k111_dim(M2)`: the
  111-algebra dimension is not restriction-monotone.
- On `<2>_3`, the invertible filter `I ⊗ [[1,1],[1,2]] ⊗ I` (det 1) moves
  the commutator dimension from `0` to `1`: commutator dimension is not
  GL-invariant, hence not monotone and not a spectral candidate.
- Nevertheless both separate matched-spectrum canonical representatives:
  `T_trivial/T_pauli` (`0` vs `6`), `M2/Delta_4` (`3` vs `0`;
  111 `1` vs `4`), `T_sk/S_prime` (`3` vs `2`).  No spectral claim is made.

---

## 5. Koszul flattening family (representation-theoretic candidates)

`data/results.json: checks.koszul_representational_family`.  Exact ranks for
`K_p: Lambda^p A tensor B* -> Lambda^{p+1} A tensor C`.

3-party direct:

| tensor | dims | `K_0` | `K_1` | `K_2` | `K_3` |
|---|---|---|---|---|---|
| `M2` | 4,4,4 | 4 | 16 | 16 | 4 |
| `Delta_4 = <4>_3` | 4,4,4 | 4 | 12 | 12 | 4 |
| `T_sk` | 3,3,3 | 3 | 9 | 3 | – |
| `S_prime` | 3,3,3 | 3 | 8 | 3 | – |
| `<3>_3` | 3,3,3 | 3 | 6 | 3 | – |
| `<2>_3` | 2,2,2 | 2 | 2 | – | – |
| `W3` | 2,2,2 | 2 | 2 | – | – |
| `Tx` | 2,2,2 | 2 | 2 | – | – |

4-party grouped `(A,B,C)=(leg0, leg1, (leg2,leg3))`, dims `(4,4,16)`:

| tensor | `K_0` | `K_1` | `K_2` | `K_3` |
|---|---|---|---|---|
| `T_trivial` | 4 | 12 | 12 | 4 |
| `T_pauli` | 4 | 16 | 16 | 4 |
| `K4` | 4 | 16 | 16 | 4 |
| `OA_plus` | 4 | 16 | 24 | 16 |
| `OA_minus` | 4 | 16 | 24 | 16 |

Swapped-leg grouping `(leg1,leg0,(2,3))` gives `K_1(T_trivial)=12`,
`K_1(T_pauli)=16`.  `K_0` is the corresponding flattening rank (class-K
gauge value).  Separations: `M2/Delta_4` `16/12`, `T_sk/S_prime` `9/8`,
`T_trivial/T_pauli` `12/16`; `OA_plus/OA_minus` equal on every `K_p`;
`K4` equals `T_pauli` on grouped `K_p`.

**Axiom failures (exact).**
- Raw `K_1`: normalization fails (`K_1(<r>_3)=r(r-1)`: 2, 6, 12 for
  `r=2,3,4`; so `<4>_3` gives 12 ≠ 4); additivity fails
  (`K_1(W3 (+) Tx)=12 != 2+2=4`); multiplicativity fails
  (`K_1(W3 (x) W3)=6 != 2*2=4`).
- Unit-normalized `phi_K = (1+sqrt(1+4K_1))/2`: gives `2,3,4` on
  `<2>_3,<3>_3,<4>_3` and hence passes unit normalization, but fails
  multiplicativity: `phi_K(W3)=2`, `phi_K(W3 (x) W3)=3 != 4` (exact integer
  comparison; no float used).  Additivity is not certified because
  multiplicativity is already refuted.

`K_p` is natural under invertible local maps, so rank `K_p` is GL-invariant;
monotonicity under singular restrictions is not claimed or needed for the
no-go.

---

## 6. Polynomial, invariant and matroid candidates

`data/results.json: checks.polynomial_and_matroid_candidates`.

- **Cayley hyperdeterminant on 2×2×2**: `Det(<1>_3)=0`, `Det(<2>_3)=1`,
  `Det(W3)=0`, `Det((2I⊗I⊗I)<2>_3)=16`.  Exact GL law check:
  `Det((A⊗B⊗C)T)=(det A det B det C)^2 Det(T)`, with `det(2I)=4` giving
  factor `16`.  The invariant ring is generated by `Det` (Bremner–Hu,
  arXiv:1106.5068v1, Bremner–Bickis–Soltanifar, cited), so no polynomial invariant beyond `Det` adds
  data on `2×2×2`.
- Candidate `phi_Det(T) = 1 + |Det(T)|^{1/4}`: values `1` on `<1>_3`, `2` on
  `<2>_3`, and `1+2 = 3` on `(2I⊗I⊗I)<2>_3`; it passes normalization on
  dim-2 units but fails GL invariance/monotonicity because `<2>_3` and its
  invertible local image are mutual restrictions while the values are `2`
  and `3`.
- **Column-matroid basis count**: flatten `W3` across party 0 -> `2×4`
  matrix of rank 2 with column pattern (one loop, two parallel columns, one
  free column): basis count `2`.  After the invertible leg-1 shear
  `[[1,1],[0,1]]` (all determinants 1) the basis count is `5`.  Hence the
  invariant is not GL-invariant and not a spectral candidate.  (The
  evaluation-matroid refutation is committed `R18COMP` text, not re-run.)

---

## 7. Moment rank products, regularisation and evaluation ledger

`data/results.json: checks.moment_rank_products_and_regularization` and
`checks.evaluation_and_nogo_ledger`.

- **Flat evaluation.**  All nine targets are all-cuts-flat, so every laminar
  lower/upper quantum functional and every complex support functional
  (SDW26 Theorem 1.1) evaluates to `prod_b R_b^{theta_b}`, determined by the
  rank vector.  Matched pairs have identical flat values.
- **`M^theta` axiom audit.**  Normalized, monotone and multiplicative
  (verified on `W3 (x) Tx` profiles); additivity fails for every mixed
  `theta`.  Exact witness: `theta = 1/2 delta_{mask3} + 1/2 delta_{mask5}`,
  `<2>_4` squared rank product `4`, `T_trivial` `64`, direct sum
  `<2>_4 (+) T_trivial` ranks `(6,18)` giving squared product `108`:
  `M^theta(A+B)=sqrt(108) > 10 = 2+8 = M^theta(A)+M^theta(B)` because
  `108 > 100`.  Uniform-over-all-7-cuts `theta` is non-laminar for `k=4`
  and is not a universal spectral point (BCFLN Theorem 3.14, cited).
- **Regularisation.**  Flattening ranks are exactly multiplicative, so
  rank-product regularisation is a fixed point; max-flattening
  regularisation is a fixed point too (its multiplicativity failure witness
  is committed `R18SPF` text, not recomputed).  Support size fails
  monotonicity: `(A⊗A⊗A)<2>_3` with `A=[[1,1],[0,1]]` has support `8 > 2`.

**Pair ledger (all matched pairs have no universal spectral separator in
this lane):**

| pair | matched complete labelled spectra | class-K equal | exact invariants separating (non-spectral) |
|---|---|---|---|
| `T_trivial/T_pauli` | yes | yes | commutator dim `0/6`; grouped Koszul `K1 12/16` |
| `OA_plus/OA_minus` | yes | yes | none in-lane (committed degree-4 LU invariant 256/208 cited text) |
| `M2/Delta_4` | yes | yes | commutator `3/0`; Koszul `K1 16/12`; 111 `1/4` |
| `T_sk/S_prime` | yes | yes | maxrank `2/3`; commutator `3/2`; Koszul `K1 9/8` |
| `T_trivial/K4` | no | no | commutator `0/6`; Koszul `K1 12/16` |

**No-go ledger N1–N8.**  N1 no new spectral point or spectral matched-pair
separator; N2 slice operator split; N3 commutator/111 no-go; N4 Koszul
no-go; N5 polynomial/matroid no-go; N6 moment/regularisation no-go; N7 all
separations are by non-spectral invariants; N8 exact `Q` arithmetic and
declared finite caps only.

**Open ledger.** `omega > 2`; spectral separator of `T_trivial/T_pauli` or
`OA_plus/OA_minus`; spectral status of regularised lower quantum functional
for laminar non-singleton `theta`; whether Koszul ranks are
restriction-monotone under singular maps; complete classification beyond
tested families; `T_sk` vs `S_prime` spectral separation; exact asymptotic
intervals and coherent `Q~(T_pauli)`; source `P_E` and full 4-party
classification.

---

## 8. Sources (exact versions, URLs, theorem/definition labels)

| id | source | used statements |
|---|---|---|
| CVZ18 | Christandl–Vrana–Zuiddam, arXiv:1709.07851v3; JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996 | Section 1.1 axioms; Example 1.4 gauge points; Prop. 1.6; Thm 3.24, 3.30; Cor. 3.31, 5.7 |
| VZ26 | Vrana–Zuiddam, arXiv:2611.34664v1 (25 Nov 2026) | interval theorem; Section 1 non-multiplicativity of `Q~,R~`; Thm 2.4/6.8; factorisation `<2,2,2>=<2,1,1>⊗<1,2,1>⊗<1,1,2>` |
| BCFLN26 | Botero–Christandl–Fraser–Leigh–Nieuwboer, arXiv:2604.18283v2 (18 Sep 2026) | Lemma 2.17; Prop. 3.2; footnote 10; Thm 3.14; Claim D.3 |
| ALP26 | Alman–Li–Pratt, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026 | Thm 1.1 edge/support universal; Prop. 1.9 / Thm 3.22 higher-mode spectral point |
| SDW26 | Sakabe–Dogan–Walter, arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026 | Thm 1.1 `F_theta(t)=zeta^theta(t)` over C; flat-evaluation consequence |
| DM18 | Derksen–Makam, Linear Multilinear Algebra 66(6) (2018) 1069–1084, DOI 10.1080/03081087.2017.1337058, arXiv:1606.06701v1 | Def. 1.3 maxrank; Def. 1.9 ncrank; Ex. 1.6 skew rank-6 blow-up; Prop. 1.11 |
| IQS17 | Ivanyos–Qiao–Subrahmanyam, ITCS 2017 LIPIcs 67, DOI 10.4230/LIPIcs.ITCS.2017.55, arXiv:1512.03531v6 | Def. 1.1 c-shrunk subspace; Fortin–Reutenauer formula |
| LO12 | Landsberg–Ottaviani, arXiv:1111.4567; Ann. Mat. Pura Appl. (2013), DOI 10.1007/s10231-011-0238-6 | Koszul flattenings; secant-variety equations context |
| LANDBOOK | Landsberg, Geometry and Complexity Theory, Cambridge Studies 97 (2017), Section 2.4.1 | `T^A: A⊗B* -> Λ²A⊗C` Koszul construction |
| GUAN16 | Guan, arXiv:1510.00886v2 (3 Jun 2016), fetched id `my0yfs23v5xghw` | Koszul/Young flattening terminology and border-rank lower-bound role |
| BREMMER12 | Bremner–Bickis–Soltanifar, arXiv:1106.5068v1; LAA 437(1) (2012) 94–112, DOI 10.1016/j.laa.2012.01.037 | Cayley hyperdeterminant degree 4 generates `SL_2^3` invariants |
| LANDSBERG22 | Landsberg, Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11, DOI 10.13137/2464-8728/34006 | Definition 7.3 / Theorem 7.4 111-algebra |
| SIBLINGS | committed `round18_operator_matroids`, `round18_geometry_monotones`, `round18_spectral_frontier`, `round18_geometry_compression` | read as committed text only; never imported or edited |

Quote SHA-256 hashes for the exact snippets used are stored in
`data/results.json.checks.sources_and_status.quote_hashes`.  **Novelty
comparison (no priority overclaim):** all named spectral frameworks,
maxrank/ncrank, 111-algebra, Cayley determinant and Koszul/Young flattening
tools are external.  This lane adds exact Koszul `K_p` ranks and axiom
failures on the declared catalogue, exact 4-party commutator data, the exact
Cayley-Det and column-matroid no-go certificates, and the in-lane
evaluation/no-go ledger.

---

## 9. Reproducibility and honest limitations

```bash
python3 -m experiments.round18_spectral_exotic2.run_all
python3 -m pytest -q tests/test_round18_spectral_exotic2.py
```

- 9 checks (`sources_and_status`, `catalog_profiles_and_class_k`,
  `slice_operator_axioms_and_witnesses`, `commutator_111_and_algebra_no_go`,
  `koszul_representational_family`, `polynomial_and_matroid_candidates`,
  `moment_rank_products_and_regularization`, `evaluation_and_nogo_ledger`,
  `primary_sources_novelty_and_risks`); 0 failures; runner ~2 s.
- `data/results.json` deterministic (sorted keys, indent 2, trailing newline,
  ints/strings/lists/dicts/bools only; rationals stored as strings);
  `manifest.json` records `results_sha256`, `results_bytes` and source
  hashes for `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
  `notes.md`, `claims.tsv` and the test file.
- **Limitations / residual risks.**  2026 preprints are unrefereed and used
  as context; Koszul ranks are finite exact certificates on declared
  representatives and no restriction-monotonicity theorem is proved;
  maxrank upper bounds are ambient/structural; ncrank uses an explicit `d=2`
  blow-up only for `T_sk`; commutator dimensions are slicing/basis
  dependent; column-matroid enumeration is capped at 4 columns; bounded scans
  certify finite facts only and are never promoted to asymptotic theorems.
  No new spectral point and no matched-B spectral separation is claimed.

---

## Post-audit kron_tensor correction (coordinator, from round18_heterodox5)

`core.kron_tensor` originally indexed `a*b` instead of mixed-radix `a*d2+b`.  With the corrected index, `K1(W3 tensor W3)=12` (not 6), `phi_K(W3 tensor W3)=(1+sqrt(1+48))/2=4=2*2`, and the old `phi_K=3!=4` multiplicative-failure witness is invalid.  Raw `K1` still fails normalization (`12!=4` on `<4>_3`), additivity (`K1(W3+Tx)=12!=4`) and multiplicativity (`12!=4` on `W3 tensor W3`).  `phi_K` normalization on units is true; its multiplicativity is not refuted/uncertified.  All other Koszul ranks and the no-spectral-point conclusions are unchanged.
