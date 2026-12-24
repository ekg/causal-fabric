# Round-18 lane `round18_algebraic_sep` — algebraic separation via twisted group algebras

Owner: `round18-algebraic-separation` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18ALSEP-` · directory `experiments/round18_algebraic_sep/` ·
test file `tests/test_round18_algebraic_sep.py`.

Commands:

```bash
python3 -m experiments.round18_algebraic_sep.run_all
python3 -m pytest -q tests/test_round18_algebraic_sep.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction` over `Q`,
GF(2)/GF(3) bit/residue linear algebra, and the cyclotomic field
`Q(zeta_3) = {a + b zeta_3 : a,b in Q}` with `zeta_3^2 = -1 - zeta_3`. There is
**no floating point, no randomness, no wall clock, and no sibling-lane import**
in `core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite computations with declared caps certify finite facts only; no
finite computation is promoted to an unbounded or asymptotic theorem.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was edited. `web_search` response ids:
`my0rp6gik3u0t9`, `my0rp9qqzffjfu`, `my0rp30z88s8y3`, `my0rpprgiacio9`,
`my0rpm1yjfxpcu`, `my0rpt728xt2x4`, `my0rqgoyhlsi4l`, `my0rqaynudg2h6`,
`my0rqurs72vzyl`, `my0rxkoltwzdx9`, `my0rxgliwg2b82`. `fetch_content` response
ids: `my0rpvpm7ofn59` (CVZ abstract), `my0rpvm5wpeggk` (Kleinberg abstract),
`my0rq6o8ddapbj` (Kleinberg PDF), `my0rq7oka6kxhx` (CVZ PDF), `my0rqjnshezg4e`
(Gordienko–Schnabel PDF), `my0rx88tpumqf0` (Crossref Alder–Strassen),
`my0rx885jh4ow1` (Crossref Strassen 1969), `my0s18btru8hhh` (Crossref Strassen
1988), `my0s18blzqxq9l` (VZ26 abstract), `my0s187c9x1o04` (BCFLN26 abstract).
Failed fetches are recorded honestly: ScienceDirect publisher page HTTP 403 and
Crossref Winograd 1971 HTTP 429. Exact versions/URLs/theorem numbers are in §10.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem or prior-lane certificate
recomputed here exactly and cited with version), **conjectural/open** (open
problems only), **refuted**. No priority over the cited literature or committed
sibling lanes is claimed.

---

## 0. Short verdict

1. **Universal flat profile theorem (4-party group-basis tensors).** For every
   finite group `G` of order `d >= 2` and every normalised unit-modulus 2-cocycle
   `alpha`, the 4-party duplicated-output tensor
   `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b, (a*b)^{-1}>`
   (support `d^2`) is balanced, concise and connected, and has the **complete
   labelled cut profile independent of `G` and `alpha`**:
   `[d, d, d^2, d, d^2, d, d]` on the seven canonical cuts (all 14 labelled
   cuts; all flat: rank-`d` cuts have eigenvalue `1/d`, rank-`d^2` cuts have
   eigenvalue `1/d^2`). Exact proof via unique support projections and Gram
   component ranks; exact certificates for `C_4`, `F_2^2`, `F_2^3`, `D_4`,
   `Q_8`, `F_2^4`, `Z_3^2` over `Q`/`Q(zeta_3)`.
2. **Exact rank/asymptotic rank is blind to the cocycle and group.** For every
   `G,alpha`: support upper bound and crossing `{0,2}|{1,3}` flattening rank
   both equal `d^2`, so exact tensor rank = border rank = asymptotic rank
   `R~ = d^2`; the same argument applies to every power `T^{tensor n}` on `G^n`
   (support `d^{2n}`, crossing flattening rank `d^{2n}`). Hence `T_{G,alpha}`
   pairs never have a rank/border/asymptotic-rank separation.
3. **Internal twisted group algebras differ.** The associated 3-party tensor
   `A_{G,alpha} = sum alpha(a,b)|a,b,a*b>` is the multiplication tensor of the
   twisted group algebra `C^alpha[G]` (`u_a u_b = alpha(a,b) u_{ab}`). Over `C`
   this algebra is semisimple; standard projective-representation theory gives
   `C^alpha[G] ~= bigoplus_{|R|} M_{sqrt(|G|/|R|)}(C)` for finite abelian `G`
   with `R = rad(beta)` of the alternating bicharacter
   `beta(a,b)=alpha(a,b)/alpha(b,a)`. Exact explicit Wedderburn certificates:
   - `F_2^2`: `C^4` (trivial/`beta=0`) vs `M_2(C)` (Pauli/nondegenerate);
   - `F_2^3`: `C^8` vs `M_2(C)^{oplus 2}`;
   - `F_2^4`: `C^{16}` vs `M_2(C)^{oplus 4}` vs `M_4(C)`;
   - `Z_3^2`: `C^9` vs `M_3(C)` with explicit clock-and-shift matrices over
     `Q(zeta_3)`;
   - `C_4`: `C^4`; `D_4,Q_8`: `C^4 + M_2` (centre dimension 5).
   Centre dimensions, associativity on all triples, character/Pauli/clock-shift
   multiplication tables and linear-independence/span ranks are verified exactly.
4. **Partial-transpose rank formula for finite abelian `G`.** Let `rho_{01}` be
   the `{0,1}` reduction of `T_{G,alpha}` and `P` its partial transpose on party
   1. For every finite abelian `G` and every unit-modulus cocycle `alpha`,
   `rank(P) = |G|^2 / |R| = |G| * d_alg^2`, where `|R|` is the alternating
   bicharacter radical and `d_alg = sqrt(|G|/|R|)` is the matrix block size of
   `C^alpha[G]`. Exact certificates: `C_4` 4; `F_2^2` 4 vs 16; `F_2^3` 8 vs 32;
   `F_2^4` 16, 64, 256; `Z_3^2` 9 vs 81. Nonabelian trivial `D_4`/`Q_8` give
   PT rank 20 directly (no formula claimed). Together with the 1-uniform
   restriction rigidity lemma, different PT rank certifies **non-LU, non-GL and
   single-copy restriction-incomparability** on 11 matched-profile pairs, e.g.
   `C_4` trivial vs `F_2^2` Pauli (4 vs 16), `F_2^3` trivial vs `D_4` trivial
   (8 vs 20), `F_2^4` k=1 vs k=2 (64 vs 256), `Z_3^2` trivial vs nondegenerate
   (9 vs 81).
