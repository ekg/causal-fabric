# Round-17 Wave-3 independent audit lane `round17_wave3_audit`

Owner `round17-wave3-audit` · prefix `R17W3AUD-` · round 17 ·
directory `experiments/round17_wave3_audit/` ·
command `python3 -m experiments.round17_wave3_audit.run_all` ·
test command `python3 -m pytest -q tests/test_round17_wave3_audit.py`.

Independent proof/source/novelty audit of four committed Round-17 Wave-3 lanes
at HEAD `d2e2299e7456b645fb5c91e4446bbfda600d47cd`:

1. `experiments/round17_balanced_adv` (claims.tsv: **11** claims, `R17BALADV-01..11`),
2. `experiments/round17_spectral_adv2` (claims.tsv: **10** claims, ids `01..10`, manifest prefix `R17SPEC2-`),
3. `experiments/round17_minfty_adv` (claims.tsv: **13** claims, ids `01..13`, manifest prefix `R17MINF-`),
4. `experiments/round17_ca_level5` (claims.tsv: **11** claims, ids `01..11`, manifest prefix `R17CA5-`).

Total **45** committed claims audited. Sibling lanes are read strictly as
committed JSON/TSV data (`pathlib` read + `json.loads`, never Python import).
All central arithmetic in this lane is exact: Python ints,
`fractions.Fraction`, GF(2) bit-masks, exact integer/rational characteristic
polynomials, and the exact number fields `Q(sqrt(2), i)` and
`Q(sqrt(2), sqrt(3))`. No floating point, no randomness, no wall clock, no
sibling imports. Nothing outside this lane's owned paths (`experiments/round17_wave3_audit/`,
`tests/test_round17_wave3_audit.py`) is written.

---

## 0. Headline verdict

* **One refutation.** `R17BALADV-01` is **refuted as stated**: its upper
  quantum-functional equality `E^theta(T) = sum_b theta_b log2 r_b` for
  *every* `theta in P(B)` including crossing/non-laminar support is false. The
  exact counterexample is the all-cuts-flat tensor `T = <2>_4 = U_2^4`
  (`n=4`, all 7 cuts flat rank 2, balanced) with crossing
  `theta = (1/2,1/2)` on `AB|CD` and `BC|AD`: the ordered projector product
  `P^{AB}_{(2,1,1)} P^{BC}_{(2,2)} T^{tensor 4}` is nonzero (support
  `16 -> 36 -> 384`, norm² `1/4`), giving
  `E^theta(T) >= (1/2) H((2,1,1)/4) + (1/2) H((2,2)/4) = (1/2)(3/2)+(1/2)(1) = 5/4 > 1 = sum_b theta_b log2 r_b`.
  This is the exact certificate of sibling claim `R17SPEC2-03` (BCFLN26 Claim
  D.3 / Remark D.4), independently reproduced here from first principles.
* **Valid sub-statements retained.** The lower-functional equality
  `E_theta = sum_b theta_b log2 r_b` holds for **all** `theta` on flat tensors;
  the upper equality holds for **laminar/noncrossing** `theta` (BCFLN Prop 3.2
  + CVZ Thm 3.24) and for **maximal-rank flat** tensors for all `theta`
  (`R17SPEC2-02`). The proof failure in `R17BALADV-01` §2(ii) is identified
  (overlapping factor `Q_{b^c}`).
* **28 claims replicated**, **16 replicated with qualification**, **1 refuted**,
  **0 underdetermined at claim level**; three underdetermined *sub*-findings
  are recorded explicitly (distinct-pair crossing-`theta` blindness;
  `epsilon_* in M^infty(M_2)`; reversed-order supremum).
* **No target file was modified**; all four lane manifests match the committed
  results/claims/source hashes; static scan finds 0 float literals and no
  RNG/clock/sibling imports in any lane.
* **Novelty verdict (modest, bounded).** The only frontier certificate
  independently reproduced from first principles is BCFLN Claim D.3 (the
  `U_2^4` crossing witness) and the D4/Q8 `Q(sqrt(2),i)` unitary; all other
  asymptotic/existence claims rely on cited (mostly unrefereed 2026) preprints
  and standard Strassen/CVZ facts. The CA spread/wire inequality is elementary
  and the CA census/resource table is a bounded finite scan. No priority claim
  beyond "not found in consulted sources".

---

## 1. Startup verification and source table

Startup `web_search` (executed before any file edit in this worktree):

* provider `openai`, query `arXiv 1709.07851 Christandl Vrana Zuiddam "asymptotic tensor rank"`,
* **response id `my0b3uwwecaizq`**, date 2026-12-23.

Then primary metadata/theorem text was fetched (arXiv abs pages and ar5iv/arXiv
HTML) the same day. Exact versions, dates, URLs and the theorem numbers used:

