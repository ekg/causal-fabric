# Round-17 lane `fourparty_audit` — fresh independent adversarial proof and novelty audit of `round17_fourparty`

Owner `round17-fourparty-audit` · prefix `R17FOURAUD-` · round 17.
Owned paths only: `experiments/round17_fourparty_audit/`, `tests/test_round17_fourparty_audit.py`.
Target files were parsed as data only (JSON/TSV/manifest); no sibling module was imported.

**Startup web-search check.** `web_search` was verified at startup with the test query
`matched-B rank separation four-party connected tensor concise restriction incomparability`
(provider `openai`, response id **`my09eg04utlw42`**). Additional query/fetch response ids and
exact source versions/URLs/theorems are recorded in `data/results.json` (`novelty_audit.search_log`,
`novelty_audit.closest_prior`) and in §9 below.

---

## 1. Independent reconstruction

All arithmetic below is exact integer/`Fraction`; no floats, randomness or clock.

The two tensors are defined from scratch as

```
T1 = sum_{i,j,k,q in {0,1}} |i,j,q>_A |j,k>_B |k,i>_C |q>_D
T2 = sum_{i=0..3, q in {0,1}} |i,q>_A |i>_B |i>_C |q>_D
```

with local dimensions `(8,4,4,2)` and `||T1||^2=16`, `||T2||^2=8`. These are exactly
`M_2(A1,B,C) (x) Bell(A2,D)` and `Delta_4(A1,B,C) (x) Bell(A2,D)` grouped as `A=A1(x)A2`
(verified in §7).

For every ordered cut mask `1..14` (bits `0=A,1=B,2=C,3=D`; complement `15 ^ mask`) the
exact flattening `M`, Gram `G = M M^T`, ranks, trace, flatness identity `r G^2 = tr(G) G`,
and normalized spectrum were computed. All 14 ordered cuts of `T1` and `T2` match in
dimensions, ranks, flatness, normalized nonzero eigenvalues and both-side zero multiplicities.
The 7 unordered cuts (canonical masks 1..7; complements 14,13,12,11,10,9,8) are:

| canonical mask | cut | dim S | dim comp | rank r | flat | normalized nonzero eig | zeros on S | zeros on comp |
|---:|---|---:|---:|---:|:---:|---|---:|---:|
| 1 | A\|BCD | 8 | 32 | 8 | yes | 1/8 | 0 | 24 |
| 2 | B\|ACD | 4 | 64 | 4 | yes | 1/4 | 0 | 60 |
| 3 | AB\|CD | 32 | 8 | 8 | yes | 1/8 | 24 | 0 |
| 4 | C\|ABD | 4 | 64 | 4 | yes | 1/4 | 0 | 60 |
| 5 | AC\|BD | 32 | 8 | 8 | yes | 1/8 | 24 | 0 |
| 6 | BC\|AD | 16 | 16 | 4 | yes | 1/4 | 12 | 12 |
| 7 | ABC\|D | 128 | 2 | 2 | yes | 1/2 | 126 | 0 |

Equivalently the ranks on `[A,B,C,D,AB,AC,BC]` are `[8,4,4,2,8,8,4]`; the target's
mask ordering `[A,B,AB,C,AC,BC,ABC]` is `[8,4,8,4,8,4,2]`, with the `D|ABC` cut (mask 8)
the complement of mask 7 and rank 2. **The target's numerical profile is correct.**

* **Balanced.** All four singleton cuts have full rank equal to the local dimension and are
  flat. Direct Gram checks give `rho_A = I_8/8`, `rho_B = I_4/4`, `rho_C = I_4/4`,
  `rho_D = I_2/2` for both tensors (Gram scalars 2,4,4,8 for `T1` and 1,2,2,4 for `T2`,
  normalized to identity).
* **Party-level connected.** Every nontrivial cut rank is `>1` (minimum 2), so neither
  tensor factors across any party bipartition.
* **Conciseness.** Singleton flattening ranks are exactly `(8,4,4,2)` for both.

---

## 2. Exact tensor ranks

### 2.1 `R(T2)=8` (replicated)

`T2` has 8 support terms of coefficient 1, so `R(T2) <= 8`; its `A|BCD` flattening has rank 8
(8 distinct rows and columns with unit entries), and any tensor rank is at least every
flattening rank. Hence `R(T2)=8` exactly.