5. **Complete cocycle classification by exact GF(2) linear algebra.**
   - `F_2^2`: 16 normalised `+-1` cocycles (`dim 4`), `beta` map surjective rank
     1, kernel size 8; counts by alternating rank `{0:8, 2:8}`; **all 16 reduce
     to two LU classes** (`C^4`/`M_2`) by explicit local diagonal `Q(i)`
     unitaries `tau(a)=i^{t(a)}` (`16/16` solved). This sharpens the prior
     `+-1`-only diagonal gauge statement (8 gauge classes of size 2): those 8
     classes are not 8 LU classes; the `Q(i)` gauge collapses them to 2.
   - `F_2^3`: 1024 cocycles (`dim 10`), `beta` surjective rank 3, kernel 128;
     counts `{0:128, 2:896}`; 7 nonzero alternating forms by rank `{0:1, 2:7}`.
   - `F_2^4`: `2^21` cocycles (`dim 21`, not enumerated), `beta` surjective rank
     6, kernel `2^15`, alternating forms `{0:1, 2:35, 4:28}`; exact cocycle
     counts `{0:32768, 2:1146880, 4:917504}`.
6. **Internal algebra single-copy rank cost (noncommutativity).** Alder–Strassen
   (`R(A) >= 2 dim A - t(A)`) combined with exact upper decompositions gives:
   `C^d` rank exact `d`; `M_2^{oplus m}` rank exact `7m` (Alder–Strassen tight;
   `R(M_2)=7` Strassen 1969 + Winograd 1971); `C^4+M_2` exact `11`;
   `M_3`: `17 <= R(M_3) <= 27`; `M_4`: `31 <= R(M_4) <= 49` (via
   `M_4 ~= M_2 (x) M_2` and `7^2`). Thus the Pauli 3-party pair
   `A_{F_2^2,trivial} ~_GL <4>_3` vs `A_{F_2^2,Pauli} ~_GL M_2` has identical
   complete labelled spectra `[4,4,4]` but **exact tensor rank 4 vs 7** (gap 3);
   `F_2^3` 8 vs 14; `F_2^4` 16 vs 28; `D_4/Q_8` 11 vs 8. Noncommutativity
   creates a measurable **single-copy internal-algebra** cost; it creates **no**
   measurable rank/border/asymptotic-rank cost for the 4-party `T_{G,alpha}`
   (all `R~=d^2`), and no rank separation for `D_4` vs `Q_8` (both rank 11).
7. **Asymptotic restriction status (honest).** `A_{F_2^2,trivial}` and
   `A_{F_2^2,Pauli}` are single-copy incomparable and rank-separated; the
   one-way asymptotic restriction `A_trivial <=_asympt A_Pauli` holds via
   `Q~(M_2)=4` (Strassen). The reverse `A_Pauli <=_asympt A_trivial` would force
   `R~(M_2)=2^omega <= 4`, hence `omega = 2`; strictness/equivalence is therefore
   open and tied to `omega`. **No unconditional distinct asymptotic restriction
   class is claimed** for any connected balanced matched-spectrum pair here.
8. **Monomial/tri-colored subrank is cocycle-blind (conditional).** For
   `G=F_2^r`, any unit-modulus cocycle and all `n`, coordinate box matchings of
   `T_{G,alpha}^{tensor n}` are tri-colored sum-free sets in `F_2^{r n}`
   (party-0 diagonal scaling removes `alpha` on any matching). Conditional on
   Kleinberg arXiv:1605.08416v1: `Q~_M(T_{G,alpha}) = 2^{r H_2(1/3)}` independent
   of the cocycle: `r=2` `(729/16)^{1/3}=3.571652...`; `r=3` `27/4`; `r=4`
   `(531441/256)^{1/3}`; `r=1` `3/2^{2/3}`. Exact integer cube brackets are
   committed. The monomial lower bound is identical across `C^d`, `M_2^m`, `M_4`.
9. **Spectral-point / geometric-price no-go (scoped).** All `T_{G,alpha}` have
   identical complete labelled all-cuts-flat profiles. Every constructive class-K
   point is blind: cut ranks/gauge points, all CVZ lower quantum functionals
   `E_theta` (crossing included), groupings, singleton support functionals over
   `C`, laminar upper quantum functionals. Exact log2-rank sums on `F_2^r`
   (`r=2`: `18/7` uniform 7, `10/3` uniform 3 two-two cuts, `2` singletons;
   `r=3`: `27/7`, `5`, `3`) are identical across cocycles. Under the committed
   Round-16 convention `H(T;x)=W(S) log2 F_S(T)`, no class-K choice separates;
   no universal spectral point or geometric price separator is constructed.
   Exotic spectral points are open with no explicit values here.
10. **Basis-dependent Fourier warning (honest negative).** Walsh/character
    Fourier supports of canonical representatives are `16/64` (`F_2^2`),
    `64/256` (`F_2^3`), `81/729` (`Z_3^2`), separating those chosen
    representatives. But across all 16 `F_2^2` cocycles (2 LU classes) supports
    take values 16, 64 and 256 inside the same `beta=0` LU class. Fourier
    support is **not** an LU/GL invariant and cannot replace PT/rigidity.
11. **Nonabelian and negative results preserved.** `T_{D_4,triv}` and
    `T_{Q_8,triv}` share the flat profile `[8,8,64,8,64,8,8]` and PT rank 20;
    no non-LU claim by PT; their group algebras are isomorphic `C^4+M_2`
    (rank 11). `T_{C_4,triv}` and `T_{F_2^2,triv}` share PT rank 4 and profile;
    unseparated by tested invariants and **not** claimed to be one orbit. Prior
    `round17_isospectral` group tensors `T_G=sum_{abcd=e}|a,b,c,d>` (support
    `d^3`, non-flat crossing for nonabelian) are a different family from this
    lane's support-`d^2` duplicated-output `T_{G,alpha}`; no conflation.

---

## 1. Definitions, fields, hypotheses, caps

- Parties `[n] = {0,1,2,3}` (4-party `T`) or `{0,1,2}` (3-party `A`). Labelled
  cuts `A|A^c` for `empty != A proper subset [n]` (14 cuts for arity 4, 6 cuts
  for arity 3); complement spectra of a pure tensor coincide.
- Unnormalised Gram on the left party set `A` of a cut: `K[x,y] =
  sum_r T[x,r] conj(T[y,r])`, `norm^2 = sum |T|^2`. Fibre of right keys
  decomposes `K` into component blocks; exact rank over the declared field;
  flatness certified by `K^2 = (tr K / rank) K` on each nonzero block and
  `trace(K)=norm^2`, with all nonzero blocks sharing the same eigenvalue
  `norm^2/rank`. Normalised eigenvalue is `1/rank`.
- **Balanced:** singleton reduced states `I_{d_i}/d_i`. **Concise:** singleton
  flattening ranks equal `d_i`. **Connected:** every nontrivial cut flattening
  rank exceeds 1 (no party-cut product factorization). All tensors here are
  concise, so connectedness is unambiguous.
- **Fields:** amplitudes and Gram/PT certificates over `Q` (`C_4`, `F_2^r`,
  `D_4`, `Q_8`) or `Q(zeta_3)` (`Z_3^2`); GF(2) linear algebra for cocycle
  spaces/alternating forms; asymptotic statements over `C` via cited theorems.