| key | work | arXiv / version date | journal/status | URL | theorems used and verified |
|---|---|---|---|---|---|
| CVZ | Christandl–Vrana–Zuiddam, *Universal points in the asymptotic spectrum of tensors* | **1709.07851v3**, v3 2018-05-26 | JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996 | https://arxiv.org/abs/1709.07851v3 | Def 2.3; Thm 2.4; Prop 1.6; **Lemma 3.1, 3.2**; **Def 3.3**; **Remark 3.4**; Thm 3.5; **Lemma 3.6**; Def 3.15, 3.16; Thm 3.19; **Thm 3.24** (`E^theta >= E_theta`); Thm 3.30, Cor 3.31; Def 3.32; **Thm 3.35**; Thm 4.20, Prop 2.6, 2.14, Thm 2.15 |
| SDW | Sakabe–Doğan–Walter, *Strassen's support functionals coincide with the quantum functionals* | **2601.21553v2**, v1 2026-01-29, v2 2026-10-02 | accepted FOCS 2026 (unrefereed) | https://arxiv.org/abs/2601.21553v2 | **Theorem I.1**: for every tensor `t` and every `theta in Theta`, `F_theta(t) = zeta^theta(t)` (scope: `Theta = P([k])`, singleton leg weights) |
| ALP | Alman–Li–Pratt, *The edge of the asymptotic spectrum of tensors* | **2604.01386v2**, v1 2026-04-01, v2 2026-09-27 | to appear FOCS 2026 (unrefereed) | https://arxiv.org/abs/2604.01386v2 | **Thm 1.1 / Cor 8.7** (upper support `zeta^theta`, `theta in Theta_(kappa)`, universal over every field); Cor 8.8; **Prop 1.9 / Thm 3.22** (`d>=4` points beyond quantum functionals); Cor 1.8 / Thm 3.9 |
| BCFLN | Botero–Christandl–Fraser–Leigh–Nieuwboer, *On quantum functionals for higher-order tensors* | **2604.18283v2**, v1 2026-04-20, v2 2026-09-18 | preprint (unrefereed) | https://arxiv.org/abs/2604.18283v2 | **Prop 3.2** (`E^theta <= M^theta` for laminar `theta`); Thm 3.1; Thm 3.14; **Claim D.3, Remark D.4** (`U_2^4` non-normalisation, order dependence); Def 4.1; Prop 4.2, 4.3; Thm 4.6; Prop 4.12; footnotes 6, 7 |
| VZ | Vrana–Zuiddam, *The asymptotic spectrum of tensors is connected* | **2611.34664v1**, v1 2026-11-25 | preprint (unrefereed) | https://arxiv.org/abs/2611.34664v1 | **Thm 1.9 (Thm 6.8)**: for pairwise non-crossing bipartitions, `F^theta` is a spectral point; Thm 1.1 (Thm 3.1) |
| AL26 | Alman–Li, *Asymptotic Rank Speedup Theorems, Revisited* | **2605.21738v2**, v1 2026-05-20, v2 2026-09-23 | CCC 2026 proceeding version (unrefereed) | https://arxiv.org/abs/2605.21738v2 | **Thm 1.2** (Coppersmith–Winograd: `R~(cw_2)=3 => omega=2`); **Thm 1.3**: `R~(cw_2) < 3.931` |
| BCLNWZ | van den Berg–Christandl–Lysikov–Nieuwboer–Walter–Zuiddam, *The moment polytope of matrix multiplication is not maximal* | **2503.22633v1**, v1 2025-03-28 | preprint | https://arxiv.org/abs/2503.22633v1 | metadata verified; Thm 1.4 (`p_4 in Delta(U_4) \ Delta(M_2)`), Thm 1.9 / Ex 4.4 as cited by both lanes |
| CA1 | Schlingemann, *On the structure of Clifford quantum cellular automata* | **0804.4447v1**, v1 2008-04-28 | background | https://arxiv.org/abs/0804.4447v1 | metadata verified |
| CA2 | Piroli–Cirac, *Quantum Cellular Automata, Tensor Networks, and Area Laws* | **2007.15371v3**, v1 2020-07-30, v3 2020-10-13 | background; journal ref PRL 125, 190402 (2020) not shown on arXiv abs page (unverified) | https://arxiv.org/abs/2007.15371v3 | metadata verified |
| GZ | Goyeneche–Życzkowski, *Genuinely multipartite entangled states and orthogonal arrays* | **1404.3586**, v1 2014-04-14, v2 2014-07-18 | Phys. Rev. A 90, 022316 (2014) per lane notes | https://arxiv.org/abs/1404.3586 | background / OA construction |
| RRKL | Rather–Ramadas–Kodiyalam–Lakshminarayanan, *AME state equivalence ... 36 officers* | **2212.06737v2**, v2 2023-09-14 | per lane notes | https://arxiv.org/abs/2212.06737v2 | degree-4 LU invariant 256 vs 208 (cited, not reproved) |

Classical Strassen references were not re-fetched: 1969 (Numer. Math. 13,
354–356, 7-term `M_2`), 1987 (Crelle 375/376, `Q~(MM_2)=4`), 1988 (Crelle 384,
`R~(MM_2)=2^omega`), 1991 (Crelle 409, support functionals).

---

## 2. Exact counts at a glance

* Claim rows: `round17_balanced_adv` 11, `round17_spectral_adv2` 10,
  `round17_minfty_adv` 13, `round17_ca_level5` 11; total 45; 0 malformed; ids
  unique; the same 9-column header (`id, claim, status, evidence, source,
  assumptions, strongest_objection, owner, round`).
* Manifest hashes: 4/4 results.json match; source files checked 6+7+6+6 = 25
  entries (all match, including test files); results bytes match.
* Static AST scan (13 lane Python files): float literals 0, complex literals 0,
  forbidden imports 0, sibling-lane imports 0; `from math import factorial, gcd`
  in `spectral_adv2/core.py` is exact integer arithmetic.
* This lane: **32 checks, 0 failures**; 45 verdict entries; 7 discrepancy items
  (D1–D7); 9 qualifications (Q1–Q9); 6 open risks (R1–R6); 11 source records;
  3 underdetermined sub-findings.

---

## 3. Schema, manifest, determinism, static audit

