# Round-18 Wave-9 lane `round18_operator_algebra3` — operator/slice-algebra/representation invariants and noncommutative rank for matched-profile tensors

Owner `round18-operator-algebra3` · round 18 · goal `my0rmxio-n1hkoc` ·
claim prefix `R18OA3-` · directory `experiments/round18_operator_algebra3/` ·
test file `tests/test_round18_operator_algebra3.py` · base commit `1c9c316`.

Commands:

```bash
python3 -m experiments.round18_operator_algebra3.run_all
python3 -m pytest -q tests/test_round18_operator_algebra3.py
```

Owned paths only: `experiments/round18_operator_algebra3/**` and
`tests/test_round18_operator_algebra3.py`.  Committed sibling lanes and root
documents are read at most as committed text (`notes.md`, `claims.tsv`,
`data/results.json`), never imported, executed or edited.

All central arithmetic is exact: Python `int` and `fractions.Fraction` over `Q`,
pairs over `Q(i)` (`a + b i`, `i^2 = -1`) and pairs over `Q(zeta_3)`
(`a + b zeta`, `zeta^2 = -1 - zeta`).  There is **no floating point, no
randomness, no wall clock, no third-party numerical library and no sibling-lane
import** in `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`.  Bounded finite computations carry
declared caps (`data/results.json.checks.C11.result.caps`) and certify finite
facts only; no finite computation is promoted to an unbounded or asymptotic
theorem.  No `omega > 2`, priority or novelty claim is made.

**Startup primary-literature verification (executed before lane files were
finalised).**  `web_search` response id **`my10dxtfkjuws3`** (three queries:
CVZ `arXiv:1709.07851` spectral-point axioms; Yamaguchi `arXiv:1405.1900`
group-determinant factorization; irreducibility of the generic determinant and
epsilon-contraction tensor invariants).  Confirmed from the search results:
the four universal spectral-point axioms (restriction monotonicity, additivity,
multiplicativity, normalization); Yamaguchi's Frobenius-style group determinant
factorization (`arXiv:1405.1900`, plus `arXiv:1610.06047` for abelian
subgroups); irreducibility of the generic `n x n` determinant via the
irreducible determinantal variety of rank `<= n-1` matrices and the
epsilon-contraction formula for `det`.  Exact URLs and the used statements are
in `data/results.json.checks.C11.result.sources` and Section 9.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact certificate agreeing with cited
or committed sibling values), **refuted** (explicit exact counterexample),
**negative**, **open**.

---

## 0. Short verdict

1. **The matched families are reconstructed and re-certified.**  All 12
   declared group/cocycle records (`C_4`, `F_2^2` trivial/Pauli, `F_2^3`
   trivial/k1, `F_2^4` trivial/k1/k2, `Z_3^2` trivial/nondeg, `D_4`/`Q_8`
   trivial) have exact group and normalised unit-modulus 2-cocycle
   certificates (`d^3` triples checked, **0 violations**), and all **14**
   labelled cuts have exact Gram rank/flatness matching canonical ranks
   `[d, d, d^2, d, d^2, d, d]` with balanced, concise and connected flags true.
   The non-group pairs `OA_+`/`OA_-` (profile `[4,16,16,4,16,4,4]`, all flat)
   and the function-lift pair `m0`/`m1` (profile `[4,12,12,4,12,4,4]`,
   non-flat with exact eigenvalue distribution `2^4, 1^8` on the `2|2` cuts)
   are matched.  15 matched-profile pairs are enumerated (`C02`).
2. **New slice-space invariant package (`C03`).**  For the three labelled `2|2`
   cuts of 11 small tensors: exact `dim W` (= cut flattening rank), an explicit
   `maxrank(W)` witness, the trace-orthogonal dual `W^perp` with exact
   dimension `d^2 - dim W`, and a certified `maxrank(W^perp)` (witness plus
   vanishing-minor certificate, or the full-matrix-space shortcut).  The
   group-basis family is blind on cuts `02|13` and `03|12` because `W = Mat_d`
   there, and blind on `01|23` because `dim W = d` and `maxrank(W^perp) = d`.