- **Restriction preorder (single-copy):** `S <= T` iff `S = (x_i A_i) T` with
  `A_i` linear (invertible for the GL preorder). **Balanced 1-uniform rigidity
  lemma** (committed `R17ISO-02`/`R17FOUR2` data, proof restated): if all
  single-party reductions of nonzero `S,T` are `I_{d_i}/d_i` and `S=(x_i A_i)T`
  with `A_i` invertible, tracing out all parties but `i` gives
  `A_i A_i^dagger = c_i I`; polar decomposition makes every `A_i` a nonzero
  scalar times a unitary. Hence on balanced tensors non-LU implies non-GL and
  single-copy restriction-incomparability in both directions.
- **Associated algebra tensor:** `A_{G,alpha} = sum_{a,b} alpha(a,b)|a,b,a*b>`
  is the multiplication tensor of `C^alpha[G]`; rank `R(A_{G,alpha})` is its
  bilinear complexity. It is obtained from `T_{G,alpha}` by grouping parties
  `2,3` and applying a linear map on the grouped leg (rank-monotone operation,
  not a 4-party restriction); we keep the 3-party and 4-party statements distinct.
- **Caps** (`results.json.parameters.caps` and `definitions.declared_caps`):
  groups `C_4, F_2^2, F_2^3, D_4, Q_8, F_2^4, Z_3^2` (orders 4,8,9,16); max
  4-party support 256; max 3-party support 256; 14/6 labelled cuts; Gram
  component block size `<= 16`; PT direct matrix max dimension 64 (orders <=8),
  PT block size `<=16` (orders 9,16); PT charpoly max degree 16 (`F_2^2` only);
  `F_2^2`/`F_2^3` cocycle enumeration `16`/`1024`; `F_2^4` `2^21` not
  enumerated (exact linear-algebra counts); algebra matrix size `<= 4`; centre
  system rows `<= 256`; Fourier certification label dimension `<= 9`; exhaustive
  monomial boxes only for order `<= 4`. Bounded certificates only.

---

## 2. Universal flat profile and exact rank (Theorems A, B)

### Theorem A (universal flat profile; proved)

Let `G` be a finite group of order `d >= 2` and `alpha:G x G -> U(1)` a
normalised 2-cocycle. Then
`T_{G,alpha} = sum_{a,b in G} alpha(a,b)|a,b,a*b,(a*b)^{-1}>` has support
`d^2`, is balanced, concise, connected, and for every nontrivial cut the reduced
Gram has flat spectrum determined only by the cut type:

| cut type | canonical mask | rank | flat eigenvalue |
|---|---|---|---|
| singleton `{i}` | `1,2,4,8` | `d` | `1/d` |
| aligned product `{0,1}|{2,3}` and complement | `3,12` | `d` | `1/d` |
| crossing `{0,2}|{1,3}` and complement | `5,10` | `d^2` | `1/d^2` |
| crossing `{0,3}|{1,2}` and complement | `9,6` | `d^2` | `1/d^2` |
| three-party cuts (complements of singletons) | `7,11,13,14` | `d` | `1/d` |

*Proof.* All `d^2` coefficients have modulus 1. (i) Singleton `{0}`: for each
`a`, the `d` terms `b in G` give distinct tuples `(b,ab,(ab)^{-1})`, disjoint
across different `a` (given `b,ab` determines `a`), so the reduced Gram is
diagonal with entries `d`; rank `d`, normalised eigenvalue `d/d^2 = 1/d`.
Similarly for other singleton parties. (ii) Cut `{0,1}|{2,3}`: flattening row
`(a,b)` has its unique nonzero in column `(ab,(ab)^{-1})`; each of the `d`
columns has `d` rows (the `d` pairs `(a,b)` with `ab=g`), so the Gram block per
`g` is rank 1 with eigenvalue sum of squared moduli `d`; total rank `d`, flat
`1/d`. (iii) Crossing `{0,2}|{1,3}`: row `(a,c=ab)` determines `b=a^{-1}c` and
`d=c^{-1}` uniquely; flattening is a weighted permutation matrix (one nonzero,
unit modulus, per row/column), Gram is `I_{d^2}` up to permutation; rank `d^2`,
flat `1/d^2`. Symmetrically `{0,3}|{1,2}`: row `(a,c^{-1})` determines
`c=(c^{-1})^{-1}` and `b=a^{-1}c` uniquely. Complement cuts have the same
nonzero spectra for a pure state. Connectedness: all ranks `d` or `d^2` exceed
1 for `d >= 2`. Exact finite certificates for the declared groups match the
table entrywise on all labelled cuts; `Q(zeta_3)` computations use pairs of
Fractions and exact `K^2 = cK` checks. ∎

### Theorem B (exact rank, border rank, asymptotic rank; proved)

For every finite `G` (order `d`) and unit-modulus `alpha`:
`R(T_{G,alpha}) = border-rank(T_{G,alpha}) = d^2`, and
`R~(T_{G,alpha}) = d^2` exactly. Indeed `d^2` is both the support-size upper
bound and the crossing `{0,2}` flattening rank lower bound (flattening rank is
a border-rank lower bound too, and `border-rank <= rank`). For tensor powers,
`T_{G,alpha}^{tensor n}` is supported on tuples with `C = A*B` coordinatewise
in `G^n` and `D=C^{-1}`, size `d^{2n}`, while the `{0,2}` flattening is again a
weighted permutation (given `(A,C)`, `B=A^{-1}C` uniquely), rank `d^{2n}`; hence
`R(T^{tensor n}) = d^{2n}` and `R~ = lim (d^{2n})^{1/n} = d^2`. Finite `d=4`
power-support checks (`support 256 = d^4`, distinct keys, unique right per left,
all coefficients nonzero) are committed for `C_4`, `F_2^2` trivial and Pauli. ∎

**Caveat.** The exact rank/asymptotic rank equality shows that the 4-party
`T_{G,alpha}` family cannot supply a rank/asymptotic-rank separation; the
internal algebra enters other invariants (§3–§5) and the 3-party algebra tensor
(§7).

---

## 3. Twisted group algebras, projective representations, exact decompositions

Let `alpha` be a normalised 2-cocycle (`alpha(g,h) alpha(gh,k) =
alpha(h,k) alpha(g,hk)`, `alpha(1,g)=alpha(g,1)=1`). The twisted group algebra
`C^alpha[G]` has basis `u_g` with `u_g u_h = alpha(g,h) u_{gh}`; its modules are
`alpha`-projective representations `rho(g)rho(h)=alpha(g,h)rho(gh)`.
Cohomology classes live in `H^2(G,C^*)` (Schur multiplier). For finite `G`,
`char C = 0` does not divide `|G|`, so `C^alpha[G]` is semisimple and
Artin–Wedderburn gives `bigoplus_pi M_{d_pi}(C)` with `sum d_pi^2 = |G|`
(Gordienko–Schnabel 2018 §2.1 and standard projective-representation theory;
used as definitions/background, no graded-isomorphism theorem used).