### 2.2 `R(T1) >= 9` row-space obstruction (replicated and strengthened)

The `A|BCD` flattening has rank 8. Index rows by `a=(i,j,q)` and columns by
`(B=(j',k), C=(k',i'), D=q')`. Row `(i,j,q)` has two 1s, at `k=0,1`:

```
B=(j,k), C=(k,i), D=q.
```

For an arbitrary row-space element with coefficients `c_{i,j,q}`, its `D=q` slice as a
`4 x 4` `B-C` matrix is, after ordering `B=(j,k)`, `C=(k,i)`,

```
row 0 (j=0,k=0): [x_00, x_10, 0,    0   ]
row 1 (j=0,k=1): [0,    0,    x_00, x_10]
row 2 (j=1,k=0): [x_01, x_11, 0,    0   ]
row 3 (j=1,k=1): [0,    0,    x_01, x_11]
```

with `x_ij = c_{i,j,q}`. Up to the row permutation `(0,2,1,3)` this is `diag(C_q, C_q)`
where `(C_q)_{j,i}=c_{i,j,q}`. The code verifies the block structure on all eight basis
rows and all slices, verifies that each basis row lives in exactly one `D`-slice (direct
sum), and verifies the symbolic generic slice matrix by exact polynomial arithmetic.

**Arbitrary-combination certificate.** The exact `2 x 2` minors include

```
rows(0,1) cols(0,2) = x_00^2
rows(0,1) cols(1,3) = x_10^2
rows(2,3) cols(0,2) = x_01^2
rows(2,3) cols(1,3) = x_11^2
rows(0,2) cols(0,1) = x_00 x_11 - x_10 x_01 = det C_q
```

(verified as polynomial identities over `Z[x_00,x_10,x_01,x_11]`). If a slice had rank
`<=1`, every `2 x 2` minor would vanish; the four squares force all `x_ij=0`. Therefore
every nonzero slice has rank `2` or `4`, never `1`, and **no nonzero rank-one tensor
`b (x) c (x) d` lies in the row space**: if `d` had a nonzero `q`-component, that slice
would be a nonzero multiple of `b (x) c`, of rank 1, contradiction.

**No loophole in the rank-8 decomposition step.** Suppose `T1 = sum_{l=1}^8 a_l (x) m_l`
with `m_l = b_l (x) c_l (x) d_l`. In the `A|BCD` flattening `M = U V^T` with `U` column
`l = a_l` and row `l` of `V` equal to `m_l`. Since `rank(M)=8`, both `U` and `V` have rank 8:
the eight `a_l` are independent, the eight `m_l` are independent and nonzero, and
`rowspace(M)=span{m_l}` (both dimension 8). Thus each nonzero rank-one `m_l` would lie in
the row space, impossible. A zero term (`a_l=0` or `m_l=0`) contributes nothing, leaving
`<=7` rank-one terms and flattening rank `<=7<8`; empty/zero matrices or cuts do not occur
(`T1 != 0`, all cut dimensions positive, and any nonzero `m` has a nonzero `D`-slice).
The minor certificate has integer coefficients and only uses that a field has no nonzero
nilpotents, so it holds over **C** (also Q and any characteristic); flattening rank
inequalities are field-independent.

**Upper bounds.** The explicit 16-term support expansion is an exact rank-one decomposition,
so `R(T1)<=16` (target claim verified). In addition this audit constructs an explicit
integer **Strassen 7-term decomposition of `M_2`** and tensors it with the two Bell terms
to obtain an exact **14-term rank-one decomposition of `T1`** (verified term-by-term).
Hence the certified interval is tightened to

```
9 <= R(T1) <= 14
```