3. **New GL-invariant separation of the non-group pair `m0`/`m1` (Theorem
   OA3-3, `C04`).**  On cut `0,3|1,2` the dual slice-space maxrank is **exactly
   3 for `m0`** (rank-3 witness + vanishing of all 4x4 minors of the 4-dim
   space `W^perp`) and **exactly 2 for `m1`** (rank-2 witness + a 2-dimensional
   common kernel of every element of `W^perp`).  `maxrank(W^perp)` is a GL^4
   invariant; both tensors are concise (singleton flattening ranks 4), so
   full-rank singleton rigidity (Lemma OA3-2) forces every single-copy
   restriction between them to be a GL equivalence.  Hence `m0` and `m1` are
   **non-GL and single-copy restriction-incomparable in both directions**.
   The same pair is also non-LU by exact partial-transpose ranks (`14` vs `12`
   on cut `01`, `16` vs `14` on cut `02`).
4. **New absolute GL^4 invariant separating `OA_+` from `OA_-` (Theorem OA3-4,
   `C07`, `C08`).**  The degree-4 epsilon contraction
   `I(T) = sum T_a T_b T_c T_d prod_k eps[a_k,b_k,c_k,d_k]` is a relative GL^4
   invariant with character `prod_k det(A_k)` (unique up to sign at degree 4),
   and `R(T) = det(flattening_{01|23}) / I(T)^4` is an **absolute** GL^4
   invariant.  Exact values: `I(OA_+) = 96`, `det = +1`,
   `R(OA_+) = 1/84934656`; `I(OA_-) = 48`, `det = -1`,
   `R(OA_-) = -1/5308416` (ratio `-16`).  Therefore `OA_+` and `OA_-` are
   **not GL equivalent** (hence not LU equivalent), and with singleton
   flattening ranks 4 they are single-copy restriction-incomparable in both
   directions.  Ratios of the three flattening determinants are blind (all
   three flip sign together), diagonal `+-1` local maps do not relate them
   (`delta_(0,0)` is outside the 13-dimensional diagonal sign span, exact GF(2)
   certificate), and all partial-transpose ranks coincide (`16,16,16`).
   Other exact values: `I(F_2^2 trivial) = 192`, `I(F_2^2 Pauli) = 0`,
   `I(K4) = 288`, `I(m0) = I(m1) = 0`, `I(<2>_4) = 0`.
5. **Wedderburn block determinant identity (`C05`, Theorem OA3-1).**  For all
   12 records the declared twisted-group-algebra blocks (sizes `[1]^4`,
   `[1]^4`, `[2]`, `[1]^8`, `[2,2]`, `[1,1,1,1,2]`, `[1,1,1,1,2]`, `[1]^16`,
   `[2]^4`, `[4]`, `[1]^9`, `[3]`, sum of squares `= d`) satisfy exact
   multiplication `rho(a)rho(b) = alpha(a,b)rho(ab)` and full image spans `m^2`;
   the slice pencil determinant equals a **constant, probe-independent**
   multiple of `prod_blocks det(rho_block(z))^m` at every deterministic probe
   (constant `-1` for `C_4`, `F_2^2` Pauli, `D_4`, `Q_8`; `+1` otherwise; over
   `Q`, `Q(i)` and `Q(zeta_3)`); every 2-dimensional block determinant has
   symmetric matrix rank **4** and is therefore irreducible over `C`.
