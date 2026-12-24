# Round-18 lane `round18_algebraic_restriction` — asymptotic restriction-equivalence/separation of matched-profile four-party group-basis/cocycle tensors

Owner: `round18-algebraic-restriction` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18AR-` · directory `experiments/round18_algebraic_restriction/` ·
test file `tests/test_round18_algebraic_restriction.py` · base commit `3aad83f`.

Commands:

```bash
python3 -m experiments.round18_algebraic_restriction.run_all
python3 -m pytest -q tests/test_round18_algebraic_restriction.py
```

All central arithmetic is exact: Python `int` and `fractions.Fraction` over `Q`,
`Q(i)` pairs `(a,b)=a+b i`, and `Q(zeta_3)` pairs `(a,b)=a+b zeta_3` with
`zeta_3^2=-1-zeta_3`.  There is **no floating point, no randomness, no wall
clock, no third-party numerical library and no sibling-lane import** in
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Committed sibling lanes and root documents are read at most as
text for context; they are never imported or edited.  Bounded finite
computations with declared caps certify finite facts only; no finite computation
is promoted to an unbounded or asymptotic theorem.

**Startup web-search / fetch verification (executed before any lane file was
written).**  `web_search` response id: `my0ynzh61gvrju` (four queries:
CVZ asymptotic spectrum; Frobenius group determinant; tensor degeneration /
asymptotic spectrum; partial transpose LU invariants).  `fetch_content`
response ids: `my0ynyyde35lyb` (CVZ abstract), `my0yo1txclus5s` (Yamaguchi
group-determinant abstract), `my0yo2ejr7crty` (Zhang–Zhao–Li-Jost–Fei LU
invariants HTML), `my0yof471vqti1` (CVZ ar5iv HTML full text), `my0yoc0gjoew49`
(Yamaguchi arXiv:1405.1900v1 HTML full text).  One answer-mode fetch
(`https://arxiv.org/abs/1709.07851v3`) returned an empty model response and is
recorded as failed; the same definitions were obtained from the ar5iv HTML
fetch.  Exact versions, URLs, theorem labels and declared ASCII snippet SHA-256
hashes are in `data/results.json.primary_sources` and §12.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate agreeing with a
committed sibling value), **refuted** (explicit counterexample), **open**,
**negative**.  No priority over the cited literature or committed sibling lanes
is claimed.

---

## 0. Short verdict

1. **The matched-profile family and exact certificates are reconstructed.**
   All 12 declared records (`C4`, `F_2^2` trivial/Pauli, `F_2^3` trivial/k1,
   `F_2^4` trivial/k1/k2, `Z_3^2` trivial/nondeg, `D_4`/`Q_8` trivial) have
   exact group/cocycle certificates (associativity, inverses, normalised
   unit-modulus cocycle identity, 0 violations).  Every one of the 14 labelled
   cuts has exact Gram rank/flatness matching canonical ranks
   `[d, d, d^2, d, d^2, d, d]`, and each tensor is balanced, concise and
   connected.  Exact PT ranks at `n = 1` are `4,4,16,8,32,20,20,16,64,256,9,81`;
   exactly **11** matched-order pairs have differing PT rank and 2 pairs
   coincide (`C4` vs `F_2^2` trivial; `D_4` vs `Q_8`).
2. **A genuine GL^4 invariant: the slice-space determinant factor pattern.**
   Let `L(T) = span{M_c}` be the `d`-dimensional slice space for partition
   `{0,1}|{2,3}`, `M_c[a,b] = alpha(a,b) delta_{ab,c}`.  The homogeneous
   polynomial `D_T(M) = det(M)` on `L(T)` has irreducible-factor degrees,
   multiplicities, squarefreeness and perfect-power exponents invariant under
   local `GL` maps (up to scalar and invertible linear coordinate change).
   For trivial cocycles this is the Frobenius group determinant; for finite
   abelian bimultiplicative cocycles a column inversion/scaling reduction to the
   regular matrix of the inverse-cocycle twisted algebra gives the block
   product formula.  Exact probe identities (all 12 records) and symbolic
   degree-4 polynomial identities (`C4`, `F_2^2` trivial, `F_2^2` Pauli) pass.
   `D_T` is squarefree **iff** the twisted group algebra is commutative
   (abelian trivial cocycle): trivial records give products of `d` distinct
   linear factors, while `F_2^2` Pauli, `F_2^3` k1 and `F_2^4` k1 give products
   of distinct irreducible quadratics each squared, `F_2^4` k2 is a fourth
   power, `Z_3^2` nondeg is a cube, and `D_4`/`Q_8` give four linear factors
   times a squared irreducible quadratic.
3. **Single-copy restriction incomparability (rigorous, no balanced-rigidity
   assumption).**  For same-format tensors with full singleton flattening rank
   `d_i`, any restriction `S = (A_1 \otimes ... \otimes A_4) T` forces every
   `A_i` invertible.  Since the 11 determinant-pattern-distinct matched pairs
   cannot be GL equivalent, they are single-copy restriction-incomparable in
   **both** directions.  All 11 pairs are separated at `n = 1`; ten pairs are
   separated for **all** tensor powers by determinant squarefree/square
   persistence; `F_2^4` k1 vs k2 is separated at `n = 1` and all-`n` separation
   is left open.