(target's `[9,16]` is true but not tight; exact rank in `[9,14]` remains open).

---

## 3. Restriction incomparability and GL/LU inequivalence

Both tensors are concise with identical local dimensions. If `S = (M_A (x) M_B (x) M_C (x) M_D) T`
with `S,T` concise and same local dimensions, then for each party `i`,
`rank(S_i) = dim_i <= rank(M_i) <= dim_i`, so every `M_i` is full-rank square hence
invertible; any restriction between them is a GL equivalence and preserves tensor rank.
Since `R(T2)=8` while `R(T1)>=9`, neither `T1 <= T2` nor `T2 <= T1`. GL maps preserve tensor
rank, so `T1,T2` are not GL-equivalent; LU is a subgroup of GL (also `||T1||^2=16 != 8=||T2||^2`),
so they are not LU-equivalent. All checks replicated.

---

## 4. Honest caveat: controlled lift and scope limits

Exact five-subsystem reconstruction confirms

```
T1_five = M_2(A1,B,C) (x) Bell(A2,D),   T2_five = Delta_4(A1,B,C) (x) Bell(A2,D)
```

and grouping `A = A1 (x) A2` (`a = 2*a1 + a2`) returns `T1`, `T2` exactly. Across the
subsystem split `{A1,B,C} | {A2,D}`, both five-subsystem tensors have flattening rank **1**
(a product of seed and Bell), whereas every four-party cut has rank `>1`. Thus the pair
is connected only at party level; splitting `A` exposes the seed `M_2/Delta_4` pair and
the Bell factor. This matches the target's explicit caveat; the target's phrase
"genuinely connected" should be read strictly as party-level connected, not irreducible
under subsystem splitting.

The audit constructs **no geometric price, no universal spectral-point separator and no
local-filter separation**. All established content is Level-I structural. Target claim 05
correctly preserves the open geometric-price / local-filtering limits.

---

## 5. Graph tensor and `T_lq` status (new audit findings)

### 5.1 `T1` is exactly a weighted graph tensor

For the weighted graph `G` on vertices `A,B,C,D` with unit-qubit EPR edges

```
AB=2, AC=2, AD=2, BC=2,   BD=1, CD=1 (absent / weight 1)
```

vertex dimensions are `(8,4,4,2)` and the graph tensor (product over edges of
`sum_{x=1}^{n_e} e_x (x) e_x`) has 16 unit entries. With the natural incident-edge
factor ordering

```
A: (AC,AB,AD) -> (i,j,q);  B: (AB,BC) -> (j,k);  C: (BC,AC) -> (k,i);  D: (AD) -> q
```

the graph tensor equals `T1` **exactly**. Its cut-rank formula
`r(S)=prod_{e crossing S} n_e` matches all 14 ordered flattening ranks. Moreover the
labeled cut-rank function determines the graph via

```
n_ij^2 = r({i}) r({j}) / r({ij})
```

(exact rational square roots here give `AB=AC=AD=BC=2`, `BD=CD=1`, matching the graph).
Hence `T1` is the unique graph tensor with this labeled profile (up to within-vertex
incident-edge ordering, a local basis permutation).

### 5.2 `T2` is not a graph tensor and is not GL-equivalent to one

`T2` has support size 8 and `||T2||^2=8`, whereas any graph tensor with `B(T2)` must have
the reconstructed edge weights above, product of weights 16 and support/norm 16, and is the
graph tensor equal to `T1` (up to local basis permutation). Since `R(T1)>=9` and `R(T2)=8`,
GL equivalence is impossible. Independently, `T2`'s support code in its standard basis is a
3-dimensional binary linear subspace (8 terms) whose seven nonzero codeword Hamming weights
are `[2,3,3,5,5,6,8]`; only one nonzero codeword has weight 2. A simple graph-tensor support
code must have a basis of pairwise-coordinate-disjoint weight-2 edge generators, so `T2`'s
support code is not of graph-tensor form in this basis.

### 5.3 Both tensors lie in `T_lq`; all laminar quantum functionals are blind

Let `T_lq^k = {psi : F^theta(psi)=F_theta(psi) for all laminar theta}` (Botero et al.,
arXiv:2604.18283v2, Def. 4.1). Graph tensors lie in `T_lq` (ibid. Sec. 1.2 and Prop. 4.12
combined with semiring Prop. 4.2), so `T1 in T_lq`.

**Flat-cut lemma (audit proof).** If every nontrivial bipartition marginal of a nonzero
complex tensor `psi` is flat, `rho_S = P_S/r_S` with `r_S = rank`, then for every laminar
weighting `theta`:

```
F^theta(psi) = F_theta(psi) = 2^{sum_b theta(b) log_2 r_b} = prod_b r_b^{theta(b)}.
```

*Proof.* (i) Lower functional: for any local invertible filter `A`, the flattening rank
across `b` of `A psi` is `<= r_b`, so `H_b(A psi) <= log_2 r_b`; at `A=1` flatness gives
`H_b(psi)=log_2 r_b`. Hence `E_theta(psi)=sum_b theta(b) log_2 r_b`.
(ii) Upper functional: if `(prod_b P_{lambda^(b)}) psi^{tensor n} != 0`, commutation of
laminar projectors implies each `P_{lambda^(b)} psi^{tensor n} != 0`. Now
`psi^{tensor n}` lies in `W_S^{tensor n}` where `W_S = supp(rho_S)` has dimension `r_b`;
the `S_n`-type `lambda^(b)` occurring in `W_S^{tensor n}` has at most `r_b` rows, so
`H(lambda^(b)/n) <= log_2 r_b`. Thus `E^theta(psi) <= sum_b theta(b) log_2 r_b`.
(iii) Since `F_theta <= F^theta` (CVZ; used in Botero et al. Sec. 4.1), equality holds and
`psi in T_lq`. ∎

Both `T1,T2` have all 14 ordered cuts flat with the same labeled rank profile, so both lie
in `T_lq` (an alternative route for `T2`). For every laminar `theta`,
`F^theta=F_theta=prod_b r_b^{theta(b)}` depends only on the labeled cut ranks; hence **all
laminar quantum functionals (and all singleton ones) take identical values on `T1,T2`**.
The four-party laminar combinatorics were independently enumerated: 7 bipartitions, 3
crossing pairs `(AB|CD, AC|BD, BC|AD)`, 64 laminar subsets and 64 non-laminar subsets out
of `2^7=128`. No laminar spectral point separates the pair.

---

## 6. Target verdict ledger and discrepancies

Target claims `01`–`05` were parsed from `experiments/round17_fourparty/claims.tsv`
as data. **No target claim is refuted.**

| target id | audit verdict | summary |
|---|---|---|
| 01 | replicated with qualification | all 7 unordered / 14 ordered flat spectra, balanced, connected, concise independently reproduced; discrepancies D1–D3 |
| 02 | replicated | `R(T2)=8` exact (support 8, flattening rank 8) |
| 03 | replicated with refinement | row-space obstruction sound for all basis rows and arbitrary combos (exact polynomial certificate, field C, zero/empty-term and rank-8 span loopholes checked); upper 16 verified and tightened to 14 by explicit Strassen*Bell decomposition |
| 04 | replicated with qualification | concise + same dims + rank gap => restriction-incomparable and GL/LU-inequivalent; connectivity is party-level only, as caveat states |
| 05 | replicated with qualification | scope/geometric-price limits accurate; audit adds T1 graph tensor, both in T_lq, laminar blind, and rank interval `[9,14]` |

**Discrepancies (not refutations):**

* **D1 (parameter cap):** target `parameters.caps.matrix_max_dim = 32`, but the maximum
  cut side dimension / Gram dimension actually used is **128** (`ABC|D` has `dim_S=128`,
  `dim_comp=2`, Gram `128 x 128`). Hygiene/parameter misstatement; spectral conclusions
  unaffected.
* **D2 (cut-count wording):** target caps say `"1..8 (7 unordered + D singleton)"`. There are
  exactly 7 unordered cuts on 4 parties; masks 7 (`ABC|D`) and 8 (`D|ABC`) are complements of
  the same unordered cut, so the target computes that cut twice (once in masks 1..7 and once
  as the separate D singleton). Wording/duplicate computation; no mathematical error.
* **D3 (one-sided zero multiplicities in stored profiles):** target's `profiles` store only
  masks 1..7 with a single-side `zero_multiplicity`; zero multiplicity depends on the chosen
  side (`AB|CD`: 24 zeros on dim-32 side vs 0 on dim-8 side; `ABC|D`: 126 vs 0). Claim 01
  speaks of all 14 ordered cuts, but the committed data store only one representative side
  (plus separate D). This audit computes all 14 ordered cuts and both-side zeros; `T1,T2`
  agree on all. Evidence completeness gap; conclusion unaffected.
* **D4 (rank interval refinement, not an error):** target claim 03/05 says `R(T1)` is open
  beyond `[9,16]`; the exact 14-term decomposition created here narrows the certified
  interval to `[9,14]`. The target's `<=16` remains true.

Target parsed snapshot file hashes are recorded in `data/results.json`
(`target_lane_crosscheck.target_snapshot`).

---

## 7. Novelty audit (bounded literature/source search)

**Explicit verdict: low / incremental explicit instance; not broadly novel.**
Rating recorded in results: `incremental_explicit_instance`.

Prior / context found:

1. **3-party seed is classical/prior.** `Delta_4` and `M_2` have identical complete flat
   normalized spectra `1/4` on all three cuts, with `R(Delta_4)=4` and `R(M_2)=7`
   (Strassen 1969 upper; Winograd 1971 lower; DOI `10.1016/0024-3795(71)90009-7`, metadata
   via `sources/lane4_sources.md`). The repo's own source audit (`sources/round17_findings.md`
   C1) already records that complete bipartition spectra do not determine rank/SLOCC/LU.
   The target pair is obtained by the standard shared-party/ancilla Bell lift; no new
   mechanism is introduced beyond the seed and standard tensor product.