6. **Factor-degree ledger and all-`n` separation (Theorem OA3-2, `C06`).**
   Because each block of size `m` contributes an irreducible degree-`m` form
   with multiplicity `m`, the irreducible-factor-degree multiset of the slice
   determinant at `n = 1` is `{1}` (trivial abelian records), `{2}`
   (`F_2^2` Pauli, `F_2^3` k1, `F_2^4` k1), `{3}` (`Z_3^2` nondeg), `{4}`
   (`F_2^4` k2) and `{1,2}` (`D_4`, `Q_8`).  At tensor power `n` uniform-block
   records have multiset `{m^n}` and `D_4`/`Q_8` have degree set
   `{1,2,...,2^n}` (block multisets and sums of squares verified at `n=1,2,3`).
   Hence **`F_2^4` k1 vs k2 are separated for every `n`** (`{2^n}` vs `{4^n}`;
   at `n = 2` the exact multisets are `{4:64}` vs `{16:16}`), resolving the last
   open pair of the committed `round18_algebraic_restriction` ledger, and
   **11 of the 13** same-order matched pairs are separated for all `n`.  The
   two unseparated pairs are `(C_4 trivial, F_2^2 trivial)` and `(D_4, Q_8)`.
   Tensor-power structure certified exactly: `T_{F_2^2 trivial}^{tensor 2} =
   T_{F_2^4 trivial}` and `T_{F_2^2 Pauli}^{tensor 2} = T_{F_2^4 k2}`
   coefficient-wise on 256 support entries.
7. **Refutations of candidate spectral points / monotone invariants (`C10`).**
   (i) `maxrank(W^perp)` is **not restriction-monotone**: for `OA_+`
   (`W = Mat_4`, `W^perp = 0`, value `0`) the singular restriction
   `S = (E_00 x E_00 x I x I) OA_+` has `dim W = 1` and `maxrank(W(S)^perp)
   >= 2` (exact increase `0 -> 2`).  (ii) `maxrank(W^perp)` fails
   normalization on unit tensors (`<1>_4: 0`, `<2>_4: 2`, `<3>_4: 3`,
   `<4>_4: 4` against `phi(<r>_4) = r`).  (iii) the candidate "maximal
   irreducible factor degree of the slice determinant" fails normalization
   (`<r>_4` of local dimension `r` has slice pencil `diag(lambda_0,...,
   lambda_{r-1})`, `r` distinct linear factors, value `1` for every
   `r = 1,2,3,4`).  (iv) `I` fails normalization.  **No new universal spectral
   point and no new multiplicative invariant is constructed.**