For finite **abelian** `G`, set `beta(a,b)=alpha(a,b) alpha(b,a)^{-1}`; it is an
alternating bicharacter depending only on the cohomology class (and for
`|alpha|=1`, `beta` is unimodular). Let
`R = rad(beta) = {a in G : beta(a,b)=1 for all b}`. Then the centre dimension of
`C^alpha[G]` is `|R|`, and
`C^alpha[G] ~= bigoplus_{|R| copies} M_{sqrt(|G|/|R|)}(C)`. In particular a
nondegenerate `beta` (`|R|=1`) gives `M_{sqrt(|G|)}(C)`.

Exact finite certificates (no reliance on black-box charpolys; multiplication
tables checked entrywise and span rank checked):

| record | group / cocycle | order | centre dim | Wedderburn kind | explicit certificate |
|---|---|---|---|---|---|
| `alg_C4_trivial` | `C_4`, trivial | 4 | 4 | `C^4` | characters `i^{ka}` mod 4: 64 checks, 0 violations |
| `alg_F2_2_trivial` | `F_2^2`, `k=0` | 4 | 4 | `C^4` | Walsh characters: 64 checks, 0 violations |
| `alg_F2_2_k1` | `F_2^2`, Pauli `q=a_0 b_1` | 4 | 1 | `M_2(C)` | Pauli `P(a)=X^{a_1}Z^{a_0}`: 64 entry checks, span rank 4 |
| `alg_F2_3_trivial` | `F_2^3`, `k=0` | 8 | 8 | `C^8` | Walsh characters: 512 checks |
| `alg_F2_3_k1` | `F_2^3`, `k=1` | 8 | 2 | `M_2(C)^{oplus 2}` | two central-sign blocks: 512 entry checks, 0 violations |
| `alg_D4_trivial` | `D_4`, trivial | 8 | 5 | `C^4+M_2` | centre dim 5; standard four 1-dim + one 2-dim irreps |
| `alg_Q8_trivial` | `Q_8`, trivial | 8 | 5 | `C^4+M_2` | centre dim 5; `C[D_4] ~= C[Q_8]` |
| `alg_F2_4_trivial` | `F_2^4`, `k=0` | 16 | 16 | `C^{16}` | Walsh characters: 4096 checks |
| `alg_F2_4_k1` | `F_2^4`, `k=1` | 16 | 4 | `M_2(C)^{oplus 4}` | four central-sign blocks: 4096 entry checks |
| `alg_F2_4_k2` | `F_2^4`, `k=2` | 16 | 1 | `M_4(C)` | tensor Pauli 4x4 matrices: 4096 checks, span rank 16 |
| `alg_Z3_2_trivial` | `Z_3^2`, trivial | 9 | 9 | `C^9` | dual characters over `Q(zeta_3)`: 729 checks |
| `alg_Z3_2_nondeg` | `Z_3^2`, `q=a_0 b_1 mod 3` | 9 | 1 | `M_3(C)` | clock/shift `P(a)=Z^{a_1}X^{a_0}`: 729 checks, span rank 9 |

Associativity (`alpha(a,b)alpha(ab,c)=alpha(b,c)alpha(a,bc)`) is verified over
all `d^3` triples for every record (0 violations). Centre equations
`z e_b = e_b z` (`z=sum c_a e_a`) are solved by exact linear algebra over `Q` or
`Q(zeta_3)`. `C_4` characters are stored as exponents mod 4 (exact in `Q(i)`).

**Explicit `F_2^r` cocycle convention.** On `F_2^r` with bits
`a=(a_0,...,a_{r-1})`, `q_k(a,b)=sum_{j<k} a_{2j} b_{2j+1} mod 2` is a
normalised bilinear cocycle with alternating bicharacter rank `2k` and radical
dimension `r-2k`. `k=1` central bits give `M_2^{oplus 2^{r-2}}`; `r=4,k=2`
gives nondegenerate `M_4`. The Pauli matrices `X=[[0,1],[1,0]]`,
`Z=[[1,0],[0,-1]]` satisfy `ZX=-XZ`, so `P(a)=X^{a_1}Z^{a_0}` realises
`q(a,b)=a_0 b_1`; tensor square realises `M_4`.

---

## 4. Cocycle classification and LU sharpening

For `G = F_2^r`, a normalised `+-1` cocycle is `q:F_2^r x F_2^r -> F_2`
(`alpha=(-1)^q`) with `q(0,b)=q(a,0)=0` and the cocycle identity. The map
`q -> beta(a,b)=q(a,b)+q(b,a)` is GF(2)-linear onto alternating bilinear forms.
The cocycle space dimension and the map rank are computed by exact GF(2) RREF
(bit masks), yielding:

| `r` | cocycle dim | cocycle count | `beta` map rank | alt dim | kernel | alt-form rank counts | cocycle counts by `beta` rank |
|---|---|---|---|---|---|---|---|
| 2 | 4 | 16 | 1 | 1 | 8 | `{0:1, 2:1}` | `{0:8, 2:8}` |
| 3 | 10 | 1024 | 3 | 3 | 128 | `{0:1, 2:7}` | `{0:128, 2:896}` |
| 4 | 21 | 2097152 | 6 | 6 | 32768 | `{0:1, 2:35, 4:28}` | `{0:32768, 2:1146880, 4:917504}` |

`r=2` and `r=3` are enumerated exhaustively (16 and 1024 cocycles); `r=4` is
**not** enumerated (`2^21`); its counts are exact from the surjective linear map
kernel `2^15` times the enumerated 64 alternating forms. These are finite exact
statements about `+-1` cocycles; no arbitrary complex enumeration is claimed.

**LU sharpening (honest correction of scope).** For `r=2` there are 16 `+-1`
cocycles, and the `+-1` local-diagonal gauge `f(a)+g(b)+s(a+b)` has 8 classes of
size 2 (committed `R17FOUR2`/`R17PAULI`). Over `U(1)` phases `tau(a)=i^{t(a)}`
(with `t(0)=0`), the equation
`tau(a)tau(b)/tau(a+b) = alpha(a,b)/alpha_base(a,b)` is solvable in `Z/4` for
**all 16** cocycles (8 to the trivial base for `beta=0`, 8 to the Pauli base for
`beta` rank 2). Therefore local diagonal `Q(i)` unitaries map every `beta=0`
cocycle to `T_trivial` and every `beta` nonzero cocycle to `T_Pauli`: the 16
cocycles collapse to **2 LU classes** (8+8), not 8. The 8 `+-1` gauge classes
are a finer classification of `+-1` sign tables, not a classification of LU
orbits. More generally, for finite abelian `G`, two unit-modulus cocycles with
the same alternating bicharacter differ by a coboundary `delta tau`; absolute
values of `delta tau=1` force `|tau|` to be an additive homomorphism
`G -> R_{>0}`, trivial on finite `G`, so `tau` is a scalar times a unit-modulus
diagonal unitary. Hence `T_{G,alpha}` depends up to LU at most on the
cohomology class `beta`; the PT rank formula below depends only on `|R|`.