Dynamic schema audit (not hard-coded counts): counts **11 / 10 / 13 / 11**. The
task prompt's figures (12 for `balanced_adv`, 11 for `spectral_adv2`) disagree
with the committed `claims.tsv`; recorded as **D2**. Claim ids are prefixed only
in `balanced_adv` (`R17BALADV-01..11`); the other three lanes use bare `01..NN`
despite manifest prefixes `R17SPEC2-`, `R17MINF-`, `R17CA5-` (**D3**).
`balanced_adv/manifest.json` has no `claim_count` (the other three do: 10, 13,
11, all matching row counts).

Manifest audit: for each lane the SHA-256 of `data/results.json` equals
`manifest.results_sha256` (balanced_adv `aa55d844...`, spectral_adv2
`bda864a8...`, minfty_adv `e52b5e11...`, ca_level5 `6a628eaa...`) and every
`source_sha256` entry matches the committed file (0 mismatches).

Determinism: the four sibling runners were **not re-executed** (that would
rewrite target files); determinism is inferred from canonical JSON, matching
hashes, and the static scan (no floats, RNG, clock, or unordered sources of
nondeterminism detected). Recorded as open risk **R1**.

---

## 4. Cross-lane tension adjudication (critical): `R17BALADV-01` vs `R17SPEC2-03`

**The two statements cannot coexist.** Exact adjudication:

1. **CVZ Definition 3.3 order convention (verbatim from arXiv:1709.07851v3).**
   `E^theta(t) = sup_{(lambda^{(b)})} sum_{b in supp theta} theta(b) H(overline{lambda^{(b)}})`
   "with the supremum over all tuples `(lambda^{(b)})_{b in B}` of partitions
   `lambda^{(b)} |- n` such that `prod_{b in supp theta} P_{lambda^{(b)}}^{V_b} t^{tensor n} != 0`."
   So the product is over `b in supp theta` only, **in a fixed order**; CVZ
   Remark 3.4 states explicitly that the definition depends on the order because
   the projectors do not commute in general (they commute for `theta in P_nc`,
   Lemma 3.2), and `P_lambda^{V_b} := P_lambda^{V_S} P_{(n)}^{V_[k]}` is
   side-independent with image `S_lambda(V_S) (x) S_lambda(V_{S^c})`
   (Lemma 3.1). CVZ Theorem 3.24 gives `E^theta >= E_theta` for all `theta`.
   The symbology of `R17BALADV-01` (`E_theta(T) = E^theta(T) = sum_b theta_b
   log2 r_b`) uses exactly this `E^theta` (its source field cites CVZ Def 3.3
   and Thm 3.24).

2. **Exact counterexample (independently recomputed).** Let
   `T = <2>_4 = U_2^4 = |0000> + |1111> in (C^2)^{tensor 4}`: all 7 labelled
   cuts have flattening rank 2 and are flat (eigenvalues `1/2,1/2`), balanced;
   `B(T)=B(T)` matches. With `theta = (1/2,1/2)` on `AB|CD` and `BC|AD`
   (crossing, non-laminar), `lambda^{AB}=(2,1,1)`, `lambda^{BC}=(2,2)`:
   * `P^{AB}_{(2,1,1)}` has trace 45, `P^{BC}_{(2,2)}` has trace 40; both
     idempotent and symmetric (exact `S_4` character formula; nnz 1824/2232).
   * `P^{BC}_{(2,2)} T^{tensor 4}` has support 36 (norm² 2);
     `P^{AB}_{(2,1,1)} P^{BC}_{(2,2)} T^{tensor 4}` has support 384 and norm²
     **1/4** (nonzero).
   * The reverse order is **0** (`P^{AB}_{(2,1,1)} T^{tensor 4} = 0` because
     `ell((2,1,1))=3 > rank_AB(T)=2`).
   * `H((2,1,1)/4) = H(1/2,1/4,1/4) = 3/2`, `H((2,2)/4) = 1`, hence
     `E^theta(T) >= (1/2)(3/2) + (1/2)(1) = 5/4`, while
     `M^theta(T) = sum_b theta_b log2 r_b = (1/2) log2 2 + (1/2) log2 2 = 1`.
   * Therefore `E^theta(T) >= 5/4 > 1 = sum_b theta_b log2 r_b`: the equality
     asserted by `R17BALADV-01` fails for a single flat tensor (even with
     `T = S`), so `F^theta(T) >= 2^{5/4} > 2 = sum-value` and normalization on
     `<2>_4` fails. This reproduces BCFLN Claim D.3 / Remark D.4 and sibling
     claim `R17SPEC2-03` exactly.

3. **Where `R17BALADV-01`'s proof breaks.** Notes §2(ii) writes
   `Q = tensor_{b in B} P_{lambda^{(b)}}^{V_b}` and claims the reduced state
   satisfies `sigma_b ∝ P_{lambda^{(b)}}^{V_b} rho_b(t)^{tensor N} Q_{b^c} P_{lambda^{(b)}}^{V_b}`
   with `Q_{b^c} = tensor_{b' != b} P_{lambda^{(b')}}^{V_{b'}} >= 0`, concluding
   `Tr(P_{lambda^{(b)}}^{V_b} rho_b(t)^{tensor N}) > 0` and hence
   `ell(lambda^{(b)}) <= r_b`. For **overlapping** (crossing) bipartitions the
   factor `P_{lambda^{(b')}}^{V_{b'}}` acts on `V_b^{tensor N}` as well, so the
   factorisation into a function of `V_b` and a positive operator on `V_{b^c}`
   is invalid. The witness makes the failure explicit:
   `Tr(P^{AB}_{(2,1,1)} rho_{AB}^{tensor 4}) = 0` (Schur polynomial
   `s_{(2,1,1)}(1/2,1/2) = 0`) while the ordered product is nonzero.
   For **laminar** `theta` the projectors commute, each factor is individually
   nonzero on `T^{tensor N}`, and the argument is valid (equivalently BCFLN
   Prop 3.2). For **maximal-rank flat** tensors the bound
   `ell(lambda) <= min(dim V_S, dim V_{S^c}) = r_b` is immediate from the image
   `S_lambda(V_S) (x) S_lambda(V_{S^c})` of `P_lambda^{V_b}` (CVZ Lemma 3.1) and
   needs no commutativity, which is exactly why `R17SPEC2-02` survives: `<2>_4`
   is flat but **not** maximal-rank on the 2|2 cuts (`r=2 < min dim = 4`).