4. **Refutation of the sibling balanced-rigidity lemma.**  The claim
   "balanced tensors plus invertible local `GL` maps imply each map is a scalar
   times unitary" is false: `GHZ_3` and `GHZ_4` are balanced (singleton
   marginals `I/2`) and are fixed by the invertible non-unitary local maps
   `diag(1,2)` on party 0 and `diag(1,1/2)` on party 1 (determinants `2` and
   `1/2`).  Consequently non-LU does **not** imply non-GL by that route, and the
   partial-transpose rank (an LU invariant) is not GL invariant: the explicit
   invertible diagonal filter `diag(1,2,1,1)` on party 2 or 3 changes PT rank of
   `T_{F_2^2,trivial}` from `4` to `16`.  This lane therefore uses the
   determinant GL invariant, not PT rank, for GL/restriction claims.
5. **Power structure and equal-copy separation.**  `T_{G,alpha}^{otimes n} =
   T_{G^n, alpha^{otimes n}}`; `L(T^{otimes n}) = L(T)^{otimes n}`; the
   twisted algebra tensor-powers to the tensor product algebra; support and
   crossing flattening rank are both `d^{2n}`, so `R = R_bar = R~ = d^2` for
   every record.  Exact power-2 checks: `T_{F_2^2,trivial}^{otimes 2} =
   T_{F_2^4,trivial}` and `T_{F_2^2,Pauli}^{otimes 2} = T_{F_2^4,k2}` (support
   256, exact coefficients), with PT ranks `16` and `256` matching PT rank
   multiplicativity.  Because equal-copy restriction `S^{otimes n} <=
   T^{otimes n}` is exactly GL equivalence at power `n`, the determinant
   invariants rule out equal-copy restriction equivalence for 11 pairs at
   `n = 1` and 10 pairs for all `n` (`F_2^4` k1/k2 all-`n` open).
6. **Directed same-format degeneration obstructions.**  Slice-determinant
   perfect-power exponents and maximum irreducible-factor multiplicities cannot
   decrease under same-format degeneration.  This obstructs 11 directed pairs,
   e.g. `T_{F_2^2,Pauli}` cannot degenerate to `T_{C4,trivial}` or
   `T_{F_2^2,trivial}`; `T_{F_2^4,k2}` cannot degenerate to trivial or k1;
   `T_{Z_3^2,nondeg}` cannot degenerate to trivial; `D_4`/`Q_8` cannot
   degenerate to `F_2^3` trivial; `F_2^3` k1 cannot degenerate to `D_4`/`Q_8`.
   Unobstructed directions are not asserted realizable.
7. **Standard asymptotic restriction remains open.  Class-K/Fourier/PT blind
   or non-monotone.**  All constructive CVZ spectral points are killed:
   gauge points equal `d` (all powers `d^n`), all lower quantum functionals
   `E_theta` equal gauge values on the all-cuts-flat profiles, `R~ = d^2`
   identical, and `Q~ in [1, d]`.  Any universal spectral point separation must
   come from `Q~` or an exotic non-class-K point; none is constructed.  Fourier
   supports are basis-dependent (all 16 `F_2^2` cocycles: distribution
   `{16:1, 64:9, 256:6}`, beta=0 LU class alone has `16,64,256`).  PT rank is
   LU-only.  Standard asymptotic restriction with `n+o(n)` copies (rectangular
   local maps between different formats) remains **open in both directions**
   for all 11 pairs; only exact reductions and finite verified
   non-equivalences are claimed.