**Gauge vs LU caution.** `+1`-gauge classes being distinct does not certify
non-LU; conversely PT rank differing does certify non-LU immediately. We do not
claim `beta` classes with the same `|R|` are non-LU (e.g. all nonzero alternating
forms on `F_2^3` have rank 2 and PT rank 32; their `T` tensors may be related by
group automorphism permutations).

---

## 5. Partial-transpose rank formula (Theorem D) and separation pairs

Let `rho_{01} = Tr_{23}|T><T|` for `T=T_{G,alpha}` (unnormalised, trace `d^2`)
and `P = rho_{01}^{T_1}` partial transpose on party 1. Its rank and charpoly are
local-unitary invariants (under `U_0 x U_1 x U_2 x U_3`, `P` transforms by
similarity with `U_1^*` on party 1) and invariant under nonzero scalars.

**Theorem D (finite abelian PT rank; proved).** For finite abelian `G` of order
`d` and every unit-modulus 2-cocycle `alpha`,
`rank(P) = d^2 / |R|`, where `R = rad(beta)`, and each of the `d` blocks
(indexed by `r=b-a in G`, row `a`, column `a'` with `b'=a'+r`) has rank
`d/|R| = d_alg^2`. Equivalently `rank(P) = d * d_alg^2 = d^2/|R|`.

*Proof sketch.* Up to a local diagonal `U(1)` gauge (hence LU), replace `alpha`
by a bilinear representative `alpha(a,b)=w(q(a,b))` with `q` biadditive into
`R/Z`, `beta=q-q^op`. In block `r=b-a`, entry
`P_r[a,a'] = alpha(a, a'+r) conj(alpha(a', a+r))`, whose phase exponent is
`beta(a,a') - q(a',r) + q(a,r)`. Diagonal row/column phases factor out, leaving
the matrix `K[a,a'] = w(beta(a,a'))`, a character matrix of the induced
nondegenerate alternating bicharacter on `G/R`. Nondegeneracy gives
`K K^* = (d/|R|) I`, so `rank(K)=d/|R| = d_alg^2`; `d` blocks give `d*d_alg^2 =
d^2/|R|`. (For `d` odd/even the same argument applies because `alpha` is
unit-modulus and `beta` unimodular.) ∎

Direct full-matrix PT computations (`d<=8`) independently reproduce the block
formula; `d=9,16` use exact block ranks over `Q(zeta_3)`/`Q`.

| tensor | `d` | `d_alg` | `|R|` | `rank rho_{01}` | PT rank | formula `d^2/|R|` |
|---|---|---|---|---|---|
| `T_C4_trivial` | 4 | 1 | 4 | 4 | 4 | 4 |
| `T_F2_2_trivial` | 4 | 1 | 4 | 4 | 4 | 4 |
| `T_F2_2_pauli` | 4 | 2 | 1 | 4 | 16 | 16 |
| `T_F2_3_trivial` | 8 | 1 | 8 | 8 | 8 | 8 |
| `T_F2_3_k1` | 8 | 2 | 2 | 8 | 32 | 32 |
| `T_D4_trivial` | 8 | n/a | n/a | 8 | 20 | not claimed |
| `T_Q8_trivial` | 8 | n/a | n/a | 8 | 20 | not claimed |
| `T_F2_4_trivial` | 16 | 1 | 16 | 16 | 16 | 16 |
| `T_F2_4_k1` | 16 | 2 | 4 | 16 | 64 | 64 |
| `T_F2_4_k2` | 16 | 4 | 1 | 16 | 256 | 256 |
| `T_Z3_2_trivial` | 9 | 1 | 9 | 9 | 9 | 9 |
| `T_Z3_2_nondeg` | 9 | 3 | 1 | 9 | 81 | 81 |

For `T_F2_2_trivial` the PT charpoly is
`lambda^16 - 16 lambda^15 + 96 lambda^14 - 256 lambda^13 + 256 lambda^12`
(degree-16 descending list committed); for `T_F2_2_pauli` it is the distinct
integral polynomial `[1,-16,96,-192,-576,3840,-5632,-11264,50688,-45056,
-90112,245760,-147456,-196608,393216,-262144,65536]` (independently reproducing
committed `R17PAULI`/`R17FOUR2` certificates).

**Separations.** 11 pairs with the same order and identical complete canonical
rank profile have different PT rank: `C_4` vs `F_2^2` Pauli (4 vs 16);
`F_2^2` trivial vs Pauli (4 vs 16); `F_2^3` trivial vs k=1 (8 vs 32);
`D_4` vs `F_2^3` trivial (20 vs 8); `D_4` vs `F_2^3` k=1 (20 vs 32); `Q_8`
vs `F_2^3` trivial (8 vs 20); `Q_8` vs `F_2^3` k=1 (32 vs 20); `F_2^4` trivial
vs k=1 (16 vs 64), trivial vs k=2 (16 vs 256), k=1 vs k=2 (64 vs 256);
`Z_3^2` trivial vs nondeg (9 vs 81). By PT invariance + balanced rigidity, all
these pairs are **non-LU, non-GL and single-copy restriction-incomparable**,
while having identical complete labelled bipartite spectra and (for 4-party
tensors) identical exact rank/border/asymptotic rank `d^2`.

**Unseparated pairs (not claimed equivalent).** `T_C4_trivial` vs
`T_F2_2_trivial` (PT rank 4 both; not claimed one orbit), `T_D4_trivial` vs `T_Q8_trivial` (PT rank 20 both, group
algebras isomorphic); the tested invariants do not separate them.

---

## 6. Fourier/Walsh diagnostic and its gauge-dependence (honest negative)

Unnormalised Walsh/character transform `H^{tensor 4}` is applied exactly
(entries ±1 over `F_2^r`; `zeta_3` exponents over `Z_3^2`). Canonical
representatives:

| tensor | Fourier support | nonzero coefficient distribution |
|---|---|---|
| `T_F2_2_trivial` | 16 | all `16` (16 entries) |
| `T_F2_2_pauli` | 64 | `+-8` (48 of `+8`, 16 of `-8`) |
| `T_F2_3_trivial` | 64 | all `64` |
| `T_F2_3_k1` | 256 | `+-32` (192 of `+32`, 64 of `-32`) |
| `T_Z3_2_trivial` | 81 | all `81` |
| `T_Z3_2_nondeg` | 729 | all modulus `27`: `27` (405), `27 zeta_3` (162), `-27-27 zeta_3 = 27 zeta_3^2` (162) |

Observed pattern `support = d^3/|R|` and constant magnitude
`d^{3/2}|R|^{1/2}` for these canonical representatives matches Parseval:
`||H^{tensor 4} T||^2 = d^4 ||T||^2 = d^6`, support `d^3/|R|` gives
`c^2 = d^6 / (d^3/|R|) = d^3 |R|`.