4. **What remains of `R17BALADV-01`.**
   * replicated: `E_theta(T) = sum_b theta_b log2 r_b` for every `theta` on flat
     tensors (rank monotonicity under local invertible filters; attained at the
     identity);
   * replicated: upper equality for laminar/noncrossing `theta` and for
     maximal-rank flat tensors (all `theta`);
   * **refuted**: the general "upper equality = rank sum for every
     `theta in P(B)`", hence the theorem's blanket statement (and its restatement
     in `R17BALADV-11` that matched flat pairs are blind to "every CVZ quantum
     functional at every weighting");
   * **underdetermined**: whether two **distinct** matched all-cuts-flat tensors
     can have different crossing `E^theta` under a fixed ordering (not proved or
     refuted here; `<2>_4` witnesses value failure only with `T=S`).

5. **`balanced_adv`'s own scans do not test this claim.** Its
   `all_theta_quantum_blindness_scans` calls `blindness_scan`, which computes
   `logval_from_ranks(ranksT, w)` vs `logval_from_ranks(ranksS, w)` — the
   rank-sum `M^theta` only, never `E^theta` via Young projectors (**D5**). For
   OA/AME(4,4) (maximal rank) the conclusion is still valid via `R17SPEC2-02`;
   for general flat pairs it is not.

6. **Verdict.** `R17BALADV-01`: **refuted (upper crossing scope)**;
   `R17SPEC2-02`, `R17SPEC2-03`: **replicated**; the harmonised statement is
   "flat tensors: lower equality for all `theta`; upper equality iff `theta` is
   laminar, or the flat tensor is maximal-rank on every cut".

---

## 5. `round17_balanced_adv` recomputations (claims 02–11)

All exact, from the lane's declared catalogue (11 tensors: Y3, U3, Delta_4,
M_2, OA_plus, OA_minus, T1_m1/T2_m1, T1_m2/T2_m2, T1_m3/T2_m3):

* **Profiles / flatness / balance (replicates R17BALADV-06/07, R17SPEC2-01/07).**
  * `Y_3 = <3>_3` and `U_3 = cw_2 = sum_{j=1,2}(|0jj>+|j0j>+|jj0>)`, dims 3³:
    matched complete profiles, all 3 cuts flat rank 3, balanced, concise,
    connected, norm² 3 vs 6; singleton charpoly `x³-x²+x/3-1/27 = (x-1/3)³`.
  * `Delta_4 = <4>_3` and `M_2` (triangle grouping `(2i+j, 2j+k, 2k+i)`), dims 4³:
    matched, all cuts flat rank 4, `(x-1/4)^4`, norm² 4 vs 8.
  * `OA/AME(4,4)` phase pair `(i,j,i+j,i+omega j)` over GF(4) (`omega=2`):
    signatures matched; ranks `[4,16,16,4,16,4,4]` on masks `[1,3,5,7,9,11,13]`;
    all flat (1|3 eigenvalue 1/4, 2|2 eigenvalue 1/16); balanced, concise,
    connected; norm² 16.
  * `T1_m/T2_m` (`m=1,2,3`, dims `(4*2^m,4,4,2,...,2)`): matched, all cuts flat,
    balanced, concise, connected; ranks `[8,8,8,2,4,4,4]` (m=1),
    `[16,16,16,4,8,8,8,2,8,8,8,2,4,4,4]` (m=2), 31 cuts matched (m=3); norms
    `16/8`, `32/16`, `64/32`.
* **Rank obstructions (R17BALADV-06, 04).** `U_3` party-0 slice space has
  dimension 3; its three 2×2 minors as polynomials in `(alpha,beta,gamma)` are
  exactly `-beta²`, `-gamma²`, `alpha²` (only common zero 0) ⇒ no nonzero
  rank-one element ⇒ `R(U_3) >= 4`; support gives `<= 6`; `R(Y_3)=3`. `M_2`
  party-0 slice space dim 4; basis slices have block form `diag(Lambda,Lambda)`
  (nonzeros only when low bit of `B` equals high bit of `C`; paired blocks
  equal) ⇒ every element has rank `2*rank(Lambda) in {0,2,4}` ⇒ no rank-one
  element ⇒ `R(M_2) >= 5`; explicit 7-term Strassen decomposition verified
  coefficientwise ⇒ `R(M_2) <= 7`; `R(Delta_4)=4`. `T1_m` A-slice space dim
  `4*2^m` (8, 16) with the same even-block structure per `D`-value ⇒
  `R(T1_m) >= 4*2^m + 1`; lifted 7·2^m decomposition verified for m=1,2;
  `R(T2_m)=4*2^m` (support = A-flattening rank).