8. **Negative findings preserved (`C09`, `C03`, `C05`).**  `D_4` vs `Q_8` and
   `C_4` trivial vs `F_2^2` trivial are unseparated by every invariant computed
   here (identical block sizes, identical factor-degree pattern, identical
   slice table rows, identical partial-transpose ranks on `01` (`20` and `4`)).
   Committed sibling text (`round17_regular`, `R17REG-07`) cites an explicit
   `D_4 -> Q_8` local unitary over `Q(sqrt(2), i)`; it is **not** recomputed
   here and is recorded as cited only.  Partial-transpose ranks are LU-only
   (not GL invariant); they are reported as a diagnostic table.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json.checks.C11.result.definitions` and
`...caps`.

- Parties `{0,1,2,3}`; labelled cut `A` encoded by a 4-bit mask (14 masks).
  **Balanced**: every singleton reduced state flat of rank `d`; **concise**:
  singleton flattening ranks equal `d`; **connected**: every cut rank `> 1`.
- **Group-basis tensor** `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,ab>`
  (support `d^2`).  The inverse-output convention `|a,b,ab,(ab)^{-1}>` differs
  by the local permutation `g -> g^{-1}` on party 3, hence is GL-equivalent.
- **OA tensors** `OA_pm = sum_{i,j in GF(4)} (+-1) |i,j,i+j,i*omega+j>` with
  `omega^2 = omega+1`, phase `-1` at `(0,0)` for `OA_-` (support 16).
- **Function-lift tensors** `m_phi,s = sum_{a,b in F_2^2} s(4a+b)
  |a,b,a+b,phi(4a+b)>` with the declared integer tuples `PHI_M0, SIGNS_M0,
  PHI_M1, SIGNS_M1` from committed `round18_algebraic_asymptotic` text
  (support 16, `+-1` amplitudes).
- **Restriction** `S <= T` iff `S = (A_0 x ... x A_3) T`; **GL equivalence**
  requires all `A_i` invertible.
- **Slice space** `W(T)` on a labelled `2|2` cut `(row, col; fixed)`: the span
  of the `(row, col)` slice matrices indexed by the `fixed` legs; `dim W`
  equals the cut flattening rank.  **Dual slice space**
  `W^perp = {Y : tr(Y^T M) = 0 for all M in W}`.  Under invertible local maps
  `W -> P W Q^T` and `W^perp -> P^{-T} W^perp Q^{-T}`, so `dim W^perp` and
  `maxrank(W^perp)` are GL^4 invariants.
- **`maxrank(W) = max{rank M : M in W}`** (Derksen–Makam commutative rank,
  Definition 1.3).  **`ncrank`** (non-commutative rank) is certified here only
  by explicit shrunk subspaces (upper bounds: common kernel dimension and
  common image dimension) and explicit `M_2`-blow-up witnesses (lower bounds);
  exact values are flagged.
- **Slice determinant** `D_T(lambda) = det(sum_g lambda_g M_g)` for the
  `0,1|2,3` slice pencil `M_lambda[a][b] = lambda_{a*b} alpha(a,b)`; its
  irreducible factor-degree multiset is a GL^4 invariant.
- **Relative/absolute GL invariants** `I(T)` and `R(T)` as in Section 0 item 4.
- **Fields**: `Q`, `Q(i)` (D_4/Q_8 character and 2-dimensional blocks),
  `Q(zeta_3)` (`Z_3^2` records).  `C` only in cited statements.
- **Caps** (`data/results.json.checks.C11.result.caps`): 12 records; orders
  `4, 8, 9, 16`; max support 256; 14 labelled cuts per tensor; max Gram block
  16; dual slice-space analysis only for local dimension `d <= 8`; minors rank
  cap 3; blow-up witness combo cap 120; deterministic probes 5/4/2/3 for
  `d = 4/8/9/16`; charpolys only for the seven rational `d = 4` tensors on cut
  `01`; power ledger `n in {1,2,3}`; epsilon-invariant support cap 256.
  A bounded computation certifies a finite fact only.

---

## 2. Lemma OA3-2 (full-rank singleton rigidity; re-proved in-lane)

> If `S, T` are same-format 4-party tensors with singleton flattening ranks
> `d` and `S = (A_0 x ... x A_3) T`, then every `A_i` is invertible.

*Proof.*  Fix `i` and view the `i`-flattening as a `d x d^3` matrix `M_T` of
full row rank `d` with right inverse `R`.  Then `M_S = A_i M_T C`, so
`d = rank(M_S) <= rank(A_i M_T) = rank(A_i) <= d` (using
`rank(A_i) >= rank(A_i M_T R)`).  Hence `rank(A_i) = d`.  ∎

Consequences: any single-copy restriction between two concise same-format
tensors is a GL equivalence; therefore a GL^4-invariant difference certifies
**non-GL and single-copy restriction incomparability in both directions** (no
asymptotic, monotone or spectral-point claim).  This is the committed
`round18_algebraic_restriction` Lemma AR-2, re-proved here so the lane does not
depend on sibling code.

---

## 3. Theorem OA3-1 (slice determinant and Wedderburn blocks)

Let `G` be finite abelian and `alpha` a normalised unit-modulus 2-cocycle with
twisted group algebra `C^alpha[G] = bigoplus_{k=1}^{|R|} M_{m_k}(C)`
(Artin–Wedderburn; `sum_k m_k^2 = |G|`).  Then for the slice pencil
`M_lambda[a][b] = lambda_{ab} alpha(a,b)`:

1. (**column-shift reduction**) after the column permutation `b -> b^{-1}`,
   `det(M_lambda)` equals a constant multiple of the determinant of the left
   regular matrix of `z = sum_g lambda_g u_g`, hence
   `det(M_lambda) = c * prod_k det(rho_k(z))^{m_k}` with `c` independent of
   `lambda`.
2. (**irreducibility**) for each block `k`, the images `rho_k(u_g)`
   (`g in G`) span `M_{m_k}`; hence `det(rho_k(z))` is the determinant of a
   generic `m_k x m_k` matrix in `m_k^2` independent linear forms and is
   irreducible over `C` (the generic determinant is irreducible; the
   determinantal variety of rank `<= m-1` matrices is irreducible).
3. (**factor degrees**) therefore the irreducible-factor-degree multiset of
   `D_T` is `{m_k}` with multiplicity `m_k` per block (total degree
   `sum_k m_k^2 = |G|`), up to collisions between proportional block
   determinants which can only increase multiplicities, never change degrees.
4. (**powers**) `T_{G,alpha}^{tensor n} = T_{G^n, alpha^{tensor n}}` and
   `C^{alpha^{tensor n}}[G^n] = (C^alpha[G])^{tensor n}`, whose blocks are
   tensor products of blocks; so uniform block size `m` gives factor-degree
   multiset `{m^n}` at power `n`, and a mixed multiset gives the closure of its
   products (for `D_4`/`Q_8`, `{1,2,...,2^n}`).

In-lane exact certificates: block multiplication and full image spans for all
12 records; the probe identity of item 1 at 2–5 deterministic points per record
with a single constant ratio per record (`-1` for `C_4`, `F_2^2` Pauli, `D_4`,
`Q_8`; `+1` otherwise, in `Q`, `Q(i)`, `Q(zeta_3)`); symmetric-matrix rank `4`
(hence irreducibility) for every 2-dimensional block determinant; block
multisets and sums of squares at `n = 1,2,3`.  The general block formula and
irreducibility of the generic determinant are standard cited facts, not
reproved from first principles.

---

## 4. Theorem OA3-3 (`m0`/`m1` separation) and the slice invariant table

Invariant table (`C03`; `(dim W, maxrank W, dim W^perp, maxrank W^perp)`):

| tensor | `01\|23` | `02\|13` | `03\|12` |
|---|---|---|---|
| `C_4`, `F_2^2` trivial, `F_2^2` Pauli | (4, 4, 12, 4) | full `Mat_4` (16, 4, 0, 0) | full `Mat_4` |
| `F_2^3` trivial | (8, 8, 56, >=2) | full `Mat_8` | full `Mat_8` |
| `F_2^3` k1 | (8, 8, 56, >=3) | full `Mat_8` | full `Mat_8` |
| `D_4`, `Q_8` | (8, 8, 56, >=2) | full `Mat_8` | full `Mat_8` |
| `OA_+`, `OA_-` | full `Mat_4` | full `Mat_4` | full `Mat_4` |
| `m0` | (12, 4, 4, 4) | (12, 4, 4, **3**) | (12, 4, 4, **3**) |
| `m1` | (12, 4, 4, 4) | (12, 4, 4, **3**) | (12, 4, 4, **2**) |

`m0`/`m1` certificates:
- `m0`, cut `03|12`: explicit rank-3 witness; the 4-dim space `W^perp` has
  **zero** nonzero 4x4 minors (i.e. its determinant form vanishes identically),
  so `maxrank <= 3` and hence `= 3`; `ncrank(W^perp) = 3` (common kernel
  dimension 1 gives upper bound 3 = maxrank).
- `m1`, cut `03|12`: explicit rank-2 witness; `W^perp` has a **2-dimensional
  common kernel**, so every element has rank `<= 2`; `ncrank(W^perp) = 2`.
- `m0`/`m1`, cuts `02|13` and `01|23`: equal values `3` and `4`.
- Both tensors are concise (singleton flattening ranks `4`) and have identical
  complete labelled profiles; the eigenvalue distribution on the `2|2` cuts is
  `2^4, 1^8` for both.

Therefore `maxrank(W^perp)` (GL^4 invariant) + Lemma OA3-2 give: `m0` and `m1`
are non-GL and single-copy restriction-incomparable in both directions.
Independent LU-level evidence: exact partial-transpose ranks `14` vs `12` on
cut `01` and `16` vs `14` on cut `02` (`C04`, `C09`).

---

## 5. Theorem OA3-4 (relative invariant `I` and absolute invariant `R`)

For four-party tensors with all local dimensions 4, let
`I(T) = sum_{a,b,c,d} T_a T_b T_c T_d prod_{k=0}^3 eps[a_k,b_k,c_k,d_k]`.
Under `(A_0 x ... x A_3) T` each epsilon factor contracts to `det(A_k)` times
the epsilon on the original indices, so `I` scales by `chi = prod_k det(A_k)`
(a relative GL^4 invariant of degree 4; by alternation of `eps`, all 24x24
slot-assignment patterns collapse to one invariant up to sign).  The `(0,1)|
(2,3)` flattening `X` scales by `chi^4`, so `R(T) = det(X) / I(T)^4` is
**absolute** GL^4 invariant wherever `I != 0` and `X` is invertible.

Exact values (`C07`, `C08`):

| tensor | `I` | `det(X_{01\|23})` | `R` |
|---|---|---|---|
| `OA_+` | `96` | `+1` | `1/84934656` |
| `OA_-` | `48` | `-1` | `-1/5308416` |
| `F_2^2` trivial | `192` | `0` | not defined |
| `F_2^2` Pauli | `0` | `0` | not defined |
| `K4` | `288` | `0` | not defined |
| `m0`, `m1` | `0` | `0` | not defined |
| `<2>_4` | `0` | `0` | not defined |

Covariance certificates: for the deterministic integer local GL maps
(`D2 = diag(2,1,1,1)` on two legs, shear `I + E_{01}` on the other two, so
`chi = 4`) applied to `OA_-` and to `F_2^2` trivial, `I` scales exactly by
`chi` and each flattening determinant by `chi^4`, and `R` is invariant
(4 certificates, all passing).

Consequences for `OA_+`/`OA_-`: not GL equivalent (hence not LU equivalent);
concise with singleton flattening ranks 4, so single-copy
restriction-incomparable in both directions.  Blind for this pair: all three
flattening-determinant ratios (each determinant flips sign together), all
partial-transpose ranks (`16,16,16`), the slice table (full `Mat_4` on every
cut), and diagonal `+-1` local maps (`delta_(0,0)` is not in the
13-dimensional diagonal sign span; the GF(2) system for a sign map
`a_i + b_j + c_k + d_l = delta_(0,0)` is inconsistent).

---

## 6. Partial-transpose and slice-algebra ledger (`C09`, `C05`)

Partial-transpose ranks on the three `2|2` cuts (exact, `C09`):
`C_4`/`F_2^2` trivial `(4,16,16)`; `F_2^2` Pauli `(16,16,16)`; `F_2^3`
trivial `(8,64,64)`; `F_2^3` k1 `(32,64,64)`; `D_4` and `Q_8` `(20,64,64)`;
`OA_+` and `OA_-` `(16,16,16)`; `m0` `(14,16,12)`; `m1` `(12,14,12)`.
CharPolys and trace powers `Tr(P^2), Tr(P^3)` are computed for the seven
rational `d = 4` tensors on cut `01` only (cap).  Partial-transpose rank is an
LU invariant and is **not** a GL invariant, so it is used only as a diagnostic
and for non-LU statements.

Slice algebra (`C05` block data): the generated algebra of the `01|23` slices
is `C^4` for `F_2^2` trivial and `Mat_4` for `F_2^2` Pauli, `D_4`/`Q_8` give
dimension `20`, consistent with committed sibling text; this is not used as a
separator because it is not GL invariant (committed `round18_geometry_monotones`
and `round18_spectral_monotones2` results).

---

## 7. No-go ledger (candidate spectral points refuted)

| candidate | axiom failed | exact witness |
|---|---|---|
| `maxrank(W^perp)` | restriction monotonicity | `OA_+` value `0` -> `S = (E_00 x E_00 x I x I) OA_+` value `>= 2` |
| `maxrank(W^perp)` | normalization | `<1>_4: 0`, `<2>_4: 2`, `<3>_4: 3`, `<4>_4: 4` vs `phi(<r>_4) = r` |
| `max irreducible factor degree of D_T` | normalization | `<r>_4` (local dimension `r`): `D = prod_{j<r} lambda_j`, value `1` for `r = 1,2,3,4` |
| `I(T)` (degree-4 relative invariant) | normalization | `I(<r>_4) = 0,0,0,24` for `r=1,2,3,4` (not normalized; "0 for all units" corrected) |
| flattening-determinant ratio | blind, not normalized | `OA_+`/`OA_-` ratios equal; determinant `0` for all group-basis tensors on cut `01` |

No new universal spectral point and no new multiplicative invariant is
obtained.  All functionals above are GL-orbit invariants of a fixed format;
none is promoted to an asymptotic monotone.  No witness was found that `I(T)`
is non-monotone under singular restrictions (small deterministic filter scan on
`F_2^2` Pauli keeps `I = 0`); recorded as open.

---

## 8. Negative / unseparated pairs and open ledger

- **`D_4` vs `Q_8`**: identical block sizes `[1,1,1,1,2]`, identical
  factor-degree pattern (`{1,1,1,1,2}` with multiplicities), identical slice
  table rows `(8,8,56,>=2)`, identical partial-transpose ranks `(20,64,64)`.
  Committed sibling text (`round17_regular` `R17REG-07`) cites the explicit
  Fourier local unitary over `Q(sqrt(2), i)`; **not** recomputed here.  If
  that equivalence holds, no GL/LU invariant or restriction test can separate
  the pair.
- **`C_4` trivial vs `F_2^2` trivial**: both factor-degree multiset `{1}` at
  every `n`, identical slice table rows `(4,4,12,4)` and full `Mat_4`
  elsewhere, identical partial-transpose ranks `(4,16,16)`.  GL orbit status
  remains **open**.
- **Group-basis family blind cuts**: on cuts `02|13` and `03|12` the slice
  space is the full `Mat_d`, so no slice-space invariant (dimension, maxrank,
  ncrank, dual invariants, rank loci) can separate matched group records there.

Open problems:

1. **OPEN-1** standard asymptotic restriction (`n+o(n)` copies) between any two
   matched-profile pairs: open in both directions.  The GL-orbit invariants
   proved here do not monotone-constrain rectangular maps.
2. **OPEN-2** exact `Q~`, `R~` of the matched 4-party tensors (for group-basis
   tensors `R~ = d^2` by support = crossing flattening rank, cited).
3. **OPEN-3** all-`n` GL non-equivalence of `D_4` vs `Q_8` and `C_4` vs
   `F_2^2` trivial (sibling text cites LU equivalence for `D_4`/`Q_8`).
4. **OPEN-4** dual slice-space invariants for `d = 16` records
   (`dim W^perp = 240`) exceed the lane cap.
5. **OPEN-5** `ncrank` of `d >= 8` slice spaces is bracketed only; exact
   where a shrunk-subspace upper bound meets a blow-up lower bound.
6. **OPEN-6** `maxrank(W^perp)` for `d = 8` dual spaces (`dim 56`) is a
   certified lower bound only (`2`, `3`, `2` for `F_2^3` trivial, `F_2^3` k1,
   `D_4`).
7. **OPEN-7** no non-monotonicity witness found for `I(T)`.
8. **OPEN-8** existence of any universal spectral point separating a
   matched-profile pair (committed sibling no-go results stand; none is
   constructed here).

Residual risks: the block formula and irreducibility of the generic determinant
are cited standard facts; probe identities are finite certificates; `R` is
defined only on the locus `I != 0`, `det X != 0`; partial-transpose ranks are
not GL invariants; no finite computation in this lane is promoted to an
asymptotic statement; no `omega > 2`, priority or novelty claim is made.

---

## 9. Primary sources (exact versions, URLs, labels)

Full machine-readable list in `data/results.json.checks.C11.result.sources`.

1. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018); J.
   Amer. Math. Soc. 36(1) (2023) 31–79; DOI `10.1090/jams/996`;
   <https://arxiv.org/abs/1709.07851>.  Used: restriction preorder, asymptotic
   restriction with `n+o(n)` copies, universal spectral point axioms (S1)–(S4),
   gauge points (Example 1.4), `Q~ = min xi`, `R~ = max xi` (Proposition 1.6).
   Provenance: cited in committed sibling text plus startup `web_search`
   response `my10dxtfkjuws3`.
2. **FROBENIUS_YAMAGUCHI14** — N. Yamaguchi, *Factorization of group
   determinant in some group algebras*, `arXiv:1405.1900v1` (8 May 2014),
   math.RT; <https://arxiv.org/abs/1405.1900>.  Used: Frobenius group
   determinant factorization (Theorem 8), dihedral/quaternion factorization
   (Theorem 20).  Provenance: committed sibling text plus startup search
   `my10dxtfkjuws3` (which also surfaced `arXiv:1610.06047`, abelian
   subgroups, not used).
3. **DM18** — H. Derksen, V. Makam, *Polynomial identity testing and
   non-commutative rank over C*, `arXiv:1606.06701`; J. Algebra 492 (2017).
   Used: commutative rank (Definition 1.3), non-commutative rank (Definition
   1.9, Lemma 1.8), `rk < ncrank < 2 rk` (Proposition 1.11).  Provenance:
   committed sibling text.
4. **GENERIC_DET** — irreducibility of the generic determinant `det_m` over
   `C` (zero set is the irreducible determinantal variety of rank `<= m-1`
   matrices; epsilon-contraction formula for `det`).
   <https://en.wikipedia.org/wiki/Determinantal_variety>, startup search
   `my10dxtfkjuws3`.
5. **R17REG** — committed lane `round17_regular` (`notes.md` `R17REG-07`,
   `R17REG-08`): explicit `D_4 -> Q_8` local unitary over `Q(sqrt(2), i)`;
   degree-4 LU invariant `256` vs `208` for `OA_+`/`OA_-`.  Read as committed
   text only; not recomputed here.
6. **COMMITTED SIBLINGS (text only)** — `round18_algebraic_restriction`
   (slice determinant pattern, Lemma AR-2, OPEN-4), `round18_algebraic_
   asymptotic` (`m0`/`m1` tuple data), `round18_geometry_monotones` (GF(4)
   `OA` correction, slice-algebra catalogue), `round18_operator_matroids` and
   `round18_spectral_monotones2` (`maxrank`/`ncrank` audits).

---

## 10. Reproducibility

```bash
python3 -m experiments.round18_operator_algebra3.run_all
python3 -m pytest -q tests/test_round18_operator_algebra3.py
```

The runner is deterministic (re-running gives byte-identical
`data/results.json`), takes about 2.5 s, and writes `data/results.json`
(`sort_keys=True, indent=2`, trailing newline, exact int/str/bool/list/dict
only) plus `manifest.json` with the SHA-256 of `data/results.json`, all owned
files and the test file, `results_bytes`, `check_count = 11`,
`assertion_count = 20`, `claim_count = 10`, `failures = []`.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`, `claims.tsv`,
`manifest.json`, `data/results.json`; tests:
`tests/test_round18_operator_algebra3.py`.