**Gauge-dependence refutation of using Fourier support as an LU invariant.**
Across all 16 `F_2^2` cocycles, supports take values `{16:1, 64:9, 256:6}`
(counting cocycles; see `results.json` `gauge_dependence_all_16_F2_2_cocycles`).
Restricting to the 8 `beta=0` cocycles (all LU-equivalent to trivial by §4),
supports include 16, 64 and 256. Hence Fourier support is a **basis-dependent**
diagnostic: it separates chosen representatives, but it is not a local-unitary
or GL invariant and cannot replace PT/rigidity. This is an honest negative about
prior/naive use of Fourier supports; no separation claim rests on it.

---

## 7. 3-party algebra tensors, Alder–Strassen windows, and the cost of noncommutativity

For every `G,alpha`, `A_{G,alpha}` has support `d^2`, is balanced, concise and
connected, and has complete labelled profile `[d,d,d]` on the three 3-party
cuts (all flat eigenvalue `1/d`), independent of `G,alpha` (same support
argument as Theorem A; exact certificates for 12 records including `Z_3^2` and
D4/Q8). Its tensor rank is the multiplication rank of `C^alpha[G]`. Alder–
Strassen (`R(A) >= 2 dim A - t(A)`, `t(A)` = number of maximal two-sided ideals
= centre dimension for split semisimple `A`) gives:

| algebra kind | dim | centre `t` | Alder–Strassen lower | upper | exact? |
|---|---|---|---|---|---|
| `C^d` (trivial abelian) | `d` | `d` | `d` | `d` (Fourier) | exact `d` |
| `M_2^{oplus m}` (`F_2^2` m=1, `F_2^3` m=2, `F_2^4` m=4) | `4m` | `m` | `7m` | `7m` (m·Strassen 7) | exact `7m` |
| `C^4+M_2` (`D_4`, `Q_8`) | 8 | 5 | 11 | `4*1+7=11` | exact 11 |
| `M_3` (`Z_3^2` nondeg) | 9 | 1 | 17 | 27 (naive `3^3`) | open `[17,27]` |
| `M_4` (`F_2^4` k=2) | 16 | 1 | 31 | 49 (`M_4~=M_2(x)M_2`, `7^2`) | open `[31,49]` |

Consequences (exact single-copy rank gaps against the trivial algebra of same
order): `F_2^2` `4` vs `7` (Pauli); `F_2^3` `8` vs `14`; `F_2^4` `16` vs `28`
(k=1) and `16` vs `[31,49]` (k=2); `Z_3^2` `9` vs `[17,27]`; `D_4/Q_8` `11` vs
trivial `8` (gap 3); `D_4` vs `Q_8` both `11` (no gap). `F_2^2` pair: trivial
`A ~_GL <4>_3` (Fourier/Walsh invertible); Pauli `A ~_GL M_2` (Pauli basis
spans `M_2`); exact rank 4 vs 7. `M_2^{oplus m}` exactness uses Alder–Strassen
lower `8m-m=7m` and the `m`-term direct-sum upper from Strassen's 7-term
algorithm; the direct-sum caveat (rank of direct sum is not generally the sum
of ranks) is harmless here because the lower and upper bounds coincide at `7m`.

**What is and is not measurable.**
- *Single-copy internal algebra:* noncommutativity creates a positive exact
  cost (`d - |R|` lower gap for abelian algebras; exact when `M_2` blocks).
- *4-party `T_{G,alpha}`:* no cost in complete labelled spectra, exact rank,
  border rank, asymptotic rank (`d^2` all), or monomial lower bound. PT/Fourier
  invariants separate some tensors but are not known universal spectral points.
- *Asymptotic restriction / `omega`:* for `A_{F_2^2,trivial} ~ <4>_3` and
  `A_{F_2^2,Pauli} ~ M_2`, `Q~(M_2)=4` (Strassen 1987/1988, committed
  `round17_balcon` data) gives `A_trivial <=_asympt A_Pauli`. The reverse
  restriction `A_Pauli <=_asympt A_trivial` would imply
  `R~(M_2)=2^omega <= R~(<4>_3)=4`, hence `omega=2`. `omega` is open
  (`omega >= 2`), so strict asymptotic separation is **not** proved; no claim
  `omega > 2` or `omega = 2`.
- *Single-copy vs asymptotic for `C_4`/`F_2^2` trivial and `D_4`/`Q_8`:*
  rank/asymptotic rank equal (`d^2`; `11`), unseparated by PT.

The 3-party algebra tensor `A_{G,alpha}` is a linear image of a grouping of
`T_{G,alpha}`; its rank gap is not a 4-party restriction separation. No
graph/quantum/physics interpretation is claimed.

---

## 8. Monomial/tri-colored subrank, class K blindness, no spectral/geometric price

**Monomial correspondence.** For `G=F_2^r`, `T_{G,alpha}^{tensor n}` has support
`{(A,B,A+B,A+B)}` on `G^n = F_2^{r n}`. A coordinate box matching selects
`A_i,B_i,C_i=A_i+B_i` with no cross relation `A_i+B_j=C_k` for `(i,j,k)` not
all equal: exactly a tri-colored sum-free set in `F_2^{r n}` (Kleinberg
Definition 1). Conversely such a set yields a box matching. Since the
first-party projection of a matching is injective, party-0 diagonal scaling by
`alpha(a,b)^{-1}` removes all cocycle phases (entries ±1; invertible diagonal
map), so `Q_M(T_{G,alpha}^{tensor n}) = tcsf(F_2^{r n})` is independent of
`alpha` and of the twisted algebra. This reproduces/generalises committed
`R17PAULI`/`R17BALCON` (`r=2`).

**Conditional on Kleinberg** (Theorem 1 upper `< 6 C(m,floor(m/3))`; Section 3
lower `> C(m,floor(m/3)) 2^{-sqrt(16m/3)}` for large `m`; set `m=rn`):
`Q~_M(T_{G,alpha}) = 2^{r H_2(1/3)}` with exact constants
`c_r^3 = 3^{3r}/2^{2r}`:
- `r=1`: `3/2^{2/3} in [1889881/10^6, 1889882/10^6]`, `< 2`;
- `r=2`: `(729/16)^{1/3} in [3571652/10^6, 3571653/10^6]`, `> sqrt(6)`,
  `< 4` (strictly sharpens committed `[sqrt(6),4]`);
- `r=3`: `27/4 = 6.75 < 8`;
- `r=4`: `(531441/256)^{1/3} in [12756700/10^6, 12756701/10^6]`, `< 16`.
All brackets are exact integer inequalities. Finite `n=1` exhaustive box maxima
(order `<=4` cap): `F_2^1` max `1`, `F_2^2` max `2` (50625 nonempty boxes
enumerated; 15568 valid matching boxes). Bounded; no finite scan promoted to
an asymptotic theorem. This is conditional on the external Kleinberg premiss
and constructs no spectral point.