* **Reduction identity (R17BALADV-05, R17BALADV-04/03).** Factorisations
  `T1_m = iota_{ABC}M_2 (x) Bell^m`, `T2_m = iota_{ABC}Delta_4 (x) Bell^m`
  verified by sparse tensor equality for m=1,2,3; `iota Delta_4 = (iota Delta_2)^{x2}`
  and `iota Delta_2 != Delta_[n](2)` verified. At every canonical cut (7, 15,
  31 cuts): `rank(iota Delta_2) in {1,2}`, `a_cut in {0,1}`,
  `rank(iota Delta_4) = rank(iota M_2) = 4^{a_cut}`, `rank T1 = rank T2`,
  `rank T1 = rank(iota M_2) * prod_r rank(Bell_r)` — all rows OK.
* **Theta rank sums (D5).** `M^theta` equality for all subset weightings
  (uniform and skewed): Delta_4/M_2 (3 cuts, 14 weightings), OA (7, 254),
  T1/T2 m=1 (7, 254), T1/T2 m=2 (15, 65534), 0 mismatches; probes exact:
  OA uniform 20/7, crossing-pair 4, singleton 2, T1_1 16/7, T1_2 8/3, Delta_4 2.
* **Diagonal 4-qubit scan (R17BALADV-10).** Over entries in `{-2..2}^4`:
  **80** balanced tensors (row/column squared-norm equality), **5** complete
  profile classes all of size **16**, **3** all-cuts-flat and **2** with
  non-flat 2|2 cuts; for every pair inside every class an explicit invertible
  2×2 local map (diagonal scaling times optional swaps) is constructed and its
  image verified equal to a scalar multiple of the target tensor (exact).
  Negative finding replicated.
* **Laminar enumeration.** n=4: 7 bipartitions, 3 crossing pairs `[3,5],[3,9],[5,9]`,
  64 laminar / 64 non-laminar subsets of 128. n=5: 832 laminar / 31936
  non-laminar of 32768 (15 bipartitions, 30 crossing pairs).
* **Flatness boundary (R17BALADV-08).** `D_2 = |000> + sqrt2|111>` one-party
  Gram `diag(1,2)`, `U_2 = W` Gram `diag(2,1)`: same spectrum {1/3,2/3}, both
  not flat; `1 - (log2 3 - 2/3) = 5/3 - log2 3 > 0` iff `32 > 27` (exact).
  Rational orthogonal `Q` preserves `B(Y_3)`, `B(U_3)`; `D=diag(1,2,3)` changes
  `B` and breaks matching. (`E(D_2)=1`, `E(U_2)=h(1/3)` are cited CVZ values.)
* **Moment-polytope finite ingredients (R17BALADV-09).** `P_4 = (A (x) B (x) C)Delta_4`
  support 6; slices along party 0 are `[I_3|0]` and `[0|I_3]`; every sampled
  rational combination has rank 3 ⇒ `minrank(P_4)=3`. Over `Q(sqrt(2),sqrt(3))`,
  `P'_4 = (I (x) D_B (x) D_C)P_4` has exact partial traces `6I_2`, `4I_3`,
  `3I_4` (balanced). The non-membership `p_4 not in Delta(M_2)` is external
  (2503.22633v1 Thm 1.4).

---

## 6. `round17_spectral_adv2` recomputations (claims 01–10)

* **Maximal-rank / laminar values.** As above; OA 20/7, 4 crossing, 2 singleton;
  Delta_4/M_2 exponent 2; T1_1 16/7; T1_2 8/3. Proof structure verified against
  CVZ Lemma 3.1/3.2 (image `S_λ(V_S) (x) S_λ(V_{S^c})`; the `R17SPEC2-02`
  proof sketch compresses this, see Q8).
* **Non-laminar certificate (`R17SPEC2-03`).** See §4: traces 40 and 45;
  idempotent; symmetric; nnz 2232/1824; support `16 -> 36 -> 384`; norm² `1/4`;
  reverse order 0; `E^theta >= 5/4 > 1 = M^theta`. Matches BCFLN Claim D.3 and
  Remark D.4 (fetched text). Correctly scoped to the natural fixed ordering;
  no claim about exotic points.
* **Support/edge evaluation (`R17SPEC2-04`).** For each of Y3/U3, Delta_4/M_2,
  OA±, T1/T2 (m=1,2): explicit rational row-adapted bases `P_i` are invertible,
  `rank(P_i M_i) = r_i` with exactly `r_i` nonzero rows; the adapted tensor's
  support projection sizes equal the singleton ranks `r_i` (hence `<= r_i`).
  Grouped rank triples: OA all six `[16,4,4]`; Delta_4/M_2 `[4,4,4]`; T1_m1
  sorted `{2,4,8}x3, {4,4,4}, {4,8,8}x2` (matches sibling multisets); all
  grouped cuts flat and profiles matched. Upper bound over Q via the adapted
  basis; lower bound over C via CVZ Thm 3.35 + Thm 2.4(3) for `theta` on
  singletons; ALP edge functionals are upper support functionals for
  `theta in Theta_(kappa)` (ALP Thm 1.1 / Cor 8.7 verified) so the same basis
  bound applies; field comparison valid for subfields of C. Positive
  characteristic not claimed.
* **Grouping axioms (`R17SPEC2-05`).** Finite exact checks: (normalisation)
  `M_{AB|C|D}(<2>_4)` equals `<2>_3` in block dims `[4,2,2]` with block AB
  index `3x`; (multiplicativity) `M_p(T (x) S)` equals
  `M_p(T) (x) M_p(S)` after the canonical block-coordinate digit-interleaving
  permutation; (additivity) `M_p(T (+) S) = E(M_p(T) (+) M_p(S))` where `E` is
  the pure-summand inclusion, and the merged direct sum is supported on pure
  summands. Construction is implicit in BCFLN footnote 6 (modest novelty).
