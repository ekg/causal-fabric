# Round-18 Wave-10 lane `round18_monotone_frontier4` — four-party cut-rank-vector classification no-go, slice-rank candidate audit, Koszul-flattening monotonicity no-go and exact rank-candidate ledger

Owner: `round18-monotone-frontier4` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18MF4-` · directory `experiments/round18_monotone_frontier4/` ·
tests `tests/test_round18_monotone_frontier4.py` · base commit `4718877`.

Commands:

```bash
python3 -m experiments.round18_monotone_frontier4.run_all
python3 -m pytest -q tests/test_round18_monotone_frontier4.py
```

This lane owns only `experiments/round18_monotone_frontier4/**` and
`tests/test_round18_monotone_frontier4.py`.  Committed sibling lanes and root
documents are read at most as hashed text/JSON/TSV for provenance context;
they are never imported, executed or edited.  All central arithmetic is exact:
Python `int` and `fractions.Fraction` only.  There are **no floats, no RNG,
no wall clock, no third-party library and no sibling import** in `__init__.py`,
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Bounded scans carry declared caps in
`data/results.json["parameters"]["caps"]` and certify finite facts only; no
bounded scan is promoted to an unbounded or asymptotic theorem.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response id: `my106s59xvpfbd` (four queries: CVZ
spectral axioms; slice rank monotonicity/additivity/multiplicativity;
Derksen–Makam maxrank/ncrk; Landsberg–Ottaviani Koszul flattenings).
`fetch_content` response ids: `my106zovy2ls78` (Gowers arXiv:2105.08394
abstract; CVZ arXiv:1709.07851 abstract; Derksen–Makam arXiv:1606.06701
abstract; Alman Theory of Computing PDF full text), `my10cd33bgpkzi`
(arXiv:1010.1825 withdrawn + Guan arXiv:1510.00886 abstract), `my10cfj9xwzl7v`
(Landsberg–Ottaviani arXiv:1111.4567 abstract), `my10cjr4t42ctp` (CVZ
arXiv:1709.07851v3 HTML full text), `my10exo4e1g2hq` (Guan
arXiv:1510.00886v2 HTML), `my10f2e7sys6t2` (Landsberg–Ottaviani
arXiv:1111.4567v1 HTML).  Exact versions, URLs, DOIs, used statements and
declared ASCII snippet SHA-256 are in
`data/results.json["checks"]["sources_and_status"]` and Section 11.  No
priority or novelty is claimed over any cited author or committed sibling
lane.

Status labels: **proved** (exact argument and/or certificate in this lane),
**independently reproduced** (recomputed exact value/statement agreeing with a
committed sibling text), **conditional** (explicit cited external theorem is a
premiss), **refuted**, **open/negative**.

---

## 0. Short answer

The lane target is: explore and rigorously test new candidate normalized
additive/multiplicative restriction-monotone invariants (flattening-rank
inequalities, slice/matroid/operator-system quantities, support/entanglement
witnesses, polynomial evaluations, noncommutative-rank variants, exact
LP/rational certificates on declared small catalogues); prove exact separators
on balanced matched-profile pairs or exact axiom-failure no-gos.

**No new universal spectral point and no new separator of any balanced
matched-profile pair is constructed.**  New exact results:

1. **MF4-1 (proved): four-party cut-rank-vector classification no-go.**
   Extends the committed three-party SM2-1 theorem to `k = 4`: any function
   `phi` on nonzero 4-party tensors with values in `R_{>=0}` that depends only
   on the 7 canonical cut-flattening ranks and is normalized
   (`phi(<r>_4) = r`), additive under direct sum and multiplicative under
   tensor product equals one of the 7 single-cut flattening ranks `R_m`.
   Monotonicity is not used.  Exact proof certificate: seven explicit tensors
   (`<1>_4` and six rank-2 pair-GHZ tensors) realize a `Q`-basis of `Q^7` with
   determinant `-8`; additivity extends `phi` to a linear functional `c.v`;
   multiplicativity on the 49 ordered basis pairs makes the bilinear form
   `B(x,y) = c.(x o y) - (c.x)(c.y)` vanish on a `Q`-basis hence identically;
   evaluating on standard basis vectors gives `c_m(1-c_m) = 0` and
   `c_m c_n = 0`, and normalization `sum c_m = 1` forces exactly one
   `c_m = 1`.  All 7 one-hot vectors are verified against all 49 equations and
   each single-cut rank is verified against `S1`–`S4` on exact witnesses.

2. **MF4-2 (proved/refuted witnesses): nonlinear 4-party rank-vector
   candidates.**  `mean7` fails multiplicativity (`17/7 != 121/49`);
   `geom7` fails additivity by exact integer comparison (`2592 > 2048`);
   `two_two_mean` fails multiplicativity (`8/3 != 25/9`); `min7` fails
   additivity (`3 > 1+1`, exact 4-party witness); `prod22` fails normalization
   (`8 != 2`).  `max7` is not refuted inside the declared finite cap (22 exact
   rank vectors from a bounded `2x2x2x2` scan, support `<= 4`, including the
   7 basis tensors and `<2>_4`); that bounded non-finding is not promoted.  All rank-vector
   functions are blind on matched pairs.

3. **MF4-3 (proved): slice-rank candidate audit and exact finite
   multiplicativity counterexample.**  For 3-party tensors (Alman 2021
   definition) slice rank is restriction-monotone (proved by transport of mode
   slices), normalized (`sr(<r>_3) = r`; small `r` exact in-lane, general
   diagonal case cited from Tao via Gowers 2021) and direct-sum additive
   (cited from Gowers 2021 abstract, with an exact profile spot check), but
   **fails tensor-product multiplicativity** on the explicit finite witness
   `A = Tx = |000>+|011>` (`sr = 1`), `B = Ty = |000>+|101>` (`sr = 1`):
   `A tensor B` has dims `(4,4,4)`, party flattening ranks `[2,2,4]`, so
   `sr(A tensor B) = 2 > 1*1`.  Hence slice rank satisfies three of the four
   spectral-point axioms and is not a universal spectral point.

4. **MF4-4 (proved; `M2` bounded open): exact slice-rank values and rank-2
   obstruction lemma.**  An exact elementary lemma turns a mixed slice
   decomposition `T = u(x)M + v(x)N` into a block matrix condition
   `A_k(v^perp) subset span(u)`: rank-3 blocks are impossible, rank-2 blocks
   force all kernel vectors orthogonal to `v`, rank-1 blocks are handled by an
   independent-kernel/independent-image criterion.  Values certified in-lane:
   `Y3 = 3`, `U3 = 3`, `T_sk = 3`, `S_prime = 3` (all `>= 3` by obstruction,
   `<= 3` by slicing), `W3 = 2`, `Td = 2`, `<2>_3 = 2`, `Tx = 1`, `Ty = 1`;
   `<4>_3 = Delta4 = 4` cited from Tao/Gowers; `M2` certified in `{3,4}`
   (`<= 4` by flattening, `>= 3` by obstruction; exact value open).  Slice rank
   is blind on `Y3/U3` and `T_sk/S_prime`.

5. **MF4-5 (proved): Koszul flattening values and full 12-grouping scan.**
   Exact 3-party `K_p` values reproduce the declared pillars: `M2 [4,16,16,4]`,
   `Delta4 [4,12,12,4]`, `T_sk [3,9,3]`, `S_prime [3,8,3]`, `Y3 [3,6,3]`,
   `W3 [2,2]`, `Tx [2,2]`, `Td [2,2]`.  Across all 12 ordered 4-party
   groupings (singleton `A`, singleton `B`, complementary pair `C`, dims
   `(4,4,16)`): `OA_plus/OA_minus` are identical `[4,16,24,16]` in every
   grouping; `T_trivial/T_pauli` differ in 2 of 12 groupings
   (`[4,12,12,4]` vs `[4,16,16,4]`), with `K1` histograms `{12:4, 16:8}` vs
   `{12:2, 16:10}`; scalar `K1` min/max over groupings (`12`, `16`) are blind;
   `K4` has the same grouped `K_p` as `T_pauli` in all 12 groupings.

6. **MF4-6 (proved): Koszul restriction-monotonicity no-go and axiom audit.**
   `K1` is **not** restriction-monotone under CVZ-compatible linear
   restrictions: `K1(<2>_3) = 2` while
   `K1((A x B x C)<2>_3) = 4` for exact maps `A` (3x2 rank 1), `B, C` (3x2
   rank 2); and `K1(<1>_3) = 0` while `K1(|000> in dims (3,3,3)) = 2` under
   injective inclusions.  The ambient formula `K1(<r>_3 embedded in dims d) =
   r(d-1)` is verified exactly for `r = 2` (`d = 2,3,4`) and `r = 3`
   (`d = 3,4,5`).  Raw `K1` fails normalization (`12 != 4` on `<4>_3`),
   additivity (`12 != 4` on `W3 (+) Tx`) and multiplicativity (`12 != 4` on
   `W3 (x) W3`, corrected Kronecker indexing).  The unit-normalized candidate
   `phi_K = (1+sqrt(1+4K1))/2` gives `2,3,4` on `<2,3,4>_3`; at the declared
   witnesses `phi_K(W3 (x) W3) = 4 = 2*2` and `phi_K(W3 (+) Tx) = 4 = 2+2`, so
   neither multiplicativity nor additivity is refuted there (uncertified
   within the declared witnesses; consistent with the committed post-audit
   correction note text in `round18_spectral_exotic2/notes.md`).

7. **MF4-7 (proved/negative): matched-profile ledger and honest negatives.**
   Exact profiles are recomputed: `T_trivial/T_pauli/T_alt
   [4,4,16,4,16,4,4]`, `OA_plus/OA_minus [4,16,16,4,16,4,4]`, `K4
   [4,4,16,4,4,4,4]`, `<4>_4 [4,4,4,4,4,4,4]`, `Y3/U3/T_sk/S_prime [3,3,3]`,
   `Delta4/M2 [4,4,4]`; declared pairs are balanced and all-cuts-flat.  No new
   spectral point and no new matched-pair separator is produced by this lane.
   `OA_plus/OA_minus` is blind to every invariant evaluated here.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable copy in `data/results.json["checks"]["definitions_and_caps"]`.

- Party set `[k] = {0,...,k-1}`.  Canonical cut masks contain party 0 and not
  the full mask: `k=3 -> (1,3,5)`, `k=4 -> (1,3,5,7,9,11,13)`; bit `i` is
  party `i`.
- A `k`-tensor is `(dims, supp)` with nonzero exact rational amplitudes;
  global nonzero scaling is irrelevant to all invariants used.  Restriction
  follows CVZ arXiv:1709.07851v3 Sec. 1.1: `S <= T` iff
  `S = (A_0 (x) ... (x) A_{k-1}) T` for linear maps `A_i` (possibly singular
  and rectangular).
- Cut rank `R_A(T)` is the exact rank of the flattening across `A | A^c`;
  `R_A = R_{A^c}`; for `k=4` there are `7` canonical coordinates.
- Universal spectral point axioms (CVZ Sec. 1.1 (a)–(d)): `(S1)`
  `phi(<r>_k)=r`; `(S2)` `S <= T => phi(S) <= phi(T)`; `(S3)`
  `phi(S (x) T)=phi(S)phi(T)`; `(S4)` `phi(S (+) T)=phi(S)+phi(T)`.
  Note: CVZ Example 1.4 names `zeta_(i)(f)=dim V_i` "gauge points"; this lane
  does **not** identify its 7 single-cut flattening ranks with that naming and
  cites only the axioms and restriction.
- Slice rank for 3-party tensors (Alman 2021 Sec. 2):
  `S(T) = min { S_x(T_X)+S_y(T_Y)+S_z(T_Z) : T = T_X+T_Y+T_Z }`, where
  `S_x(U)` is the minimum number of x-rank-1 summands, equal to the rank of
  the flattening across party x.  A nonzero tensor has slice rank 1 iff some
  party flattening rank is 1; `S(T) <= min_p R_p(T)` by rank factorization.
- Koszul flattening (declared convention):
  `K_p(T): Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C`,
  `omega (x) beta |-> sum_{i,j,k} T^{ijk} beta(b_j) (a_i ^ omega) (x) c_k`.
  For 4-party grouped scans the parties are grouped into `(A, B, C)` with
  `A` and `B` singletons and `C` the complementary pair (dims `(4,4,16)`), in
  all 12 ordered groupings.
- Fields: `Q` for every exact certificate; `C`/`R` only for cited spectral
  statements and the real-valued deduction in MF4-1.
- Caps: 7 basis tensors; all 49 ordered basis pairs for both semiring laws;
  3-party dims `<= 4`; Koszul `p <= 3`; 12 grouped 4-party groupings; bounded
  `max7` scan over 22 exact rank vectors from a bounded `2x2x2x2` scan (support `<= 4`, including basis tensors and `<2>_4`).

---

## 2. Theorem MF4-1 — four-party cut-rank-vector classification no-go (`proved`)

**Statement.**  Let `phi` be a function on nonzero 4-party tensors with values
in `R_{>=0}`.  Suppose:

1. `phi(T)` depends only on the 7 canonical cut-flattening ranks
   `(R_1, R_3, R_5, R_7, R_9, R_11, R_13)(T)`;
2. `phi(<r>_4) = r` for all `r >= 1`;
3. `phi(T (+) S) = phi(T) + phi(S)`;
4. `phi(T (x) S) = phi(T) phi(S)`.

Then `phi(T) = R_m(T)` for one fixed canonical mask `m`.  Monotonicity is not
needed.

**Proof (exact certificate in `checks.four_party_rank_vector_classification`).**

1. **Basis of achievable rank vectors.**  The seven explicit tensors
   `unit1 = <1>_4` and `pair{i}{j}_2` for the six unordered pairs (rank-2
   GHZ-type support `{|0..0>, |1..1>}` on parties `i,j`, dims `2` on `i,j` and
   `1` elsewhere) have rank vectors
   ```
   unit1      (1,1,1,1,1,1,1)
   pair01_2   (2,1,2,1,2,1,2)
   pair02_2   (2,2,1,1,2,2,1)
   pair03_2   (2,2,2,2,1,1,1)
   pair12_2   (1,2,2,1,1,2,2)
   pair13_2   (1,2,1,2,2,1,2)
   pair23_2   (1,1,2,2,2,2,1)
   ```
   (mask order `1,3,5,7,9,11,13`).  Their `7x7` matrix has exact determinant
   **`-8 != 0`**, so they form a `Q`-basis of `Q^7`.  Direct sums add
   flattening ranks (block diagonal) and tensor products multiply them
   (Kronecker products); both laws are verified exactly on all `49` ordered
   pairs of basis tensors.

2. **Linear extension.**  Let `v(T)` be the rank vector.  Since the basis
   vectors `u_i = v(T_i)` lie in the achievable monoid and span `Q^7`, any
   achievable `v` writes `v = sum_i alpha_i u_i` (`alpha_i in Q`).  Choose
   `N > 0` and integers `p_i` with `N v = sum_i p_i u_i`; moving negative
   terms to the left gives an equality of rank vectors of direct sums on both
   sides, so additivity gives
   `N phi(v) + sum_{p_i<0} (-p_i) phi(u_i) = sum_{p_i>0} p_i phi(u_i)`,
   hence `phi(v) = sum_i alpha_i phi(u_i) = c . v` for a rational `c`.

3. **Multiplicativity forces `B = 0`.**  For achievable `u,v`, tensor product
   has rank vector `u o v` (coordinatewise product) and multiplicativity gives
   `B(u,v) = 0`, where `B(x,y) = c.(x o y) - (c.x)(c.y)`.  `B` is a bilinear
   form on `Q^7 x Q^7`.  Since `B` vanishes on the basis pairs `(u_i,u_j)` and
   the `u_i` span `Q^7`, `B` vanishes identically.

4. **One-hot solutions.**  Evaluating `B` on standard basis vectors:
   `B(e_m,e_m) = c_m - c_m^2 = c_m(1-c_m) = 0` and
   `B(e_m,e_n) = -c_m c_n = 0` for `m != n`.  Over a field (`R`, hence `Q`)
   the idempotents are `0` and `1`; normalization on `<1>_4` gives
   `c . (1,...,1) = 1`, so `sum_m c_m = 1` and exactly one `c_m = 1`.  All 7
   one-hot vectors are checked against normalization and all 49 ordered
   basis-pair equations.

5. **Attainment.**  Each one-hot `c` is the single-cut flattening rank `R_m`,
   which satisfies `(S1)`–`(S4)`: `R_m(<r>_4)=r`, flattening-rank
   subadditivity under direct sum, rank multiplicativity under Kronecker
   product, and monotonicity `rank(A M B) <= rank(M)`.  All four are checked
   on exact witnesses in-lane and follow from standard matrix rank facts.
   `∎`

**Catalogue consequence.**  Exact rank vectors:
`T_trivial = T_pauli = T_alt = (4,4,16,4,16,4,4)`,
`OA_plus = OA_minus = (4,16,16,4,16,4,4)`,
`K4 = (4,4,16,4,4,4,4)`, `<4>_4 = (4,4,4,4,4,4,4)`.  Every rank-vector
function is blind on matched-profile pairs; by MF4-1 no rank-vector spectral
point can separate them.  No claim is made for `k >= 5` (open).

---

## 3. Four-party nonlinear rank-vector candidate axiom audit

`data/results.json["checks"]["four_party_rank_candidate_audit"]`.  All
candidates are functions of the 4-party cut-rank vector, so MF4-1 already
rules out any that would satisfy all four axioms unless it is a single-cut
rank; the exact witnesses below are concrete illustrations.

| candidate | definition | status / exact witness |
|---|---|---|
| `mean7` | `(1/7) sum_m R_m` | normalized, additive, monotone; **fails multiplicativity**: `u=pair01_2=(2,1,2,1,2,1,2)`, `v=pair02_2=(2,2,1,1,2,2,1)`, `mean(u o v)=17/7 != 121/49=(11/7)^2` |
| `geom7` | `(prod_m R_m)^{1/7}` | normalized, multiplicative, monotone; **fails additivity**: `u=pair01_2` (`prod 16`), `v=pair12_2` (`prod 16`), `G(u+v)^7=2592 > 2048=(2*16^{1/7})^7` (exact integer comparison) |
| `two_two_mean` | `(R_01+R_02+R_03)/3` (mask indices `1,2,4`) | normalized, additive, monotone; **fails multiplicativity**: `8/3 != 25/9` on `u,v` above |
| `min7` | `min_m R_m` | normalized, monotone; **fails additivity**: `min(pair23_2 + Tb)=3 > 1+1`, where `Tb = |0000>+|1101>` has rank vector `(2,2,2,2,2,1,2)` and sum `(3,3,4,4,4,3,3)` |
| `prod22` | `R_01 R_02 R_03` | multiplicative, monotone; **fails normalization**: `<2>_4 -> 8 != 2` |
| `max7` | `max_m R_m` | normalized, monotone; multiplicativity/additivity **not refuted in declared finite cap** (22 small rank vectors; no disjoint argmax pair found); open within cap |

Matched-pair values coincide for every candidate (identical rank vectors).

---

## 4. Slice-rank candidate audit

`data/results.json["checks"]["slice_rank_multiplicativity_witness"]` and
`["slice_rank_exact_values_and_obstructions"]`.

**Definition (3-party, Alman 2021 Sec. 2).**  For a 3-tensor `T` over `Q`,
`S(T) = min { S_x(T_X) + S_y(T_Y) + S_z(T_Z) : T = T_X + T_Y + T_Z }`, where
`S_p(U)` is the minimum number of party-`p` slices (`u (x) M`) whose sum is
`U`; this equals the rank of the flattening across party `p`.  Consequences
used exactly: `S(U)=1` iff `min_p R_p(U)=1`; and `S(U) <= min_p R_p(U)`.

**Axiom ledger.**

- `(S1)` normalization: `S(<r>_3) = r`.  Exact in-lane for `r = 2` (all party
  ranks `2 > 1` and upper `2`), `r = 3` (rank-1 block obstruction and upper
  `3`), `r = 4` (upper `4`, local obstruction `>=3`; exact value `4` cited
  from the Tao diagonal theorem as stated in Gowers 2021).  General diagonal
  case cited: "the slice rank of a diagonal tensor is equal to the number of
  non-zero entries" (Gowers arXiv:2105.08394v2 abstract, attributing to Tao).
- `(S2)` restriction monotonicity: proved.  Under `S = (A_0 x A_1 x A_2) T`,
  a mode-`p` slice `u (x) M` maps to `(A_p u) (x) ((x)_{i != p} A_i M)`,
  which is either `0` or again a mode-`p` slice; a slice decomposition of `T`
  transports to one of `S`, so `S(S) <= S(T)`.
- `(S4)` direct-sum additivity: cited from Gowers arXiv:2105.08394v2 abstract
  ("the slice rank of the direct sum of two tensors is equal to the sum of
  their slice ranks"); exact spot check `<2>_3 (+) <2>_3` has profile
  `(4,4,4)` matching `<4>_3` (and `2 + 2 = 4`).
- `(S3)` tensor-product multiplicativity: **refuted** by the exact finite
  witness below.

**Exact finite multiplicativity counterexample.**
`A = Tx = |000> + |011>` (party-0 flattening rank `1`, so `S(A)=1`);
`B = Ty = |000> + |101>` (party-1 flattening rank `1`, so `S(B)=1`);
`A (x) B` has dims `(4,4,4)`, support
`{(0,0,0),(1,0,1),(0,2,2),(1,2,3)}`, party flattening ranks `[2,2,4]`.
Since no flattening rank is `1`, `S(A (x) B) >= 2`; since
`S <= min_p R_p = 2`, `S(A (x) B) = 2`.  Therefore
`S(A (x) B) = 2 > 1 = S(A) S(B)` (not submultiplicative; Alman 2021 records
this phenomenon asymptotically for `CW_5`, and our witness is an independent
finite exact certificate).  Slice rank is therefore normalized, monotone and
additive, but not multiplicative: **not a universal spectral point**.

---

## 5. Exact slice-rank values and rank-2 obstruction lemma

**Lemma (lane MF4-4).**  Suppose `T = u (x) M + v (x) N` with nonzero
`u in V_a`, `v in V_b` (mixed modes `a != b`, third party `c`).  For each
`k in V_c`, write `A_k[i][j] = T[i_a, j_b, k_c]` (`d_a x d_b`).  Then
`A_k(v^perp) subset span(u)` for every `k`.

*Proof.*  `T[i,j,k] = u_i M[j,k] + v_j N[i,k]`.  For `alpha in u^perp` and
`beta in v^perp`, `alpha^T A_k beta = (alpha.u) M beta + (alpha.N) (v.beta) = 0`.
`∎`

Consequences implemented exactly in `core.py`:

1. `rank(A_k) = 3` is impossible (then `A_k(v^perp)` has dimension `2 > 1`).
2. `rank(A_k) = 2` forces `ker(A_k) subset v^perp`, i.e. `v` is orthogonal to
   every kernel vector of `A_k` (collect all nullspace basis vectors).
3. `rank(A_k) <= 1`: if every block is rank `<= 1` with `A_k = alpha_k
   beta_k^T`, `A_k(v^perp) = span(alpha_k)` unless `beta_k` is parallel to
   `v`; if the `beta_k` are linearly independent and the `alpha_k` are
   pairwise independent with at least three blocks, no common line `span(u)`
   exists.
4. If the collected rank-2 kernel vectors span `V_b` (rank `= d_b`), no
   nonzero `v` exists, so no mixed decomposition in modes `(a,b)` exists.
   Combined with all three party flattening ranks `>= 3` (which rule out
   `<= 2` slices concentrated in a single mode), this certifies slice rank
   `>= 3`.

**Exact values (`checks.slice_rank_exact_values_and_obstructions`).**

| tensor | dims | party flattening ranks | slice rank | certificate |
|---|---|---|---|---|
| `Y3 = <3>_3` | 3,3,3 | 3,3,3 | 3 | rank-1 block obstruction on all mixed pairs; upper 3 |
| `U3` | 3,3,3 | 3,3,3 | 3 | rank-2 block obstacle: kernels span `V_b` on all mixed pairs; upper 3 |
| `T_sk` | 3,3,3 | 3,3,3 | 3 | same; upper 3 |
| `S_prime` | 3,3,3 | 3,3,3 | 3 | same; upper 3 |
| `W3` | 2,2,2 | 2,2,2 | 2 | upper 2 by two mode-0 slices; `>=2` since all ranks `2 > 1` |
| `Td = <2>_3` | 2,2,2 | 2,2,2 | 2 | same |
| `Tx` | 2,2,2 | 1,2,2 | 1 | party-0 flattening rank 1 |
| `Ty` | 2,2,2 | 2,1,2 | 1 | party-1 flattening rank 1 |
| `<4>_3 = Delta4` | 4,4,4 | 4,4,4 | 4 | cited Tao/Gowers diagonal theorem (local lemma certifies `>=3` only) |
| `M2` | 4,4,4 | 4,4,4 | `in {3,4}` | upper 4 by flattening; `>=3` by rank-2 block obstacle; exact value open |

Slice rank is blind on `Y3/U3` (3 vs 3) and `T_sk/S_prime` (3 vs 3).  Exact
`slice_rank(M2)`, 4-party slice rank and exact `slice_rank(T_trivial/T_pauli)`
are open.

---

## 6. Koszul flattening values and full grouping scan

`data/results.json["checks"]["koszul_values_and_groupings"]`.  The exact
Koszul flattening convention is declared in `core.py` (Section 1); values are
computed by exact rational rank of the declared matrices.

**3-party direct values** (`K_p`, `p = 0..min(3, dim A - 1)`):

| tensor | `K_0` | `K_1` | `K_2` | `K_3` |
|---|---|---|---|---|
| `M2` | 4 | 16 | 16 | 4 |
| `Delta4 = <4>_3` | 4 | 12 | 12 | 4 |
| `T_sk` | 3 | 9 | 3 | - |
| `S_prime` | 3 | 8 | 3 | - |
| `Y3 = <3>_3` | 3 | 6 | 3 | - |
| `W3` | 2 | 2 | - | - |
| `Td`, `Tx` | 2 | 2 | - | - |
| `<2>_3` | 2 | 2 | - | - |

**4-party grouped scan** (all 12 ordered groupings `A` singleton, `B`
singleton, `C` complementary pair; dims `(4,4,16)`; `p = 0..3`):

- `OA_plus` and `OA_minus`: identical `[4,16,24,16]` in every one of the 12
  groupings (blind).
- `T_trivial`: `K1 = 12` in 4 groupings (`A,B = (0,1),(1,0),(2,3),(3,2)`),
  `K1 = 16` in 8 groupings; histogram `{12:4, 16:8}`.
- `T_pauli`: `K1 = 12` in 2 groupings (`A,B = (2,3),(3,2)`), `K1 = 16` in
  10 groupings; histogram `{12:2, 16:10}`.
- Separating groupings: exactly 2 of 12 (`A=0,B=1` or `A=1,B=0`), with
  `T_trivial [4,12,12,4]` vs `T_pauli [4,16,16,4]`.
- Scalar `K1` min over groupings is `12` for both and max is `16` for both:
  **min/max over groupings are blind** on `T_trivial/T_pauli`; the multiset of
  grouped values is needed.  (Grouping spectra are a GL-invariant algebraic
  family, not a single monotone scalar.)
- `K4`: identical grouped `K_p` to `T_pauli` in all 12 groupings.
- `T_alt`: grouped Koszul scan not separately recorded in the comparison table (its profile matches `T_trivial`/`T_pauli`).

---

## 7. Koszul restriction-monotonicity no-go and axiom audit

`data/results.json["checks"]["koszul_monotonicity_no_go"]`.

**Primary counterexample (singular local maps, CVZ-compatible restriction).**
Let `T = <2>_3` (dims `2,2,2`, support `(0,0,0),(1,1,1)`): `K1(T) = 2`.
Apply exact local maps
`A = [[1,1],[1,1],[0,0]]` (3x2 rank 1), `B = C = [[1,0],[0,1],[0,0]]`
(3x2 rank 2).  The restriction `S = (A x B x C) T` has dims `(3,3,3)` and
support `{(0,0,0),(1,0,0),(0,1,1),(1,1,1)}`, with **`K1(S) = 4 > 2`**.
Hence `K1` is not restriction-monotone across ambient formats.

**Second counterexample (injective inclusions).**  `K1(<1>_3) = 0` (dims
`(1,1,1)`), but the inclusion into dims `(3,3,3)` gives `|000>` with
`K1 = 2 > 0`.

**Ambient-dependence formula.**  `K1(<r>_3 embedded in dims d) = r(d-1)`,
verified exactly for `r=2` (`d=2,3,4` -> `2,4,6`) and `r=3` (`d=3,4,5` ->
`6,9,12`) in `checks.koszul_monotonicity_no_go.ambient_dimension_formula`.
Thus `K_p` depends on ambient dimensions and is not a well-defined invariant
on ambient-equivalence classes; within a fixed square format it is
GL-invariant only.

**Raw `K1` axiom failures (exact, reproduced).**

- normalization: `K1(<4>_3) = 12 != 4`;
- additivity: `K1(W3 (+) Tx) = 12 != 2 + 2 = 4`;
- multiplicativity: `K1(W3 (x) W3) = 12 != 2 * 2 = 4` (corrected mixed-radix
  Kronecker indexing; matches the committed post-audit correction note text
  in `round18_spectral_exotic2/notes.md` as text only).

**Unit-normalized candidate `phi_K = (1 + sqrt(1 + 4 K1))/2`.**
Exact square discriminants on units: `K1(<r>_3) = r(r-1)` gives
`2,3,4` on `<2,3,4>_3` (`discriminants 9,25,49`).  At the declared witnesses
`K1(W3) = K1(Tx) = 2`, `K1(W3 (x) W3) = 12`, `K1(W3 (+) Tx) = 12`:
`phi_K(W3 (x) W3) = 4 = 2*2` and `phi_K(W3 (+) Tx) = 4 = 2+2`, so neither
multiplicativity nor additivity is refuted at these witnesses; `phi_K` status
is **uncertified within the declared witnesses** (not promoted to a spectral
point).  `K1` and its normalized variant are algebraic GL-invariant
separators only, not restriction-monotone invariants.

---

## 8. Balanced matched-profile ledger and honest negative

`data/results.json["checks"]["balanced_matched_pair_ledger"]`.  Exact profiles
(mask order `1,3,5,7,9,11,13` for `k=4`; `1,3,5` for `k=3`):

| tensor | dims | rank profile | balanced | all-cuts-flat |
|---|---|---|---|---|
| `T_trivial`, `T_pauli`, `T_alt` | 4,4,4,4 | `[4,4,16,4,16,4,4]` | yes | yes |
| `OA_plus`, `OA_minus` | 4,4,4,4 | `[4,16,16,4,16,4,4]` | yes | yes |
| `K4` | 4,4,4,4 | `[4,4,16,4,4,4,4]` | yes | yes |
| `<4>_4` | 4,4,4,4 | `[4,4,4,4,4,4,4]` | yes | yes |
| `Y3`, `U3`, `T_sk`, `S_prime` | 3,3,3 | `[3,3,3]` | yes | yes |
| `Delta4`, `M2` | 4,4,4 | `[4,4,4]` | yes | yes |
| `W3` | 2,2,2 | `[2,2,2]` | no | no |
| `Td` | 2,2,2 | `[2,2,2]` | yes | yes |
| `Tx` | 2,2,2 | `[1,2,2]` | no | yes |

Declared balanced matched pairs verified: `T_trivial/T_pauli`,
`T_trivial/T_alt`, `T_pauli/T_alt`, `OA_plus/OA_minus`, `Y3/U3`,
`T_sk/S_prime`, `Delta4/M2` (latter has same rank profile `[4,4,4]` and both
balanced/flat; it is a profile-matched pair, and its spectral-separation
status is tied to the open `omega > 2` question in committed sibling text).

Separations and blindness:

- **Rank-vector functions**: blind on every matched pair (identical rank
  vectors).
- **Slice rank**: blind on `Y3/U3` (3 vs 3) and `T_sk/S_prime` (3 vs 3);
  `M2` bounded in `{3,4}`.
- **Grouped Koszul `K_p`**: `T_trivial/T_pauli` separated in 2 of 12
  groupings; `OA_plus/OA_minus` blind in all 12; `M2/Delta4` separated at
  `K1` (`16` vs `12`); `T_sk/S_prime` separated at `K1` (`9` vs `8`).
- **Honest negative**: no new universal spectral point, no new matched-pair
  separator from this lane; `OA_plus/OA_minus` blind to every invariant
  evaluated here.

---

## 9. Consolidated no-go / open ledger

`data/results.json["checks"]["no_go_and_open_ledger"]`.

**No-go ledger.**

- `MF4-N1` (proved): 4-party cut-rank-vector classification no-go (MF4-1).
- `MF4-N2` (proved): exact nonlinear 4-party rank-candidate axiom failures
  (`mean7`, `geom7`, `two_two_mean`, `min7`, `prod22`; `max7` open within cap).
- `MF4-N3` (proved): slice rank fails tensor-product multiplicativity on the
  exact finite witness `Tx (x) Ty` (`2 > 1*1`).
- `MF4-N4` (proved): exact slice-rank values on the declared 3-party
  catalogue (`Y3,U3,T_sk,S_prime = 3`; `W3 = Td = 2`; `Tx = Ty = 1`; `M2 in
  {3,4}`); blindness on `Y3/U3`, `T_sk/S_prime`.
- `MF4-N5` (proved): Koszul flattening rank is not restriction-monotone
  (`K1` jumps `2 -> 4` and `0 -> 2`; ambient formula `r(d-1)`).
- `MF4-N6` (proved): full 12-grouping Koszul scan: `OA_plus/OA_minus` blind;
  `T_trivial/T_pauli` separated in 2 groupings but scalar min/max blind.
- `MF4-N7` (open/negative): no universal spectral point separator on any
  balanced matched-profile pair; `OA_plus/OA_minus` blind.

**Open problems.**

1. Extend MF4-1 to `k >= 5` (the `k=4` basis uses `<1>_4` plus six rank-2
   pair-GHZ tensors; for `k >= 5` more tensors are needed).
2. Exact `slice_rank(M2)` (`{3,4}`); exact slice rank for 4-party tensors.
3. Whether `max7` (and max over arbitrary `k`-cut ranks) can fail
   additivity/multiplicativity; unrefuted within the declared finite cap only.
4. Existence of an exotic universal spectral point separating
   `T_trivial/T_pauli`, `OA_plus/OA_minus`, `Y3/U3`, `M2/Delta4` (all
   committed open).
5. A Koszul-type invariant with repaired restriction monotonicity, or another
   genuine monotone algebraic invariant.
6. Genuine sheaf/operator-system monotones beyond cut ranks, `maxrank`,
   `ncrank`, slice rank and tensor rank.
7. Exact `Q~(T_trivial), Q~(T_pauli)` and `omega > 2` (committed open; not
   addressed here).

---

## 10. Residual risks and honest limitations

- All exact certificates are finite and over `Q`; no asymptotic statement,
  no `omega > 2` claim and no priority/novelty claim is made.
- MF4-1 is scoped to `R_{>=0}`-valued functions of the 7 canonical cut ranks;
  amplitude-, operator-, slice-space- or moment-dependent invariants are
  outside its scope.  The deduction uses idempotents over a field (`R`).
- Slice-rank direct-sum additivity is cited from Gowers (2021) abstract and
  not reproved; diagonal `sr(<r>_3)=r` is cited from Tao via Gowers except for
  the small cases certified in-lane; 4-party slice rank is not defined or
  used.
- The slice-rank rank-2 obstruction lemma covers rank-1 and rank-2 blocks
  exactly; `M2` rank-3 decompositions are not excluded, so `slice_rank(M2)`
  stays in `{3,4}`.
- The 3-factor Koszul flattening matrix convention is declared in-lane
  (standard Koszul flattening formula) and verified by exact ranks; primary
  source arXiv:1010.1825 is withdrawn and merged into arXiv:1111.4567, and the
  symmetric-setting Koszul Young flattening definition in Guan
  arXiv:1510.00886v2 is used as concept provenance only.
- Koszul `K_p` values depend on ambient dimensions even for embedded unit
  tensors; within fixed square format they are GL-invariant only.  No
  monotonicity or spectral-point claim is made.
- `max7` bounded scan covers 22 small rank vectors only; not an impossibility
  statement.
- Committed sibling lanes are used as text context only; no sibling module is
  imported, executed or edited.

---

## 11. Primary provenance (exact versions, URLs, used statements)

Full metadata, response ids and declared ASCII snippet SHA-256 are in
`data/results.json["checks"]["sources_and_status"]`.

1. **CVZ18** — M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the
   asymptotic spectrum of tensors*, `arXiv:1709.07851v3` (26 May 2018);
   J. Amer. Math. Soc. **36(1)** (2023) 31–79; DOI `10.1090/jams/996`;
   `https://arxiv.org/abs/1709.07851` and
   `https://arxiv.org/html/1709.07851v3`; response ids
   `my106zovy2ls78`, `my10cjr4t42ctp`.
   Used: Section 1.1 spectral-point axioms (a)–(d), restriction definition,
   Section 1.2 spectral points as monotone semiring homomorphisms, Section 5
   slice rank context.  Caveat: CVZ Example 1.4 "gauge points"
   `zeta_(i)(f)=dim V_i` is not identified with this lane's seven single-cut
   flattening ranks.
2. **G21** — W. T. Gowers, *The slice rank of a direct sum*,
   `arXiv:2105.08394v2` (11 Aug 2021); DOI
   `10.48550/arXiv.2105.08394`; response id `my106zovy2ls78`.
   Used: abstract statement that slice rank of a direct sum equals the sum of
   slice ranks and generalizes Tao's diagonal-tensor equality.
3. **A21** — J. Alman, *Limits on the Universal Method for Matrix
   Multiplication*, Theory of Computing **17(1)** (2021) 1–30, special issue
   CCC 2019; `https://cims.nyu.edu/~regev/toc/articles/v017a001/v017a001.pdf`;
   response id `my106zovy2ls78`.
   Used: Section 2 slice rank definition and the statement that slice rank is
   not submultiplicative in general.
4. **DM18** — H. Derksen, V. Makam, *On non-commutative rank and tensor
   rank*, Linear and Multilinear Algebra **66(6)** (2018) 1069–1084;
   `arXiv:1606.06701`; DOI `10.1080/03081087.2017.1337058`; response id
   `my106zovy2ls78`.  Used: Definition 1.3 maxrank context only.
5. **LO11** — J. M. Landsberg, G. Ottaviani, *Equations for secant varieties
   of Veronese and other varieties*, `arXiv:1111.4567v1` (19 Nov 2011), to
   appear Ann. Mat. Pura Appl.; merges and supersedes `arXiv:1006.0180` and
   `arXiv:1010.1825` (withdrawn); response ids `my10cd33bgpkzi`,
   `my10cfj9xwzl7v`, `my10f2e7sys6t2`.  Used: Young/Koszul flattening concept
   (Section 1.2).  Caveat: exact 3-factor Koszul matrix convention declared
   in-lane.
6. **G16** — Y. Guan, *Flattenings and Koszul Young flattenings arising in
   complexity theory*, `arXiv:1510.00886v2` (3 Jun 2016); DOI
   `10.48550/arXiv.1510.00886`; response ids `my10cd33bgpkzi`,
   `my10exo4e1g2hq`.  Used: Section 1.3 Koszul Young flattening definition in
   the symmetric/Chow setting (concept provenance only).

---

## 12. Reproducibility

```bash
python3 -m experiments.round18_monotone_frontier4.run_all
python3 -m pytest -q tests/test_round18_monotone_frontier4.py
```

10 checks (`sources_and_status`, `definitions_and_caps`,
`four_party_rank_vector_classification`, `four_party_rank_candidate_axiom_audit`,
`slice_rank_multiplicativity_witness`,
`slice_rank_exact_values_and_obstructions`, `koszul_values_and_groupings`,
`koszul_monotonicity_no_go`, `balanced_matched_pair_ledger`,
`no_go_and_open_ledger`), 0 failures; runtime under 2 seconds.  `data/results.json`
is deterministic (`json.dumps(..., sort_keys=True, indent=2)` + trailing
newline; only ints/strings/lists/dicts/bools) and `manifest.json` records
`results_sha256`, `results_bytes` and source hashes.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test file
`tests/test_round18_monotone_frontier4.py`.