**Class K blindness.** Every `T_{G,alpha}` pair of order `d` has identical
complete labelled all-cuts-flat profiles. Therefore all cut ranks/gauge points,
all CVZ lower quantum functionals `E_theta` for every `theta` (crossing
included), all groupings, singleton support functionals over `C`, and laminar
upper quantum functionals (where maximal-rank flat or by the committed flat
matched-pair evaluation) take equal values. Exact log2-rank sums for `F_2^r`
profiles `[d,d,d^2,d,d^2,d,d]` (`d=2^r`, exponents `[r,r,2r,r,2r,r,r]`):
uniform over 7 bipartitions `9r/7` (`18/7` for `r=2`, `27/7` for `r=3`);
uniform over the three 2|2 cuts `5r/3` (`10/3`, `5`); uniform over four
singletons `r` (`2`, `3`); laminar pair `{0}`,`{0,1}` `r`. Identical across all
groups/cocycles of the same order `d` (for non-powers of 2 the logarithms are
symbolic; the values still depend only on ranks, which match).

**No constructed spectral/geometric price separator.** No universal spectral
point in class K separates any matched all-cuts-flat pair here; under the
committed Round-16 Euclidean price convention `H(T;x)=W(S) log2 F_S(T)`, any
class-K `F_S` gives equal prices. Exotic spectral points (e.g. ALP26-type
abstract points cited in committed sibling notes) have no explicit values on
these tensors. This is a scoped no-go, not a no-go over all possible spectral
points; absence of a constructed separator is not impossibility.

---

## 9. Obstructions, open ledger, residual risks

**Scoped obstruction/no-go results (declared finite families):**
1. All 4-party `T_{G,alpha}` have identical complete labelled flat spectra
   and exact rank = border rank = asymptotic rank `d^2`; no rank/asymptotic-rank
   separation in this family.
2. Noncommutativity of the internal twisted algebra is not visible to complete
   bipartite spectra, exact/asymptotic rank of `T`, or monomial subrank; it is
   visible to PT rank (`d^2/|R|`), centre dimensions, and exact Wedderburn type.
3. Class-K spectral points and Round-16 class-K geometric prices are blind on
   matched all-cuts-flat pairs.
4. Fourier/Walsh support is basis-dependent and varies within an LU class; it
   cannot certify non-LU/GL.
5. `+`-gauge classes of `+-1` cocycles are finer than LU classes (`r=2`: 8 vs
   2); interpreting them as distinct LU orbits is refuted by explicit `Q(i)`
   diagonal unitaries.
6. No unconditional distinct asymptotic restriction class is established; the
   Pauli algebra pair's reverse asymptotic restriction implies `omega=2`.

**Open problems / limits:**
- `omega > 2` (`R~(M_2)=2^omega`) open; exact `R(M_3)`, `R(M_4)` open within
  `[17,27]`, `[31,49]`.
- Exact `Q~` of `T_{G,alpha}` for `F_2^r` in `[2^{rH_2(1/3)}, 2^r]` open;
  whether cocycles give different `Q~` open.
- No explicit exotic spectral point or non-K geometric price separating any
  pair; no unconditional asymptotic restriction separation.
- General finite abelian `G` monomial asymptotics (e.g. `Z_3^2`, odd
  characteristic tri-colored sum-free sets) not evaluated; only finite
  profiles/PT/algebras certified for `Z_3^2`.
- Nonabelian `H^2(G,C*)` / projective-representation classification not
  attempted beyond trivial-cocycle `D_4`/`Q_8` certificates; no PT rank formula
  claimed for nonabelian groups (`D_4/Q_8` PT=20 computed directly).
- Bounded caps only; no finite computation proves an all-`n` or asymptotic
  statement. No graph/quantum/physics overclaims.

**Residual risks:**
- External theorems cited (Alder–Strassen 1981, Strassen 1969, Winograd 1971,
  Strassen 1988, CVZ 2018, Kleinberg 2016) are not reproved from first
  principles; only exact statements and small finite consequences are used.
  Winograd 1971 metadata comes from Crossref reference list/committed notes due
  to HTTP 429 on direct fetch.
- The abelian PT rank formula proof uses standard cocycle/alternating-bicharacter
  cohomology and character orthogonality, checked explicitly on orders
  4,8,9,16; extension to arbitrary finite abelian `G` is symbolic.
- The `Q(i)` LU solution for all 16 `F_2^2` cocycles is finite; the general
  unit-modulus coboundary argument uses absolute-value additivity on finite `G`.
- Unseparated pairs (`C_4` vs `F_2^2` trivial; `D_4` vs `Q_8` trivial) are not
  claimed to be equal or distinct LU orbits.
- `F_2^4` cocycle counts are exact linear algebra (`2^21` not enumerated);
  finite enumeration is only `r=2,3`.

---

## 10. Sources with exact versions, URLs, theorem numbers

1. **A. Alder, V. Strassen**, *On the algorithmic complexity of associative
   algebras*, Theoretical Computer Science 15(2) (1981) 201–211,
   DOI `10.1016/0304-3975(81)90070-0`,
   <https://doi.org/10.1016/0304-3975(81)90070-0>. Crossref response
   `my0rx88tpumqf0`; publisher fetch HTTP 403. Used: lower bound
   `R(A) >= 2 dim A - t(A)` for finite-dimensional associative algebras
   (`t(A)` maximal two-sided ideals). No other theorem used.
2. **V. Strassen**, *Gaussian elimination is not optimal*, Numerische
   Mathematik 13 (1969) 354–356, DOI `10.1007/BF02165411`,
   <https://doi.org/10.1007/BF02165411>. Crossref response `my0rx885jh4ow1`.
   Used: `R(M_2) <= 7` (7-term algorithm).
3. **S. Winograd**, *On multiplication of 2 x 2 matrices*, Linear Algebra and
   its Applications 4 (1971) 381–388, DOI `10.1016/0024-3795(71)90009-7`,
   <https://doi.org/10.1016/0024-3795(71)90009-7>. Direct fetch HTTP 429;
   metadata in Crossref reference list of Alder–Strassen (`my0rx88tpumqf0`) and
   committed `round17_isospectral` notes. Used: `R(M_2) >= 7`; combined with
   Strassen 1969 gives `R(M_2)=7`.
4. **V. Strassen**, *The asymptotic spectrum of tensors*, Journal für die reine
   und angewandte Mathematik 384 (1988) 102–152, DOI
   `10.1515/crll.1988.384.102`, <https://doi.org/10.1515/crll.1988.384.102>.
   Crossref response `my0s18btru8hhh`. Used via CVZ/committed data: asymptotic
   spectrum, `R~(M_2)=2^omega`, `Q~(M_2)=4` (as recorded in committed
   `round17_balcon` data).