2. **Closest connected balanced four-party prior.** A. Houlberg,
   *Four-party tensors indistinguishable under every proper grouping have limiting
   asymptotic conversion rate 13/14*, Version 1.1.0 (14 Dec 2026), Zenodo DOI
   `10.5281/zenodo.25205987`, URL `https://aixiv.online/abs/2612.06590` and
   `https://aixiv.online/pdf/2612.06590` (43 pp.; AI-authored/unrefereed packet).
   Theorem 2.1 constructs `U_q,V_q` (local dims `(3q^3)^4`) with identical complete Schmidt
   spectra on all 7 bipartitions over C and exact asymptotic restriction rate `13/14 < R < 1`
   in both directions over every field; they are equivalent after any pair merger and have
   equal exact tensor rank `3q^6` (not a rank separation); their 2|2 spectra are non-flat
   three-value spectra (Prop. 3.3). **Metadata trap:** `https://arxiv.org/abs/2612.06590`
   resolves to an unrelated physics-informed neural network paper; only the aixiv packet
   carries this title/version. This is a prior connected balanced four-party matched-spectra
   separation target, but not the same tensor pair/properties.
3. **Graph tensors / `T_lq`.** CVZ, *Asymptotic tensor rank of graph tensors: beyond matrix
   multiplication*, J. Comput. Complex. 28:57 (2019), arXiv:1609.07476v2 (10 Sep 2019),
   DOI `10.1007/s00037-018-0172-8`; triangle graph tensor is `M_2`. Botero et al.,
   arXiv:2604.18283v2 (18 Sep 2026), Def. 4.1/Prop. 4.2/Prop. 4.12: graph tensors lie in
   `T_lq` and laminar quantum functionals are spectral points there. Since `T1` is a graph
   tensor and both tensors are flat, both are in `T_lq` and laminar functionals are blind;
   the pair does not provide a graph-tensor or `T_lq` separation.