8. **Negative/unseparated pairs preserved.**  `C4` trivial vs `F_2^2` trivial
   have identical squarefree determinant pattern, identical PT charpolys on all
   three `2|2` cuts and identical profiles; not claimed equivalent or
   separated.  `D_4` vs `Q_8` have identical determinant factor pattern, PT
   rank 20 and equal PT trace powers (`Tr M^2=512`, `Tr M^3=2560`);
   committed sibling text cites an LU equivalence (`round17_regular` via
   `round18_gauge_reformulation`) which is not reproved here.  No 4-party
   `omega` or coherent-endpoint claim is made.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]`.

- Parties `[4] = {0,1,2,3}`; labelled cut `A` = nonempty proper subset encoded
  by a 4-bit mask (14 masks).  Tensor:
  `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, ab, ab>`; the inverse-output
  convention `|a,b,ab,(ab)^{-1}>` differs by the party-3 permutation
  `g -> g^{-1}` (a unitary/permutation equivalence; profiles/PT ranks equal).
- **Balanced** (1-uniform): all singleton reduced states are `I_d/d`;
  **concise**: singleton flattening ranks equal `d`; **connected**: every
  nontrivial cut flattening rank exceeds 1.
- **Restriction**: `S <= T` iff `S = (A_0 \otimes ... \otimes A_3) T` with
  linear maps `A_i`.  `GL` equivalence requires all `A_i` invertible.
- **Asymptotic restriction** (CVZ): `S <=_asympt T` iff
  `S^{otimes n} <= T^{otimes (n+o(n))}`; equivalently in CVZ orientation
  `T^{otimes n+a(n)} >= S^{otimes n}` for a sequence `a(n) in o(n)`.
- **Universal spectral point** (CVZ Sec. 1.1–1.2): map `xi` on tensors that is
  normalised (`xi(<n>)=n`), restriction-monotone, tensor-multiplicative and
  direct-sum-additive.  `Q~ = min_xi xi`, `R~ = max_xi xi` (CVZ Prop. 1.6);
  gauge points `zeta_(i)(f) = dim V_i` (CVZ Example 1.4).
- **Fields**: `Q` (Fractions), `Q(i)` pairs, `Q(zeta_3)` pairs for the
  `Z_3^2` records; asymptotic statements over `C` via cited CVZ/Frobenius
  theorems.  No numerical optimisation or random sampling is used.
- **Slice space and determinant invariant**: for partition `{0,1}|{2,3}`,
  `M_c[a][b] = alpha(a,b)` if `a*b=c` else `0`, `L(T) = span{M_c}` (dimension
  `d`; each `M_c` is a monomial full-rank matrix), `D_T(M) = det(M)` for
  `M in L(T)` (homogeneous degree `d`, not identically zero).
- **Caps** (`results.json.parameters.caps`): 12 records, orders `4,8,9,16`,
  max support 256, 14 labelled cuts, Gram block size `<= 16`, direct PT matrix
  dimension `<= 64` (used only `d <= 8`), abelian PT blocks `<= 16`, PT
  charpoly degree `<= 16`, 5 nonzero determinant probe vectors per record,
  `F_2^2` cocycle enumeration over `2^9 = 512` bit assignments (16 valid),
  power-2 support 256.  Bounded finite computations certify finite facts only.

---

## 2. Exact group/cocycle models and all-cut profiles

Exact records (`core.make_records`):

| key | G | d | field | cocycle | algebra | block sizes |
|---|---|---|---|---|---|---|
| `T_C4_trivial` | `C_4` | 4 | Q | trivial | `C^4` | `[1,1,1,1]` |
| `T_F2_2_trivial` | `F_2^2` | 4 | Q | trivial | `C^4` | `[1,1,1,1]` |
| `T_F2_2_pauli` | `F_2^2` | 4 | Q | `q=a_0 b_1` | `M_2(C)` | `[2]` |
| `T_F2_3_trivial` | `F_2^3` | 8 | Q | trivial | `C^8` | `[1]^8` |
| `T_F2_3_k1` | `F_2^3` | 8 | Q | `q=a_0 b_1` | `M_2^{oplus 2}` | `[2,2]` |
| `T_D4_trivial` | `D_4` | 8 | Q | trivial | `C^4 + M_2` | `[1,1,1,1,2]` |
| `T_Q8_trivial` | `Q_8` | 8 | Q | trivial | `C^4 + M_2` | `[1,1,1,1,2]` |
| `T_F2_4_trivial` | `F_2^4` | 16 | Q | trivial | `C^{16}` | `[1]^{16}` |
| `T_F2_4_k1` | `F_2^4` | 16 | Q | `q=a_0 b_1` | `M_2^{oplus 4}` | `[2,2,2,2]` |
| `T_F2_4_k2` | `F_2^4` | 16 | Q | `q=a_0 b_1+a_2 b_3` | `M_4(C)` | `[4]` |
| `T_Z3_2_trivial` | `Z_3^2` | 9 | `Q(zeta_3)` | trivial | `C^9` | `[1]^9` |
| `T_Z3_2_nondeg` | `Z_3^2` | 9 | `Q(zeta_3)` | `q=a_0 b_1 mod 3` | `M_3(C)` | `[3]` |

For every record, `core.verify_group_and_cocycle` verifies over all `d^2`
pairs and `d^3` triples: associativity, unique inverse, normalised cocycle
(`alpha(0,b)=alpha(a,0)=1`), unit modulus
(`alpha * conj(alpha) = 1`) and the cocycle identity
`alpha(a,b) alpha(ab,c) = alpha(b,c) alpha(a,bc)`: **0 violations**.

For every record, `core.cut_gram_blocks` builds the exact Gram matrix of the
cut, decomposes it into connected components of the support graph (block sizes
at most `d = 16`), computes exact block rank and checks
`K^2 = (tr K / rank) K` with exact field arithmetic; `full_profile_report`
checks all 14 labelled cuts.  For all 12 records:

- canonical ranks on masks `[1,3,5,7,9,11,13]` equal
  `[d, d, d^2, d, d^2, d, d]`;
- all 14 cuts are flat with unnormalised eigenvalue `d^2/rank` (normalised
  `1/rank`);
- complement pair reciprocity is consistent;
- all records are balanced, concise and connected.

This independently reproduces the universal flat-profile theorem from
committed `round18_algebraic_sep` text for the declared records (and adds
explicit all-14-cut certificates here).

---

## 3. Slice-space determinant and the GL^4 invariant

### 3.1 Definition and GL invariance (proved)

For a record `(G, alpha)` and the `2|2` partition `{0,1}|{2,3}`, let
`M_c[a][b] = alpha(a,b)` if `ab=c`, else `0`, and `L(T) = span{M_c}`.
Every `M_c` is a monomial matrix with one nonzero per row and column, hence
invertible; `dim L(T) = d` (supports disjoint), and
`D_T(M) = det(M)` for `M = sum_c lambda_c M_c` is a nonzero homogeneous
degree-`d` polynomial on the `d`-dimensional space `L(T)`.

Under local invertible `P_0, P_1 in GL_d` on parties 0,1, slices transform as
`M_c -> P_0 M_c P_1^T`, so `L(T)` maps to `P_0 L(T) P_1^T` and
`D_T(P_0 M P_1^T) = det(P_0) det(P_1) D_T(M)`: the polynomial changes only by
a nonzero scalar and an invertible linear change of coordinates.  Under local
invertible maps on parties 2,3, slices are replaced by linear combinations; the
span `L(T)` is unchanged (invertibility gives both inclusions).  Hence:

> **Theorem AR-1 (GL invariance).**  The multiset of irreducible-factor degrees
> and multiplicities of `D_T` over `C` (equivalently squarefreeness, maximal
> perfect-power exponent, linear-factor count, maximal irreducible-factor
> multiplicity) is invariant under `GL_{d}^{times 4}`.

This argument uses **only** invertible local maps and does not assume or need
the balanced/unitary rigidity lemma.

### 3.2 Evaluation theorem (trivial and abelian twisted cocycles)

**(a) Trivial cocycle (Frobenius).**  For `alpha = 1`, `M_lambda[a][b] =
lambda_{ab}`.  Permuting columns `b -> b^{-1}` gives
`M'[a,b'] = lambda_{a (b')^{-1}}`, the Frobenius group matrix `x_{g h^{-1}}`.
Yamaguchi arXiv:1405.1900v1 Theorem 8 (Frobenius; originally Frobenius) gives

```
D_T(lambda) = +- prod_{phi in G^} det(sum_{g in G} phi(g) lambda_g)^{deg phi}.
```

For `D_4` and `Q_8` this yields four linear factors (the four 1-dimensional
characters, determinant `1`) and one quadratic factor from the 2-dimensional
irreducible representation, raised to degree `2`; Yamaguchi Theorem 20 is the
dihedral/quaternion group-determinant statement consistent with this.

**(b) Finite abelian `G`, bimultiplicative cocycle (in-lane shift argument).**
Write `G` additively and `gamma = alpha^{-1}`.  Permute columns `b -> -b`:
`M_lambda[a,-b'] = lambda_{a-b'} alpha(a,-b')`.  The left-regular matrix of
`z = sum lambda_g e_g` in `C^gamma[G]` is

```
N_gamma[a,b'] = lambda_{a-b'} gamma(a-b', b') = lambda_{a-b'} alpha(a-b',b')^{-1}.
```

Using bimultiplicativity,
`alpha(a,-b') alpha(a-b',b') = alpha(b',b')^{-1}`, so
`M_lambda[a,-b'] = alpha(b',b')^{-1} N_gamma[a,b']`: `L_alpha` is a column
permutation (sign `+-1`) and diagonal column scaling of the regular matrix of
`C^gamma[G]`.  Its determinant is therefore a nonzero constant times
`det(N_gamma(z))`.  For the declared cocycles the product of diagonal scalars
is `1` (`F_2^r`: `alpha` is `+-1`; `Z_3^2` nondeg: `sum_b b_0 b_1 = 0 mod 3`).
By Artin–Wedderburn,
`C^gamma[G] = bigoplus_{k=1}^{|R|} M_{d_alg}(C)` with `d_alg = sqrt(d/|R|)`,
and left multiplication on each block is `d_alg` copies of the standard module,
so

```
D_T(lambda) = +- prod_{k=1}^{|R|} det(rho_{gamma,k}(z))^{d_alg}.
```

For trivial `alpha` this reduces to `prod_chi (sum lambda_g chi(g))` (product
of `d` linear characters) and matches the Frobenius formula.

**Exact finite certificates.**  `core.det_identity_probe_report` computes, for
each of the 12 records, the exact determinant of the `d x d` slice pencil and
the block-product prediction on deterministic integer probe vectors; all
probes agree with a single constant ratio (`-1` for C4, Pauli, D4, Q8; `1`
otherwise), all 12 records consistent.  `core.symbolic_det_checks_d4` expands
the full 4-variable determinant polynomial from the 24-term permutation sum and
compares it to the block-product factorization for `T_C4_trivial`,
`T_F2_2_trivial`, `T_F2_2_pauli`: exact equality up to scalar (`-1, 1, -1`;
10, 11, 10 monomials).

---

## 4. Exact factor-pattern ledger at `n = 1`

`D_T` over `C`; "guaranteed power exponent" is the largest `e` for which our
exact block formula proves `D_T` is an `e`-th power; "max multiplicity lower
bound" is the guaranteed multiplicity of some irreducible factor.

| record | block sizes | pattern at `n=1` | squarefree | square | fourth | cube | guaranteed power exp | max mult lb |
|---|---|---|---|---|---|---|---|---|
| `T_C4_trivial` | `[1]^4` | 4 distinct linear (over C) | yes | no | no | no | 1 | 1 |
| `T_F2_2_trivial` | `[1]^4` | 4 distinct linear | yes | no | no | no | 1 | 1 |
| `T_F2_2_pauli` | `[2]` | `q^2`, `q` irreducible quadratic (rank 4) | no | yes | no | no | 2 | 2 |
| `T_F2_3_trivial` | `[1]^8` | 8 distinct linear | yes | no | no | no | 1 | 1 |
| `T_F2_3_k1` | `[2,2]` | `q_1^2 q_2^2`, distinct irreducible quadratics (rank 4 each) | no | yes | no | no | 2 | 2 |
| `T_F2_4_trivial` | `[1]^16` | 16 distinct linear | yes | no | no | no | 1 | 1 |
| `T_F2_4_k1` | `[2]^4` | `q_1^2 q_2^2 q_3^2 q_4^2`, four distinct irreducible quadratics (rank 4) | no | yes | no | no | 2 | 2 |
| `T_F2_4_k2` | `[4]` | `Q^4` (det of 4x4 block)^4 | no | yes | yes | no | 4 | 4 |
| `T_Z3_2_trivial` | `[1]^9` | 9 distinct linear over `Q(zeta_3)` | yes | no | no | no | 1 | 1 |
| `T_Z3_2_nondeg` | `[3]` | `Q^3` (det of 3x3 gamma-rep)^3 | no | no | no | yes | 3 | 3 |
| `T_D4_trivial` | `[1,1,1,1,2]` | 4 distinct linear `* q^2`, `q` irreducible quadratic (rank 4) | no | no | no | no | 1 | 2 |
| `T_Q8_trivial` | `[1,1,1,1,2]` | 4 distinct linear `* q^2`, `q` irreducible quadratic (rank 4) | no | no | no | no | 1 | 2 |

**Certificates.**  Linear-character rows are checked to have full rank (`d`
for trivial records, `4` for `D4/Q8`), so the linear factors are distinct.
For every 2-dimensional block polynomial `det(sum lambda_g rho(g))` the exact
symmetric coefficient matrix is computed by basis/pair evaluations; its rank
is `4` in all cases (`F_2^2` Pauli, `F_2^3` k1 two blocks, `F_2^4` k1 four
blocks, `D_4`, `Q_8`), so the quadratic form is irreducible over `C` (a
reducible quadratic form is a product of two linear forms and has symmetric
matrix rank `<= 2`).  For `F_2^3 k1` and `F_2^4 k1` the quadratic coefficient
vectors are checked pairwise distinct up to scalar.  For `F_2^4 k2` and
`Z_3^2` nondeg the base block determinant is nonzero at every probe and the
indicated power is exact by the block formula (exact maximal exponent beyond
the guaranteed lower bound is not claimed for `F_2^4 k2`).

**Consequence for commutativity.**  `D_T` is squarefree iff all Wedderburn
blocks have size `1`, i.e. iff the twisted group algebra `C^alpha[G]` is
commutative, which for finite groups means `G` abelian and `alpha`
cohomologically trivial (`beta = 0`).  All noncommutative records are
non-squarefree.

`C_4` trivial and `F_2^2` trivial both give products of `d` distinct linear
forms (any two bases of `L^*` are related by `GL_d`, so the determinant
polynomials are equivalent up to variable change), and `D_4`/`Q_8` give the
same factor-degree pattern (four linear plus one squared irreducible
quadratic); these are negative/unseparated pairs for this invariant (§9).

---

## 5. Single-copy restriction rigidity and incomparability

> **Lemma AR-2 (full-rank singleton rigidity).**  Let `S, T` be same-format
> 4-party tensors with local dimensions `d` and singleton flattening ranks
> `rank_i(S) = rank_i(T) = d` for all `i`.  If `S = (A_0 \otimes ... \otimes
> A_3) T` with linear maps `A_i in End(C^d)`, then every `A_i` is invertible.

*Proof.*  Fix `i`; view the `i`-flattening of `T` as a `d x D` matrix `M_T`
(`D = d^3`) of full row rank `d`.  The `i`-flattening of `S` is
`M_S = A_i M_T C` for some matrix `C` (the product of the other local maps
acting on the complement).  Since `M_T` has a right inverse `R` (`M_T R = I_d`),
`rank(A_i M_T) = rank(A_i)` (`rank(A_i) >= rank(A_i M_T R)` and
`rank(A_i M_T) <= rank(A_i)`).  Therefore
`d = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d`, so `rank(A_i) = d` and
`A_i` is invertible.  ∎

Consequently, for two balanced concise matched records (same `d`, all singleton
flattening ranks `d`), any single-copy restriction in either direction is a
`GL` equivalence.  Since the 11 matched pairs with differing determinant factor
patterns (see §4 and §6) cannot be `GL` equivalent, they are **single-copy
restriction-incomparable in both directions**.

**PT rank role and correction of a sibling lemma.**  Partial-transpose rank of
`rho_{01}` is a local-unitary invariant, and exact ranks are recomputed for all
12 records (`4,4,16,8,32,20,20,16,64,256,9,81`; abelian block formula agrees
with direct `16x16`/`64x64` rank for `d <= 8`).  However:

- **PT rank is not a GL invariant.**  Applying the invertible diagonal filter
  `diag(1,2,1,1)` (det `2`) on party 2 or party 3 of `T_{F_2^2,trivial}`
  changes PT rank from `4` to `16` (exact certificate).  So PT rank differences
  cannot prove non-GL by themselves.
- **The balanced-rigidity lemma used by several sibling lanes is false.**
  `GHZ_n = |0...0> + |1...1>` (`n=3,4`) is balanced (every singleton marginal
  `I/2` normalized, `diag(1,1)` unnormalised) and is fixed exactly by the
  invertible non-unitary local maps `diag(1,2)` on party 0, `diag(1,1/2)` on
  party 1, identity elsewhere (determinants `2, 1/2, 1`).  The missing factor
  in the sibling argument is the action of the other local maps on the
  complement: tracing out all parties but `i` produces
  `A_i [Tr_{!=i}(C |T><T| C^dagger)] A_i^dagger`, not `A_i rho_i(T) A_i^dagger`;
  the bracket is `(1/d) (C^T C)` on the Schmidt subspace, which can be
  non-scalar.

Therefore this lane **does not rely** on balanced rigidity; its `GL`/
restriction claims rest on Lemma AR-2 and Theorem AR-1.  PT rank is retained as
an exact LU invariant and as a diagnostic table, with its limitation recorded
(R18AR-03/04).

---

## 6. Tensor powers, equal-copy restriction and all-`n` persistence

**Structure.**  `T_{G,alpha}^{otimes n} = T_{G^n, alpha^{otimes n}}` where
`G^n` is the direct product and `alpha^{otimes n}` the product cocycle (the
support key product is `(ab, cd)` coordinatewise).  The slice space satisfies
`L(T^{otimes n}) = L(T)^{otimes n}` (basis Kronecker products `M_{c_1}otimes
... otimes M_{c_n}`), and the twisted group algebra satisfies
`C^{alpha^{otimes n}}[G^n] = (C^alpha[G])^{otimes n}`.  Support size and the
crossing `{0,2}|{1,3}` flattening rank are both `d^{2n}` (given `(a,c)`, `b`
and the duplicated output are uniquely determined), so `R(T^{otimes n}) =
border-rank(T^{otimes n}) = d^{2n}` and `R~(T_{G,alpha}) = d^2` exactly for
every record.  Exact finite checks: all 12 records have `support = d^2` and
crossing keys bijective; `T_{F_2^2,trivial}^{otimes 2}` matches
`T_{F_2^4,trivial}` coefficient-for-coefficient (support 256) and
`T_{F_2^2,Pauli}^{otimes 2}` matches `T_{F_2^4,k2}` (support 256).

**PT rank multiplicativity (LU only).**  `rho_{01}(T otimes S) =
rho_{01}(T) otimes rho_{01}(S)` and partial transpose factorizes, so
`PTrank(T^{otimes n}) = PTrank(T)^n`.  Checked against the exact `n=2` targets:
`T_{F_2^2,trivial}^{otimes 2} = T_{F_2^4,trivial}` has PT rank `16 = 4^2`;
`T_{F_2^2,Pauli}^{otimes 2} = T_{F_2^4,k2}` has PT rank `256 = 16^2`.

**Equal-copy restriction.**  By Lemma AR-2, for any matched pair and any `n`,
`S^{otimes n} <= T^{otimes n}` implies `S^{otimes n}` and `T^{otimes n}` are
GL equivalent.  Determinant persistence:

- **Abelian trivial vs any noncommutative record:** trivial abelian powers have
  all blocks size `1`, so `D` stays squarefree (product of `d^n` distinct
  linear forms); any noncommutative algebra has a block of size `>= 2` in some
  power, so `D` has an irreducible factor of multiplicity `>= 2` and is never
  squarefree.  (All pairs involving a trivial abelian record.)
- **D4/Q8 vs `F_2^3` k1:** for `F_2^3` k1, `A = M_2^{oplus 2}` and
  `A^{otimes n} = M_{2^n}^{oplus 2^n}`; every irreducible factor multiplicity is
  a multiple of `2^n`, so `D` is a `2^n`-th power, in particular a square.  For
  `D_4`/`Q_8`, `A^{otimes n}` has `4^n` one-dimensional blocks plus blocks of
  even size; each linear factor from a one-dimensional character block appears
  with odd multiplicity (`1 + even`), so `D` is not a square.  Hence separated
  for all `n`.
- **`F_2^4` k1 vs k2:** at `n = 1`, k1 has four distinct irreducible quadratic
  factors each with multiplicity `2` (not a fourth power), while k2 has
  `det(rho_4)^4` (a fourth power).  For `n >= 2`, k1 is a `2^n`-th power and
  k2 a `4^n`-th power, both squares/fourth powers; all-`n` separation by this
  invariant is **open**.

Thus 11 pairs are separated at `n = 1`, and 10 pairs for all `n`.  Equal-copy
restriction equivalence fails accordingly; standard asymptotic restriction
with `n+o(n)` copies remains open (§8).

---

## 7. Directed same-format degeneration obstructions

`core.degeneration_obstruction_report` evaluates all ordered pairs of records
of the same order (28 ordered pairs at `d=4,8,16` plus 2 at `d=9`, excluding
diagonal) and records 11 obstructions from the determinant data:

> **Lemma AR-3 (semicontinuity).**  Let `T_t -> S` be a same-format
> degeneration with `D_{T_t}` not identically zero.  Choosing continuous bases
> of `L(T_t)` and limits for the slice spaces, `D_{T_t} -> D_S` up to nonzero
> scalars and invertible coordinate changes.  Hence if `D_{T_t}` is a perfect
> `e`-th power for all `t != 0`, then `D_S` is a perfect `e`-th power; and if
> some irreducible factor has multiplicity `>= m`, then `D_S` has some
> irreducible factor with multiplicity `>= m`.  Guaranteed exponents and
> maximal multiplicities cannot decrease in the limit.

Any same-format restriction `S = (A_i) T` is a degeneration (`A_i` approximated
by `A_i + eps I`), so the same obstructions apply to same-format restrictions
(independently of Lemma AR-2).

Obstructed directed pairs (`source` cannot degenerate to `target`):

- `T_F2_2_pauli` -> `T_C4_trivial`, `T_F2_2_trivial` (square target not square);
- `T_F2_3_k1` -> `T_F2_3_trivial` (square vs squarefree);
- `T_F2_3_k1` -> `T_D4_trivial`, `T_Q8_trivial` (square vs not square);
- `T_F2_4_k1` -> `T_F2_4_trivial` (square vs squarefree);
- `T_F2_4_k2` -> `T_F2_4_trivial`, `T_F2_4_k1` (fourth power vs not fourth);
- `T_Z3_2_nondeg` -> `T_Z3_2_trivial` (cube vs not cube);
- `T_D4_trivial`, `T_Q8_trivial` -> `T_F2_3_trivial` (max factor multiplicity
  `2` vs `1`).

Unobstructed directions are **not** claimed to be realizable degenerations.
Different-format asymptotic restriction is not covered (§8).

---

## 8. Asymptotic restriction ledger and reductions

**Blind constructive spectral points.**  Every record has all cuts flat and
profile `[d,d,d^2,d,d^2,d,d]`; every tensor power has profile
`[d^n,d^n,d^{2n},d^n,d^{2n},d^n,d^n]`.  For any weight `theta` on bipartitions,
the identity filter attains the maximum entropy on every cut, so every CVZ
lower quantum functional `E_theta` equals the gauge value
`sum_b theta_b log2 rank_b`; for singleton `theta` the upper quantum functional
equals the lower one (CVZ Theorem 3.30), and laminar upper functionals on flat
matched profiles coincide.  Exact log2-rank sums (for `theta` uniform):
`(9/7) log2 d` over seven bipartitions, `2 log2 d` over the three `2|2` cuts,
`log2 d` over four singletons; for `d = 2^r` these are `9r/7`, `2r`, `r`
identical across records of the same `d`.  All gauge points equal `d` (powers
`d^n`).

**`R~` and `Q~`.**  `R~ = d^2` exactly by support vs crossing flattening rank
(same argument at every power).  Since singleton gauge points give spectral
value `d`, CVZ Proposition 1.6 (`Q~ = min_xi xi`) yields `Q~ <= d`; the trivial
lower bound is `>= 1`.  Exact `Q~` remains open.

**Reduction R1.**  A universal spectral point separation `xi(T) != xi(S)` for
matched records of the same order requires either distinct `Q~` values or an
exotic non-class-K spectral point taking distinct values; all constructive
class-K values and `R~` are identical.  None is constructed.

**Reduction R2 (equal copies).**  For any `n`, `S^{otimes n} <= T^{otimes n}`
implies GL equivalence at power `n` (Lemma AR-2).  Determinant invariants rule
this out at `n = 1` for all 11 matched pairs and for all `n` for 10 pairs
(§6); the 11th (`F_2^4` k1/k2) is open for `n >= 2`.

**Reduction R3 (standard asymptotic restriction).**  Standard asymptotic
restriction allows `n+o(n)` copies, so at the two sides the local dimensions
are `d^n` and `d^{n+o(n)}` — different formats and rectangular local maps.
The fixed-format slice determinant invariant does not directly apply, and no
constraint on the overhead `a(n)` is derived.  No construction
(`T <=_asympt S`) and no obstruction (`not T <=_asympt S`) is established in
either direction for any of the 11 pairs; all are recorded **open**.  A
separating universal spectral point would force distinct values on all tensor
powers (`xi(T^{otimes n}) = xi(T)^n`), so in particular it cannot be witnessed
by GL equivalence of equal powers.

**`omega` link (context only).**  Applying a linear map after grouping parties
to the 3-party algebra tensors yields `A_{F_2^2,triv} ~ <4>_3` and
`A_{F_2^2,Pauli} ~ M_2`.  Their asymptotic separation is tied to `omega > 2`
(committed sibling text); this is a grouping/linear-image relation, **not** a
4-party restriction, and no 4-party or `omega` conclusion is drawn.  `omega >= 2`
remains open.

---

## 9. Negative / unseparated findings

- **`C4` trivial vs `F_2^2` trivial (unseparated, not claimed equivalent).**
  Both are trivial abelian order 4: identical profile `[4,4,16,4,16,4,4]`, all
  cuts flat, `D_T` squarefree product of 4 independent linear forms (equivalent
  under `GL_4` variable change), identical PT charpolys on all three `2|2`
  cuts (`[1,-16,96,-256,256,0...]` for cut `01`, and
  `[1,-16,120,-560,1820,...]` for cuts `02`/`03`, 17 nonzero coefficients).
  No separation is obtained; `GL` orbit status is open.
- **`D_4` trivial vs `Q_8` trivial (negative/unseparated).**  Identical
  profile `[8,8,64,8,64,8,8]`, all cuts flat; identical determinant factor
  pattern (four linear factors times one squared irreducible quadratic, ranks
  4); PT rank both 20; PT trace powers both `Tr M^2 = 512`, `Tr M^3 = 2560`.
  Committed sibling text (`round17_regular` via `round18_gauge_reformulation`)
  records an LU equivalence; this lane does not reprove it and records no
  separation.
- **Fourier support basis dependence.**  All 16 valid `F_2^2` +-1 cocycles
  (enumerated over 512 assignments, 16 valid) have Fourier support
  distribution `{16:1, 64:9, 256:6}`; by beta rank `0 -> {16:1, 64:3, 256:4}`,
  `2 -> {64:6, 256:2}`.  The beta=0 cocycles lie in one LU class by committed
  `Q(i)` diagonal gauges yet exhibit three distinct supports.  Canonical
  representative supports: `F_2^2` trivial 16 / Pauli 64; `F_2^3` trivial 64 /
  k1 256; `Z_3^2` trivial 81 / nondeg 729.  Fourier support cannot certify
  non-LU or non-GL and is not used.
- **PT rank LU-only.**  Exact filter certificate `4 -> 16` shows PT rank is not
  GL invariant; it is retained as LU diagnostic only.
- **No numerical/optimisation promotion.**  No finite cap or bounded scan is
  promoted to an asymptotic statement; no exotic spectral point value is
  computed.

---

## 10. Open ledger and residual risks

Open problems:

1. **OPEN-1** Standard asymptotic restriction (`n+o(n)` extra copies) between
   any two matched-profile 4-party group/cocycle tensors: open in both
   directions.
2. **OPEN-2** Exact `Q~` of `T_{G,alpha}` in `[1,d]` (`R~ = d^2`, gauge upper
   `d`); conditional monomial lower bounds from committed sibling text are not
   new here.
3. **OPEN-3** Existence of a non-class-K universal spectral point separating
   any matched-profile pair (or proof none exists).
4. **OPEN-4** All-`n` GL non-equivalence of `T_{F_2^4,k1}^{otimes n}` and
   `T_{F_2^4,k2}^{otimes n}` for `n >= 2` (separated at `n=1` by fourth-power
   determinant).
5. **OPEN-5** `C4` trivial vs `F_2^2` trivial orbit status; `D_4` vs `Q_8`
   LU-equivalence not reproved here.
6. **OPEN-6** A determinant-type invariant monotone under rectangular local
   maps / different-format restriction, or a proof of impossibility.
7. **OPEN-7** Exact `R(M_3)`, `R(M_4)` and `omega > 2`; coherent extraction
   endpoints (no claim here).

Residual risks:

- Frobenius group-determinant theorem, CVZ asymptotic spectrum and LU
  matrix-coefficient invariants are external and not reproved from first
  principles; finite certificates cover declared records only.
- The bimultiplicative shift reduction of §3.2 is proved for finite abelian
  groups and declared cocycles; nonabelian twisted cocycles are not treated.
- The determinant factor pattern is a fixed-format GL-orbit invariant, not a
  monotone for rectangular maps; it does not settle standard asymptotic
  restriction.
- The balanced-rigidity counterexample refutes a sibling lemma; this lane does
  not re-audit every sibling claim, only avoids the invalid inference.
- Determinant identity probe checks on 5 vectors per record are finite sanity
  checks of the general theorem; symbolic full expansion is only for the three
  rational `d=4` records.
- All finite computations are bounded (`caps` in §1); no priority or novelty
  over CVZ, Frobenius, Yamaguchi, Zhang et al. or committed sibling lanes is
  claimed.

---

## 11. Reproducibility

```bash
python3 -m experiments.round18_algebraic_restriction.run_all
python3 -m pytest -q tests/test_round18_algebraic_restriction.py
```

Runner writes deterministic `data/results.json` (`sort_keys=True, indent=2`,
trailing newline; exact strings/ints/bools/lists/dicts only, no floats or
`Fraction(` text) and `manifest.json` with SHA-256 of `data/results.json`, all
owned source files, `notes.md`, `claims.tsv` and the test file, plus
`results_bytes`, `check_count`, `claim_count`.  There are 10 checks (`C01`–
`C10`), 16 claims (`R18AR-01`–`R18AR-16`), 0 failures.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`, `claims.tsv`,
`manifest.json`, `data/results.json`; tests:
`tests/test_round18_algebraic_restriction.py`.

---

## 12. Primary sources (exact versions, URLs, labels, response ids)

All fetched before lane edits; full metadata and declared snippet SHA-256 are
in `data/results.json.primary_sources`.

1. **CVZ17** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   <https://arxiv.org/abs/1709.07851>; fetch responses `my0ynyyde35lyb`
   (abstract), `my0yof471vqti1` (ar5iv HTML).  Used: Section 1.1 restriction
   preorder (`f >= g` iff `g = f o (A_1,...,A_k)`) and asymptotic restriction
   with `n+o(n)`; Section 1.1–1.2 spectral point axioms (a)–(d); Theorem 1.1
   spectral theorem; Example 1.4 gauge points; Proposition 1.6
   `Q~ = min_xi, R~ = max_xi`; Section 3 quantum functionals (context for
   class-K blindness).
2. **FROBENIUS_YAMAGUCHI_2014** — Naoya Yamaguchi, *Factorization of group
   determinant in some group algebras*, `arXiv:1405.1900v1` (8 May 2014),
   math.RT; <https://arxiv.org/abs/1405.1900>; fetch responses
   `my0yo1txclus5s` (abstract), `my0yoc0gjoew49` (HTML full text).  Used:
   Section 2.1 Theorem 8 (Frobenius group determinant
   `Theta(G) = prod_phi det(sum_g phi(g)x_g)^{deg phi}`), Section 3.2
   Theorem 12 (abelian factorization), Section 5.1 Theorem 20 (`D_m`, `Q_m`
   group determinant factorization).
3. **ZHANG_LU_2013** — Ting-Gui Zhang, Ming-Jing Zhao, Xianqing Li-Jost,
   Shao-Ming Fei, *Local unitary invariants for multipartite states*,
   `arXiv:1307.6659`, <https://arxiv.org/html/1307.6659>; fetch response
   `my0yo2ejr7crty`.  Used: Section II conditions (i)–(iii) LU invariance of
   coefficient-matrix ranks/singular values (context for PT/LU invariants).
4. **Committed sibling lanes read as committed text only (never imported or
   edited):** `round18_algebraic_sep` (matched profiles, PT rank formula, 11
   PT-separated pairs, cocycle counts, Fourier support distribution);
   `round17_pauli` / `round17_fourparty_nonflat` (Pauli pair data);
   `round18_moment_spectral` / `round18_gauge_reformulation` (M/Delta, class-K
   blindness, balanced-rigidity lemma statement); `round18_geometry_monotones`
   (slice algebra and PT non-GL-invariance diagnostics); `round18_heterodox3`
   (audit ledger and open problems).
5. **Carried context only (not re-fetched, no new claim):** Strassen
   asymptotic spectrum/`omega` values and Kleinberg tri-colored sum-free
   monomial lower bounds appear via committed sibling text; `omega >= 2`
   remains open.