5. **A. Gordienko, O. Schnabel**, *On weak equivalences of gradings*,
   arXiv:1704.07170v2 (11 May 2018), <https://arxiv.org/abs/1704.07170>. Full PDF
   response `my0rqjnshezg4e`. Used: Section 2.1 p. 4 definitions of normalised
   2-cocycle, twisted group algebra `F^sigma G` with `u_g u_h = sigma(g,h) u_{gh}`,
   `H^2(G,F^times)`, alternating bicharacter
   `beta(g,h)=sigma(g,h)sigma(h,g)^{-1}` for finite abelian `G`, semisimple
   Artin–Wedderburn decomposition over algebraically closed field when
   `char F` does not divide `|G|`. No graded-isomorphism criterion used; small
   decompositions verified directly.
6. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the asymptotic
   spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018), J. Amer. Math. Soc.
   36(1) (2023) 31–79, DOI `10.1090/jams/996`,
   <https://arxiv.org/abs/1709.07851>. Abstract response `my0rpvpm7ofn59`; full
   PDF response `my0rq7oka6kxhx`. Used: Section 1.1 restriction/subrank/
   asymptotic subrank/rank; Section 1.2 Theorem 1.1, Example 1.4 (gauge points),
   Proposition 1.6 (`Q~=min`, `R~=max`), Remark 1.7 (`Q~,R~` not spectral
   points); Section 3 Theorem 3.30/Corollary 3.31 singleton quantum functionals;
   Section 5 Corollary 5.7 asymptotic slice rank over `C`.
7. **R. Kleinberg**, *A nearly tight upper bound on tri-colored sum-free sets in
   characteristic 2*, arXiv:1605.08416v1 (26 May 2016),
   <https://arxiv.org/abs/1605.08416>. Abstract response `my0rpvm5wpeggk`; full
   PDF response `my0rq6o8ddapbj`. Used: Definition 1 (tri-colored sum-free set),
   Definition 2 (perfectly matched sequence), Theorem 1 (`|T| <= 3 dim L_{m,d}`,
   `d=floor((p-1)m/3)`; `p=2` gives `< 6 C(m,floor(m/3))`), Section 3 lower bound
   `> C(m,floor(m/3)) 2^{-sqrt(16m/3)}` for sufficiently large `m`. Conditional
   external premiss; independently reproduced/audited in committed
   `round17_tcsf`/`round17_tcsf_audit` and used in `round17_pauli`/`round17_balcon`.
8. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), <https://arxiv.org/abs/2611.34664>.
   Abstract response `my0s18blzqxq9l`; unrefereed preprint. Context only:
   fixed-tensor spectrum is a closed interval; laminar/non-crossing quantum
   functionals spectral. No explicit values used.
9. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2 (18 Sep
   2026), <https://arxiv.org/abs/2604.18283>. Abstract response
   `my0s187c9x1o04`; unrefereed preprint. Context only for class-K scope;
   no values used.
10. **Committed Round-17/16 sibling lanes read as committed text only (no
    imports):** `round17_pauli` (Pauli pair PT 4/16, profiles, class-K blindness,
    monomial subrank); `round17_fourparty_nonflat` (twisted order-4 pair, C^4 vs
    M_2, 16 cocycles, 8 `+-1` gauge classes, rigidity context); `round17_isospectral`
    (group tensor support `d^3`, D4/Q8 isospectrality, rigidity lemma `R17ISO-02`,
    Alder–Strassen rank 11); `round17_balcon` (`Q~(M_2)=4`, `R~(M_2)=2^omega`,
    conditional Kleinberg constant, master table, class-K log sums);
    `round17_endpoint_exact`/`round17_k4_subrank` (endpoint context);
    `round16_euclidean_chart` (Round-16 price convention).
11. **Elementary/standard arithmetic:** exact integer cube-root brackets,
    GF(2) RREF, binomial entropy asymptotic `C(rn,floor(rn/3))^{1/n} ->
    2^{rH_2(1/3)}` with `H_2(1/3)=log_2 3 - 2/3`, all in `core.py`; no decimal
    arithmetic used.

**Novelty comparison (modest, no priority claim).** Standard definitions,
Alder–Strassen, Strassen/Winograd `M_2` rank, CVZ asymptotic spectrum, and
Kleinberg tri-colored bounds are external. The F_2^2 Pauli pair, PT rank 4 vs
16, and class-K blindness were established in committed `round17_fourparty_nonflat`/
`round17_pauli`; this lane independently recomputes them and adds: the universal
flat profile and exact asymptotic rank `d^2` for all finite groups/cocycles;
the abelian PT rank formula `|G|^2/|R|` with explicit finite certificates across
orders 4,8,9,16; the exact cocycle/algebra count tables and `Q(i)` LU collapse
of all 16 `F_2^2` cocycles; the `Q(zeta_3)` `Z_3^2` clock-shift `M_3` certificate;
the 3-party Alder–Strassen exact rank windows and internal-algebra cost ledger;
the gauge-dependence refutation of Fourier support as an LU invariant; and the
explicit obstruction/spectral-price ledger. No broad priority claim is made.

---

## 11. Deterministic reproduction and test coverage

`python3 -m experiments.round18_algebraic_sep.run_all` writes
`data/results.json` (canonical sorted JSON; exact strings/ints/bools/None only,
no `Fraction(` text) and `manifest.json` (SHA-256 of `results.json` and all owned
paths plus the test file). `tests/test_round18_algebraic_sep.py` checks:
- schema/prefix/owner/round and manifest hashes against committed files;
- deterministic rebuild equality with the committed `results.json`;
- the 15-claim ledger (9 columns, allowed statuses, prefix/owner/round);
- no float/complex literals, forbidden imports or sibling imports in lane
  modules, and no `Fraction(` in results JSON;
- all 11 checks (`summary.all_checks_passed`), including independent recomputation
  of profiles (all 14/6 cuts, exact `K^2=cK`), exact ranks/asymptotic ranks,
  power-support checks, cocycle counts and `Q(i)` LU solutions, algebra
  associativity/centre/explicit representations/Alder–Strassen windows, PT ranks
  and charpolys, Fourier canonical values and gauge dependence, monomial
  constants/brackets/box maxima, class-K log sums, and source/startup provenance.

Bounded exact computations are finite certificates only; every asymptotic claim
is either proved symbolically in these notes or cited with exact version/theorem
number, and every Kleinberg-dependent bound is explicitly conditional on the
cited external theorem.

---

## Post-audit correction (coordinator, after round18_algebraic_restriction)

The balanced 1-uniform rigidity lemma used in Sections 5/7 is **false**: GHZ_3 and GHZ_4 are balanced yet have invertible nonunitary local stabilizers diag(1,2), diag(1,1/2), I (R18AR-04). PT rank remains a valid LU invariant, so the 11 differing-PT pairs are non-LU; their non-GL and single-copy restriction-incomparability are now proved by the slice-space determinant GL invariant (R18AR-06) plus full-rank singleton rigidity (R18AR-08), not by balanced rigidity.