* **D4/Q8 (`R17SPEC2-06`).** Group axioms verified for `D4 = <r,s | r^4=s^2=1, srs=r^{-1}>`
  and `Q8 = <i,j | i^2=j^2=(ij)^2=-1>` in the lane's index orders (`1,i,j,k`).
  Tensors `abcd=e`: 512 unit entries, norm² 512; profiles matched, ranks
  `[8,8,20,8,8,8,8]` (mask 5 = `AC|BD` rank 20, non-flat), six flat cuts;
  singleton charpoly coefficients `[1,-1,7/16,-7/64,35/2048,-7/4096,7/65536,-1/262144,1/16777216]`.
  Exact `Q(sqrt(2),i)` Fourier unitaries: character rows normalised by
  `sqrt(1/8) = sqrt2/4`, 2-dim irrep block by `sqrt(2/8) = 1/2`; both unitary;
  `U = U_Q8^† U_D4` unitary; `(U^{tensor 4}) T_D4 = T_Q8` on **all 512** entries.
  LU ⇒ all spectral points equal (CVZ Lemma 3.6 degeneration monotonicity for
  all `theta`, verified in source).
* **ALP witness (`R17SPEC2-08`).** `p=3^12=531441`, `q=2^12=4096`,
  `sqrt(p)=729`, `sqrt(q)=64`, `2(729+64)=1586`, `min=4096>1586`;
  `p^{1/3}=81`, `q^{2/3}=256`, `2(81+256)=674<1586`. Existence and formulas
  external (unrefereed ALP Prop 1.9 / Thm 3.22, Cor 1.8 / Thm 3.9); no explicit
  point.

---

## 7. `round17_minfty_adv` recomputations (claims 01–13)

* **Rank mass bound arithmetic.** `2*(1/3) = 2/3 < 1`, `2*(2/5) = 4/5 < 1`;
  midpoints for `(d,r) in {(2,3),(2,4),(3,4),(2,5)}` give `d*b < 1`; proof via
  `m <= r_A^t` atoms of weight `<= b^t`, then continuous test functions /
  Portmanteau.
* **Filtered `U_4`.** `diag(1,1,1,eps)` on party 0 for `eps in {1/2,1/3,1/5}`:
  every cut has exact charpoly `(x - 1/(3+eps²))³ (x - eps²/(3+eps²))` (e.g.
  `eps=1/2`: `1,-1,60/169,-112/2197,64/28561`), matching sibling data.
* **Tensor-power arithmetic.** `(4/5)^t < 1` for t=1..7; `3^t > 2^t` for
  t=1..5; `M^infty(U_4)` strictly contains `M^infty(U_2)`.
* **Operations.** `U_2f (x) U_2` (atoms `{1/5,4/5} x {1/2,1/2}`) has charpoly
  `(x-1/10)^2 (x-2/5)^2` on every cut (convolution formula). Direct sum
  `U_2f (+) U_2` has `alpha = 5/7` and atoms `{1/7,1/7,1/7,4/7}`, matching
  `alpha s_alpha^* mu(T) + (1-alpha) s_{1-alpha}^* mu(S)`. `U_2 (+) U_2 = U_4`
  and `U_2 (x) U_2 = U_4` verified. Bipartite counterexample: `diag(1,1)` and
  `diag(1,2)` have charpolys `(x-1/2)^2` and `x²-x+4/25` (atoms `1/5,4/5`), both
  rank 2. Refutations recorded (tensor-power invariance; profile equality iff
  `M^infty` equality; regularisation does not enlarge `M` via
  `delta_{1/sqrt(3)} in M^infty(U_2) \ M(U_2)`).
* **Q(√2,√3) witness.** `P_4` support 6, slices `[I_3|0]`, `[0|I_3]`, sampled
  combinations rank 3, `minrank(P_4)=3`; `P'_4` marginals exactly `6I_2`,
  `4I_3`, `3I_4` (scalars in `Q(sqrt2,sqrt3)`).
* **Analytic notes.** The profile-measure convention `H(mu) = int (-log x) dmu`
  (weights are atom positions) is weakly lower semicontinuous, which justifies
  both the weak-closure step of `R17MINF-03` and
  `sup_{M^infty} H_theta = sup_t (1/t) E_theta(T^{tensor t})` in `R17MINF-07`
  (qualification Q6). The `R17MINF-06` conditional route remains conditional
  on external `2503.22633v1` Thm 1.4/1.9 and `epsilon_* in M^infty(M_2)` stays
  open (underdetermined finding).

---

## 8. `round17_ca_level5` recomputations (claims 01–11)

* **Model and costs.** `K(R,tau) = sum_{l=0}^{tau-1}(1+2Rl) = tau + R tau(tau-1)`;
  `Wire = N sum_s (2R_s + 2) = 2N(sum_s R_s + tau)`; exact integer.