4. **No exact printed copy of T1,T2 found.** Bounded search did not find the exact
   `(8,4,4,2)` pair; absence is not proof of novelty. Possibly incremental contributions are
   the explicit small all-flat witness, the exact arbitrary-combination row-space
   polynomial certificate, the explicit 14-term upper bound, and the graph-tensor/T_lq
   positioning. No priority is claimed for the general phenomenon or for a connected
   four-party isospectral pair.

**Positioning against the repo source audit.** `sources/round17_findings.md` C1 already
marks "B determines rank/SLOCC" as refuted (prior pairs); C6 marks connected four-party
no-padding isospectral families as "partially novel at most" and notes AME/graph-state
context. This target lane sits inside that already-constrained space; its controlled lift
caveat keeps it Level-I structural only.

---

## 8. Residual risks / open questions

1. `R(T1)` is certified only in `[9,14]`; the row-space obstruction excludes rank 8 but
   does not exclude 9–13. No exact rank is asserted.
2. No conclusion is drawn about general universal spectral points or geometric prices
   separating `T1,T2` beyond all singleton/laminar quantum functionals being equal.
3. Novelty search is bounded; the Houlberg packet is unrefereed/AI-authored and has an
   arXiv-ID collision; exact-priority conclusions remain contingent on broader literature.
4. Target files retain D1 (cap 32 vs actual 128) and D3 (one-sided zero multiplicities);
   this audit does not modify target paths.
5. Exact rank / border rank / asymptotic rank / restriction-rate relation between `T1,T2`
   remains outside this Level-I audit. The `round17_realize` conditional equivalences cited
   inside target claim 05 were parsed as target data only and were not independently
   re-audited here.

---

## 9. Exact sources used

* A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, *On quantum functionals
  for higher-order tensors*, arXiv:**2604.18283v2** (18 Sep 2026), 28 pp., unrefereed.
  URLs `https://arxiv.org/abs/2604.18283`, `https://arxiv.org/html/2604.18283v2`.
  Used: Def. 2.8/2.9 (bipartitions, laminar weightings), Def. 2.11/2.12/2.15 (entropy,
  upper/lower quantum functionals), Def. 4.1 (`T_lq`), Prop. 4.2 (`T_lq` sub-semiring),
  Sec. 1.2 and Prop. 4.12 (graph tensors in `T_lq`; iterated matrix multiplication, dome).
* M. Christandl, P. Vrana, J. Zuiddam, *Asymptotic tensor rank of graph tensors: beyond
  matrix multiplication*, arXiv:**1609.07476v2** (10 Sep 2019),
  J. Comput. Complex. **28** (2019) 57, DOI `10.1007/s00037-018-0172-8`.
  URLs `https://arxiv.org/abs/1609.07476`, `https://arxiv.org/html/1609.07476v2`.
  Used: graph-tensor setup (Sec. 2.1), complete-graph family, triangle graph tensor =
  2x2 matrix multiplication tensor; asymptotic rank context (not re-proved here).
* A. Houlberg, *Four-party tensors indistinguishable under every proper grouping have
  limiting asymptotic conversion rate 13/14*, Version **1.1.0** (14 Dec 2026), Zenodo DOI
  `10.5281/zenodo.25205987`, `https://aixiv.online/abs/2612.06590` /
  `https://aixiv.online/pdf/2612.06590`. Used at statement level: Theorem 2.1, Prop. 3.3,
  Prop. 3.5/Cor. 3.6, Prop. 3.7 (closest prior connected balanced four-party matched-spectra
  separation; asymptotic rate, not tensor rank; non-flat 2|2 cuts). Note arXiv ID collision
  with unrelated `https://arxiv.org/abs/2612.06590` (PINN paper).
* S. Winograd, *On multiplication of 2 x 2 matrices*, Linear Algebra Appl. **4**(4) (1971)
  381–388, DOI `10.1016/0024-3795(71)90009-7` (classical rank-7 lower-bound context via
  `sources/lane4_sources.md`). Strassen's 1969 rank-7 decomposition is independently
  reconstructed exactly over the integers in this lane (`_strassen_m2_terms`).
* Internal repo prior parsed as data/context: `sources/round17_findings.md` C1/C6,
  `round17_spectral` notes Theorem 8A (graph-tensor reconstruction/balance), and
  `round17_fourparty` target files (parsed only, never imported).

---

## 10. Post-audit target reconciliation (coordinator, after merge)

The target lane applied all audit findings before integration: D1 matrix cap
`32→128`; D2 cut-mask wording now explicitly orders masks 1..15 (7 unordered
canonical masks + complements 8..14, mask15 excluded; D singleton mask8 is the
complement of ABC|D mask7, no double counting); D3 stored cut rows now carry
both `zero_multiplicity_S` and `zero_multiplicity_comp`; D4 target rank interval
tightened to `[9,14]` with an explicit 14-term Strassen⊗Bell certificate (and
general-m upper `7·2^m`). `build_results()` now conditionally records D1–D4 only
when present, so the deterministic crosscheck on the repaired target is clean.
Target claims 06–07 (all-m family and all-m laminar blindness) were added after
this audit's original five-claim snapshot; they remain flagged in `gaps` for a
follow-up audit refresh, while the underlying m=1 graph/T_lq/laminar lemma was
independently verified above.