* **Rule-150 table (11 rows).** Recomputed with `P = S^{-1}+1+S`:
  orders `d(5)=3, d(7)=7, d(8)=4, d(10)=6, d(11)=31, d(13)=21`, `P^T P^{d-T}=I`
  and `P^d=I` for every row. Exact cost vectors `(D_1,V_1,K_1,W)`:
  * N=5 T=1: (1,5,1,20); T=2 (partner mask 13): (2,10,4,30);
  * N=7 T=1: (1,7,1,28); T=6 (mask 91): (6,42,36,56);
  * N=8 T=1: (1,8,1,32); T=3: (3,24,9,64); T=2: self-pair (2,16,4,48);
  * N=10 T=1: (1,10,1,40) vs (5,50,25,100);
  * N=11 T=1: (1,11,1,44) vs partner `D_1=None` (rho=5), W=132;
  * N=13 T=1: (1,13,1,52) vs partner `D_1=None` (rho=6), W=182;
  * ties: N=7 T=2 vs 5: W=42 both, `D_1` 2 vs 5; N=7 T=3 vs 4: W=56 both,
    `D_1` 3 vs 4.
  `None` entries are consistent with the theorem: `rho(p) <= sum R_s`, so a
  partner with `rho >= 5` cannot be realised at radius 1.
* **Bridge inequality.** 80 computed `(R,tau)` entries, 0 failures of
  `tau*R >= rho` and `Wire >= 2N(rho+1)`.
* **Lambda equality.** 0 mismatches at all 1022 cuts (N=5), all 16382 cuts
  (N=7), and at 400 deterministic sampled cuts for each of N=8,10,11,13.
* **Gram spot checks.** 12 declared N=5 canonical cuts (min side `<= 3`, first
  12 sorted): for T=1 and T=2, exact integer Gram satisfies `rank_Q = 2^lambda`,
  `G^2 = 2^{5-lambda} G`, and integer charpoly
  `(x - 2^{5-lambda})^{2^lambda} x^{size-2^lambda}` (0 mismatches). Because
  graph states of linear maps are flat on every cut, lambda equality implies
  identical complete spectra (D7/Q4).
* **Circulant census (N≤7).** Class counts `4,8,16,27,58,107` and histograms
  `{1:4},{1:8},{1:16},{1:22,2:5},{1:52,2:6},{1:86,2:21}`; max class size 2;
  every size-2 class is exactly `{P,(P^T)^{-1}}` (0 non-duality pairs);
  radius-one depth-difference pairs: N=5 `{13,19}` depths `(2,1)`; N=7
  `{25,61}` `(4,3)`, `{37,103}` `(2,5)`, `{67,91}` `(1,6)` (`67 = S^{-1}+1+S`).
* **Nonlinear ECA scans.** N=3: all 256 rules, T=1..3 give exactly 256 distinct
  ring maps, min-depth histogram `{1:256}`; T=1 complete-profile census 72
  classes `{2:16,4:56}`. N=4: 457 distinct maps over T=1,2, histogram
  `{1:256,2:201}`; min-side≤2 filter (36 canonical cuts) gives 162 classes and
  exactly one mixed-depth class: depth-1 rules 90,165 vs depth-2 tensors from
  rules 60,102 and 153,195; full 127-cut profiles split it into 2 same-depth
  classes, distinguishing cut mask 21 (rank 4 vs 2; integer charpolys
  `(x-4)^4 x^4` vs `x^2(x-8)^2`). No cross-depth matched complete spectrum.
* **Scope/no-go.** The additive-class no-go (B-factorizable) is logical; cut
  determined prices and CVZ functionals are matched on matched-profile pairs; no
  geometric-price separator constructed. Register O1–O8 consistent.

---

## 9. Analytic / quantifier audit (summary)

* **CVZ definitions and directions.** Def 3.3 product over `b in supp theta`,
  order fixed (Remark 3.4); `P_lambda^{V_b}` side-independent with
  `S_lambda(V_S) (x) S_lambda(V_{S^c})` image (Lemma 3.1); commuting for
  noncrossing (Lemma 3.2); Thm 3.24 direction `E^theta >= E_theta`; Thm 3.5
  normalization/subadditivity/submultiplicativity for `theta in P_nc` and
  `F^theta(<r>)=r`; Lemma 3.6 degeneration monotonicity for **all**
  `theta in P(B)` (validates D4/Q8 no-go); Thm 3.35 and Thm 2.4(3) scoped to
  `theta in P([k])` (singleton), which is what makes the support-functional
  evaluation leg work (D4).
* **BCFLN.** Prop 3.2's proof is valid (commutation ⇒ each factor nonzero ⇒
  `ell(lambda_b) <= R_b`); Claim D.3's witness and Remark D.4's order statement
  verified numerically-exactly here; Thm 3.1 (upper/lower separation for laminar
  non-singleton `theta`) does not conflict with flat-tensor values because the
  separation tensor is not all-cuts-flat.
* **VZ Thm 1.9.** Noncrossing upper quantum functionals are spectral points;
  consistent with the blind value on flat tensors.
* **ALP.** Edge functionals are upper support functionals over every field
  (Thm 1.1/Cor 8.7), so the adapted-basis upper bound applies; Cor 8.8 supplies
  the basis; Prop 1.9/Thm 3.22 existence is nonconstructive.
* **Alman–Li.** Thm 1.2 and Thm 1.3 quoted correctly; `cw_2` matches `U_3`.
* **minfty.** Weak limits via continuous test functions (closed sets), the
  rank-mass bound uses `r_A^t`; entropy-point transfer uses LLN and weak
  closedness; `R_theta` uses weak l.s.c. of `H(mu) = int(-log x) dmu`;
  operation formulas are exact for profile measures; direct-sum weights
  `alpha = ||T||^2/(||T||^2+||S||^2)`; `U_d` single-atom profiles via flat rank
  filters.
* **CA.** Additive-class analytic proof is valid on the wrapped ring (Laurent
  exponents bounded by `sum R_s`; reduction mod N cannot increase signed
  radius); no unwrapped-regime hypothesis used; `rho(p_C)` is a tensor-level
  invariant, not determined by `B(T)` (duality pairs have different `rho`).

---

## 10. Independent verdict ledger (45 claims)

Full per-claim basis is in `results.json["verdict_ledger"]`. Summary counts:
**28 replicated, 16 replicated_with_qualification, 1 refuted, 0 underdetermined**.

* `round17_balanced_adv` (11): R17BALADV-01 **refuted**; 02/03/04/07/08/09/11
  replicated_with_qualification; 05/06/10 replicated.
* `round17_spectral_adv2` (10): 04/07/08/09 replicated_with_qualification;
  01/02/03/05/06/10 replicated.
* `round17_minfty_adv` (13): 04/07/11 replicated_with_qualification; 01/02/03/05/06/08/09/10/12/13
  replicated.
* `round17_ca_level5` (11): 08/11 replicated_with_qualification; 01–07/09/10
  replicated.

Underdetermined sub-findings (not claim-level): (i) distinct-pair blindness for
crossing `E^theta` on matched flat pairs; (ii) `epsilon_* in M^infty(M_2)`;
(iii) reversed-order supremum value on `<2>_4`.

---

## 11. Registers

**Discrepancy register (D1–D7)**: D1 refutation of `R17BALADV-01` (see §4);
D2 prompt vs committed claim counts (12/11 vs 11/10); D3 claim-id prefix
inconsistency; D4 SDW Theorem I.1 singleton scope wording; D5 balanced_adv
all-theta scans evaluate `M^theta` rank sums, not `E^theta`; D6 `R17SPEC2-03`
order-dependence witness scoping; D7 CA lambda certificates vs full spectra
(flatness bridges the gap).

**Qualification register (Q1–Q9)**: crossing upper functionals excluded from
`K`/`QG4`; unrefereed 2026 preprints; external numerical theorems
(`Q~(M_2)=4`, `R~(M_2)=2^omega`, `Q~(U_3)=3`, `R~(U_3)<3.931`, `p_4 not in
Delta(M_2)`, `U_4 << M_2`, `T_lq` membership/extension); bounded caps; valid
sub-statements of R17BALADV-01; minfty `H(mu)=int(-log x)dmu` convention;
GL/balance GIT citations; spectral_adv2 Thm 2 compressed proof; CA novelty
bounded-search.

**Open-risk register (R1–R6)**: no re-execution of sibling runners; the
refutation is single-tensor and distinct-pair crossing blindness is
underdetermined; all open problems remain open; N>7 CA spectra are sampled (and
inherit the equality via flatness); PRL journal reference for 2007.15371
unverified; GP1–GP8 delta-compatibility not audited.

---

## 12. Source/novelty verdict and no-substitution audit

* All four lanes' novelty statements are bounded ("not found in consulted
  sources"); no priority claim is warranted from a bounded search. The 2026
  preprints are unrefereed; the only frontier result reproduced here from first
  principles is BCFLN Claim D.3 (plus the D4/Q8 unitary and the elementary CA
  inequality).
* **No-substitution audit.** This lane's Python files import only stdlib
  (`ast`, `collections`, `fractions`, `itertools`, `json`, `hashlib`, `pathlib`,
  `typing`) plus `experiments.round17_wave3_audit.cores`; 0 float literals;
  0 sibling-lane imports; sibling lanes are read as `results.json`/`claims.tsv`
  data only. Target artifact hashes (results + claims for all four lanes) are
  recorded and match their manifests, confirming targets were not modified by
  this audit.

---

## 13. Reproduction and caps

```bash
python3 -m experiments.round17_wave3_audit.run_all
python3 -m pytest -q tests/test_round17_wave3_audit.py
python3 tools/verify_manifests.py
```

`run_all` writes `results.json` (canonical JSON, sorted keys, 2-space indent,
trailing newline) and `manifest.json` (SHA-256 of results, own sources, test
file and audited artifacts). Runtime of `build_all()` is about 31 s (CA census
~8 s, nonlinear scans ~12 s, catalog/reduction ~4 s). Declared caps: 11
catalogue tensors; projector n=4, D=4; diagonal family entries in [-2,2];
m ≤ 3; CA circulant N ≤ 7, Rule-150 N ∈ {5,7,8,10,11,13}, tau ≤ 16, nonlinear
N ∈ {3,4}; theta denominators 3,4,5,7,15. All bounded computations certify
finite identities/orderings only.

---

## 13. Post-audit target remediation (coordinator, after commit d2e2299 / audit 12af771)

The target `round17_balanced_adv` lane was repaired in response to D1/D4/D5:
R17BALADV-01 was rewritten to the scoped theorem (lower E_theta all theta;
upper E^theta for laminar/noncrossing theta; maximal-rank flat all theta via
R17SPEC2-02), the refuted unqualified crossing-upper statement is preserved as
R17BALADV-12 with the exact U_2^4 certificate (5/4 > 1; ordered product
nonzero, reverse zero), R17BALADV-02 excludes crossing upper functionals from K
and scopes SDW Theorem I.1 to singleton leg weightings, R17BALADV-11 corrects
the open ledger, core scans are explicitly labeled rank-sum `M^theta`
certificates (not crossing `E^theta`), manifest claim_count=12 added, and
notes section 2/10 records the repair. Audit registers/claims were refreshed
post-remediation: 46 target claims (12/10/13/11), verdict ledger 28 replicated,
17 replicated_with_qualification, 1 refuted (R17BALADV-12 historical), and the
U_2^4 crossing witness remains an independently reproduced certificate. No
other target lane was changed.
