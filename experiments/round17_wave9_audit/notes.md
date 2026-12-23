# Round-17 Wave-9 independent adversarial audit lane (`R17W9AUD-`)

Owner: `round17-wave9-audit` · round 17 · prefix `R17W9AUD-` · owned paths
`experiments/round17_wave9_audit/**` and `tests/test_round17_wave9_audit.py`.

Audited HEAD: **`cc7c8c0`** (Round 17 Wave-9 integration).
Audited lanes (read only as committed TSV/JSON/manifest/source text; never
imported, executed or edited):

| lane | committed claims | committed checks | prefix |
|---|---|---|---|
| `round17_tcsf` | 13 | 14 | `R17TCSF-` |
| `round17_tcsf_audit` | 12 | 7 | `R17TCSFA-` |
| `round17_coherent` | 13 | 10 | `R17COHER-` |
| `round17_pauli` | 19 | 10 | `R17PAULI-` |
| `round17_balcon` | 15 | 15 | `R17BALCON-` |
| **total** | **72** | 56 | |

**D1 (dispatch metadata).** The Wave-9 audit dispatch brief quoted 14/13/20
claims for `round17_tcsf`/`round17_tcsf_audit`/`round17_pauli`. The committed
`claims.tsv` and `manifest.json` at `cc7c8c0` have **13/12/19** (total 72, not
75). All five lanes are internally consistent; the verdict ledger below covers
the committed 72 claims.

Commands:

```bash
python3 -m experiments.round17_wave9_audit.run_all
python3 -m pytest -q tests/test_round17_wave9_audit.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction`, GF(2) bit
masks and Q(i) pairs. The lane modules contain no float/complex literals, no
RNG/clock, no third-party numerical library and no sibling-lane import (AST
scan in the runner and tests). Bounded searches/certificates certify finite
facts only.

---

## 1. Primary sources fetched (before any lane edit)

`fetch_content` response ids and URLs are recorded in
`data/results.json.startup_web_search`; every quoted string is stored in
`results.json.sources[].quotes` with a SHA-256 `quote_sha256`.

| key | exact version / URL | independently verified statements |
|---|---|---|
| KLEINBERG16 | arXiv:1605.08416v1 [math.CO] (26 May 2016; only v1; no journal ref; DOI 10.48550/arXiv.1605.08416; unrefereed). Abstract PDF/HTML fetched (`my0p7m1spiz6rp`, `my0p7le7o8eecx`). | Definition 1 (tri-colored sum-free), Definition 2 (perfectly matched sequence), Theorem 1 (`3 dim L_{n,d}`, `d=floor((p-1)n/3)`), p=2 `dim < 2C -> 6C`, Theorem 2 (Elkin 2011), Section 3 and abstract lower bound `C(n,floor(n/3)) · 2^{-sqrt(16n/3)}`; **PDF title page internally prints "September 10, 2018"** (date oddity confirmed) while the arXiv stamp is `arXiv:1605.08416v1 [math.CO] 26 May 2016`. |
| KSS18 | arXiv:1607.00047v3 (6 Jul 2018); *Discrete Analysis* 2018:12, 10 pp, DOI 10.19086/da.3734; PDF/HTML fetched (`my0p7m7r9besk4`, `my0pdvgy5ofon7`). | `theta = min_{rho>0}(1+rho+...+rho^{q-1}) rho^{-(q-1)/3}`; Theorem 1 (`[BCCGNU Thm 4.14]`, `3 theta^n`); Theorem 2 (n under the square root; subexponential); Theorem 4 (`[Pebody Thm 4]`); Theorem 13; "What we denote theta is called qJ(q) in [5]". Author order differs between arXiv metadata and published PDF (same authors). |
| BCCGNU | arXiv:1605.06702v4 (14 Jan 2017); *Discrete Analysis* 2017:3, 27 pp, DOI 10.19086/da.1245; PDF fetched (`my0p7mkum6s2ti`). | Definition 3.1 (3-dimensional perfect matching), Theorem 4.14 (`3·|H|·J(q)^n`), Eq. (4.10) `J(s) = (1/s) inf_{0<x<1} (1-x^s)/(1-x) x^{-(s-1)/3}`; `J(2)=3/2^{5/3}=theta/2`, so `2J(2)=theta=3/2^{2/3}`. |
| PEBODY18 | arXiv:1608.05740v3 (5 Jul 2018); *Discrete Analysis* 2018:13, 7 pp, DOI 10.19086/da.3733; PDF fetched (`my0p7y9klaujb6`). | Theorem 4 (compatibility of decreasing distributions), Theorem 2. |
| CVZ18 | arXiv:1709.07851v3 (26 May 2018); JAMS 36(1) (2023) 31-79, DOI 10.1090/jams/996; PDF fetched (`my0pdo210hmudj`). | Example 1.4 (gauge points `zeta^{(i)}=dim V_i` from STR88 Eq. (3.10)), Proposition 1.6 (`Q~=min`, `R~=max` over spectral points), Remark 1.2, Theorem 3.30, Corollary 3.31, Corollary 5.7 (asymptotic slice rank = `min_theta 2^{E_theta}`). |
| CVZ_GRAPH | arXiv:1609.07476v2 (10 Sep 2019); J. comput. complex. 28 (2019) 57-111; PDF fetched (`my0pdiyrgc2jxh`). | Definitions 1.1.5/1.1.12/1.1.15, Propositions 1.1.16/1.1.20 (`R(A phi)<=R(phi)`, `Q(phi)<=Q(A phi)`, so flattening rank 4 gives `q<=log_2 4=2`, `Q~<=4`). |
| VC17 | arXiv:1603.03964v2 (30 Mar 2016), CMP 352(2) 621-627 (2017), DOI 10.1007/s00220-017-2861-6; abstract fetched (`my0pdhn75v7xni`). | metadata only; Theorem 1 quoted via CVZ_GRAPH. |
| VZ26 | arXiv:2611.34664v1 (25 Nov 2026), unrefereed preprint; abstract fetched (`my0p7xnio9ebps`). | metadata only; Theorem 1.1/6.8 numbers relied on from committed Wave-8 audit. |
| STR88 / STR69 / STR91 | J. Reine Angew. Math. 384 (1988) 102-152; Numer. Math. 13 (1969) 354-356; J. Reine Angew. Math. 413 (1991) 127-180. | full texts not fetched; gauge-point and support-functional statements quoted via CVZ/CVZ_GRAPH; the 7-term `M_2` rank decomposition was re-certified independently in `core.strassen7_certificate`. |

Collisions flagged: KLEINBERG16 (characteristic 2, single author) vs KSS18
(`C_q^n`, Discrete Analysis 2018:12) vs PEBODY18 (Discrete Analysis 2018:13);
CVZ graph tensor vs the additive-group tensor `T(G_m)=sum |a,b,a^b,a^b>`.
Lower-bound threshold is unspecified; the abstract's `C(m,floor(m/3))` lower
bound is proved in the body for `3|m` and padded otherwise (constant-factor
loss, exponential rate unaffected).

---

## 2. Independent exact recomputations

Everything below is recomputed by `experiments/round17_wave9_audit/core.py`
from the mathematical definitions; target code is never imported.

* **Support / signs / normalization.** `T_kind^{x n}` has local dimension
  `4^n`, support `{(A,B,A^B,A^B)}` size `16^n` and `±1` coefficients for
  `n=0,1,2,3` (trivial `+` only; pauli `12+/4-` at `n=1`, `160+/96-` at
  `n=2`). Cocycle identities hold on all 64 (`n=1`) and 4096 (`n=2`) triples,
  0 violations; `q_alt = delta f` with `f(a)=a_1 a_2`. Normalization is
  `m=2n` (if `m=n`, `Q_M(T^{x2})=6` already forces
  `sqrt(6) > 2^{H_2(1/3)}`, exact sixth powers `216*16 > 729`).
* **Endpoint arithmetic.** `H_2(1/3)=log_2 3-2/3`,
  `2^{2H_2(1/3)}=9/2^{4/3}=(729/16)^{1/3}=3.571652...`,
  `theta=2^{H_2(1/3)}=3/2^{2/3}=(27/4)^{1/3}=1.88988...`.
  Exact integer cube checks confirm `3571652/10^6 < c < 3571653/10^6` and
  `1889881/10^6 < theta < 1889882/10^6`; `c>sqrt(6)` (sixth powers
  `531441/256 > 216`), `c>5/2`, `c>3`, `c<4`, `theta>6^{1/4}`, `theta>sqrt2`,
  `theta<2`. `theta` minimisation: derivative numerator `2rho-1`, unique
  minimum at `rho=1/2`. Binomial squeeze proved for all 3321 pairs `m<=80`
  with 0 failures; cube upper check `16^n C(2n,floor(2n/3))^3 <= 729^n` holds
  for `n=1..30`.
* **TCS / boxes.** Exhaustive equal-size `(A,B,C)` boxes: `m=1` has 10 triples,
  5 matching boxes; `m=2` has 346 triples, 65 boxes; 0 mismatches with the TCS
  definition. Exhaustive `16^4=65536` subset quadruples at `n=1` give exactly
  64 distinct matching sets (16 of size 1, 48 of size 2) and max box diagonal
  2.
* **Normalized r=6 search reconciliation (D5).** Independent DFS under
  `a_1=0, a_2=1, b free` gives **10752** solutions at **247537** nodes
  (matching tcsf/tcsf_audit/balcon). Adding the independent b-translation
  `b_1=0` gives **672** solutions at 15472 call-count nodes (pauli reports 672
  at 15470 nodes with a pair-insertion counter). Exact factor **16=|F_2^4|**:
  `16*672=10752`; at `m=2`, `4*2=8`. `r=7` gives 0 for both normalizations;
  caps are not hit.
* **Witnesses.** tcsf/pauli r=6 triples `(0,0,0),(1,2,3),(4,8,12),(6,11,13),
  (9,14,7),(10,15,5)` with projections `A=[0,1,4,6,9,10]`,
  `B=[0,2,8,11,14,15]`, `C=[0,3,5,7,12,13]` and Pauli coefficients
  `[1,1,1,-1,-1,1]`. Balcon's r=6 subsets recover a unique ordered matching
  `(0,0,0),(1,6,7),(2,9,11),(4,14,10),(8,13,5),(15,12,3)` with Pauli
  coefficients `[1,1,-1,1,-1,-1]`; the naive sorted zip is **not** a TCSF (D7).
  n=1 boxes: pauli `[1,1]`, tcsf signed `[1,-1]`.
* **Pauli gauge scope (D6).** Full-support local diagonal gauge rank is 8
  (`n=1`, 16 points) and 42 (`n=2`, 256 points); `q_pauli` is not in the span
  and `q_alt` is, at both n. Among the 9 rectangles only `d=d'=3` has odd
  Pauli holonomy and is non-gaugeable (gauge rank 3; rank 4 when c labels are
  distinct); `q_alt` is gaugeable on all 9. Matchings: gauge ranks 2 and 6,
  `q_pauli` in span. Repeated-label pair `(2,1,3)` (-1) and `(0,3,3)` (+1)
  shares c=3 and is not D-leg gaugeable, but it is not a matching and a
  party-0 scaling would remove both signs (a labels distinct). All 96 affine
  support-preserving local permutations: 0 gauge `q_pauli`, 96 gauge `q_alt`.
* **Partial transpose / algebras / cocycles.** `rho_01` rank 4, trace 16 for
  all three twists. Partial transpose on party 0 or 1 has rank 4 and integral
  charpoly `x^16-16x^15+96x^14-256x^13+256x^12=x^12(x-4)^4` for
  `T_trivial`/`T_alternating`, but rank 16 and a distinct integral degree-16
  charpoly for `T_pauli`. `q_alt` algebra is commutative (`C^4`, centre dim 4,
  4 characters `e1->s1,e2->s2,e3->-s1s2`); `q_pauli` algebra has centre dim 1
  and is `M_2` via `I,X,Z,XZ` (all 16 products, matrix-basis rank 4). Exactly
  16 normalized cocycles (rank 4), gauge rank 8, intersection dimension 1
  (`{0,q_alt}`), 8 classes of size 2, PT rank 8/8 (4 classes rank 4, 4 rank
  16), all classes constant.
* **Coherent theorem and counterexample.** `Q(T)=max_{B_i in GL} Q_M((x_i B_i)T)`
  is proved by the rank-r factorisation `M_i=P_i B_i`; wording "extend `M_i` to
  an invertible `B_i`" should be read as that factorisation. Counterexample
  `T=(A^{x3})<2>_3`, `A=[[1,1],[1,2]]`, `det=1`, inverse `[[2,-1],[-1,1]]`:
  entries `2,3,3,5,3,5,5,9`, full support 8, profile `[2,2,2]`, `Q_M(T)=1`,
  `(A^{-1})^{x3}T=<2>_3`, `Q(T)=2`; strict coherent gap 1 vs 2.
* **Cluster / P4 / alternating.** `H^2=2I`; `H` on **0-indexed** parties 1 and
  3 maps `P4` exactly to `4*T(G_1)` (D10); `T(G_1)^{x2}=T_trivial`; diagonal
  `f(a)=(-1)^{a_1a_2}` on parties 0,1,2 maps `T_trivial` to `T_alternating`.
  Hence `Q~(T(G_1))=Q~(P4)=Q~(T_trivial)^{1/2}` and (Fekete)
  `Q~(S^{xk})=Q~(S)^k`; conditional bracket `theta in [3/2^{2/3},2]`.
* **Spectral-point refutations.** `M_2=<2,1,1> x <1,2,1> x <1,1,2>` entrywise
  (dims `(4,4,4)`, factors support 2, 1-dim leg, `Q=Q~=1`, `R=R~=2`); exact
  Strassen 7-term decomposition `R(M_2)<=7<8`, so `Q~` and `R~` fail general
  multiplicativity (and are not universal spectral points). `H_4^2=4I`;
  `H_4^{x4}T_trivial` support 16 coeff 16 = 16 times `(C,D,A,B)`-permuted
  `T_trivial`; `H_4^{x4}T_pauli` support 64 (`+8` ×48, `-8` ×16);
  `F^{x3}A_trivial=16 Delta_4`. `Q_M(<4>_3)=4 > Q_M(A_trivial)=2` (GL-equivalent
  over Q); `Q_M(K_4)=2` and `Q_M(K_4^{x2})>=5>4` via the r=5 box; `Q_M(OA)=3`,
  `Q_M(T(G_1))=1`, `Q_M(T_rect)=1`, `Q_M(T_trivial)=Q_M(T_pauli)=2`.
* **Balcon master table.** All **22** committed rows were rebuilt from the
  committed definitions and their exact profiles/flags recomputed with **0
  mismatches** (including `K_4 [4,4,16,4,4,4,4]`, `D_4/Q_8 [8,8,20,8,8,8,8]`
  with mask 5 non-flat, `OA± [4,16,16,4,16,4,4]`, twisted
  `[4,4,16,4,16,4,4]`, T1/T2 m=1,2 all-cuts-flat, `T_rect [2,2,4,2,4,2,2]`,
  `W_3/W_4`). No conflation found among `T_trivial/T_pauli`, `A_trivial/
  A_pauli`, `OA±`, twisted, `K_4/D_4/Q_8`, `T1/T2`, `T_rect`, `W_3/W_4`.
  D8: `balanced_gram_scalars` for non-balanced `W_3/W_4` records `norm_sq/d`
  (e.g. `['2','2','2','2']` for `W_4` whose Gram is `diag(3,1)`); the separate
  `balanced` flag is correct.
* **Endpoint ledger and class-K values.** All declared pair rows intersect (no
  disjoint interval); `c>3` exactly so only `Y_3` (`R~=3`) lies below the
  cross-pair threshold among matched-ledger members, and no matched pair
  qualifies. Exact uniform averages of `log_2` cut ranks: twisted
  `18/7` (uniform-7), `10/3` (2|2), `2` (singletons); OA `20/7`, `4`, `2`.
  The cross-pair statement uses `c` conditionally on the Kleinberg premiss
  (D11 recommends adding the word "conditional").
* **Cycle graph scope.** `T_2(C_4)` profile `[4,4,16,4,4,4,4]` recomputed,
  confirming the tcsf scope exclusion.

---

## 3. Verdict ledger over the 72 committed target claims

Verdicts are independent manual audit judgments backed by the exact
recomputations and source checks; no target file is modified.

* **confirmed: 52**
* **qualified: 14** — `R17TCSFA-05`, `R17COHER-02`, `R17COHER-03`,
  `R17COHER-08`, `R17COHER-10`, `R17COHER-12`, `R17PAULI-03`, `R17PAULI-05`,
  `R17PAULI-09`, `R17PAULI-16`, `R17BALCON-02`, `R17BALCON-04`,
  `R17BALCON-05`, `R17BALCON-08`
* **open: 6** — the honest open-ledger claims `R17TCSF-09`, `R17TCSF-13`,
  `R17TCSFA-12`, `R17COHER-11`, `R17PAULI-18`, `R17BALCON-14`
* **refuted: 0**

No core Wave-9 target claim is refuted. Per-claim reasons are in
`results.json.verdict_ledger.verdicts`.

---

## 4. Discrepancy register D1-D12

| id | severity | finding | remediation |
|---|---|---|---|
| D1 | task-metadata | dispatch brief says 14/13/20 for tcsf/tcsf_audit/pauli; committed files have 13/12/19 (72 not 75). | correct dispatch metadata; no lane change. |
| D2 | wording-typo | `R17COHER-08` lists `3571/2>2500` (false: 1785.5<2500); actual code check is `3571*2>5000` (true), proving `3571/1000>5/2`. | replace with `3571*2>5000` or `3571>2500`. |
| D3 | scope-invariant | `R17COHER-02/10` "geometric rank=4" uses a non-standard 4-party singleton-slice-kernel definition; conciseness does not give standard geometric rank. It is not needed for upper bound 4 (flattening/quantum functionals give 4). | state definition explicitly or drop exact value. |
| D4 | notation-overload | `round17_oa_subrank` overloads `T(G_m)` (`(F_2^2)^n` in R17OASUB-02 vs `F_2^m` in R17OASUB-04), confirmed independently. | do not edit from audit; rename in future. |
| D5 | normalization | tcsf/balcon 10752 vs pauli 672 is exactly factor 16 from b-translation `b_1=0`; node counts 247537 vs 15470 (my call count 15472). | record factor 16 in both notes. |
| D6 | wording-scope | D-leg gauge (needs distinct c) vs party-0 gauge (needs distinct a); repeated-label pair (2,1,3)/(0,3,3) is not a matching; "invertible diagonal" needs extension on complement. | state leg and distinctness in each gauge claim. |
| D7 | witness-notation | `R17BALCON-04` r=6 witness is only unordered subsets; naive sorted zip is not a TCSF. Unique ordered matching recorded in this audit. | record ordered triples. |
| D8 | field-semantics | `balanced_gram_scalars` for non-balanced `W_3/W_4` is `norm_sq/d`, not a Gram scalar. | rename field or populate only when balanced. |
| D9 | source-qualification | Kleinberg v1 preprint only, PDF internal date "September 10, 2018"; abstract lower bound vs body `3\|m` padding; threshold unspecified; KSS author order discrepancy. | keep caveats wherever conditional endpoint is quoted. |
| D10 | index-convention | `H_1 H_3 P4 = 4T(G_1)` verified only with 0-indexed parties 1,3. | state 0-indexed convention. |
| D11 | conditional-attribution | `cross_pair_threshold` statement omits "conditional on Kleinberg"; Q~<=4 attribution to flattening/gauge (not Kleinberg) is consistent everywhere. | add "conditional". |
| D12 | cited-not-reproved | Q~(M_2)=4, Q(T_trivial)=2, d_B=3 gap, D4/Q8 LU, Q~(W_4), VZ26/STR88 theorems and master-table external endpoints are cited from committed data, not re-proved here. | preserve cited-only status. |

Qualifications Q1-Q12 and open risks R1-R8 are in `data/results.json`.

---

## 5. Cross-lane reconciliation

1. **10752 vs 672 r=6 solutions** — reconciled exactly (factor 16 from
   b-translation; 8 vs 2 at m=2; `16*672=10752`).
2. **`T(G_m)` overload** — confirmed in committed `round17_oa_subrank`
   (D4); tcsf/pauli resolve to `m=2n`, local dimension `4^n`.
3. **Source status/date oddity** — confirmed from primary PDF (D9).
4. **`Q~<=4` attribution** — consistent across lanes; it is the singleton
   flattening/gauge/quantum spectral-point bound (`CVZ Ex 1.4/Prop 1.6/Thm
   3.30/Cor 3.31`, `CVZ_GRAPH Prop 1.1.20`), not Kleinberg.
5. **Monomial vs coherent upper-bound transfer** — consistent: `Q_M~` does
   not upper-bound `Q~`; only the lower bound transfers; upper bound 4 is
   independent.
6. **Pauli gauge wording** — two valid gauges with different hypotheses (D6);
   both work on matching boxes.
7. **Exact decimal vs rational evidence** — no floats in target
   `results.json`; exact brackets verified; decimals `3.571652...`, `1.8899`
   are truncated illustrations only.
8. **Coherent single-copy values** — `Q(OA)=3` and `Q(T(G_1))=1` verified
   exactly via rank-rigidity/profile mismatch; post-audit remediation uses the
   committed `R17K4-08` value `Q(T_trivial)=2` (imported, not re-proved here)
   and leaves `Q(T_pauli) in {2,3}` open (`<3>_4` for T_pauli).

---

## 6. Open ledger and residual risks (preserved)

Exact coherent `Q~(T_trivial),Q~(T_pauli)` in `[2^{2H_2(1/3)},4]` and whether
they differ; whether coherent maps beat the monomial rate; exotic universal
spectral points; `omega>2`, `R~(U_3)>3`, `R~(T1_m)>4*2^m`, GP1-GP7 price
criteria; unrefereed preprints and unfetched STR88/STR91; cited-only values
(D12); finite bounded searches never promote to asymptotic theorems.

No priority over Kleinberg, KSS, BCCGNU, Pebody, Strassen, CVZ, VZ26 or the
committed Round-17 lanes is claimed.


---

## 7. Post-audit remediation record (historical verdict ledger retained)

After this audit's verdict ledger was committed, the target lanes applied the
actionable findings without deleting historical qualifications/refutations:

- `R17COHER-08` arithmetic typo `3571/2>2500` replaced by `3571*2>5000` (D2).
- `R17COHER-02/10` non-standard 4-party "geometric rank=4" subclaim
  qualified/dropped; certified flattening/cut-rank bounds retained (D3).
- `R17COHER-05/notes/sections` updated so `Q(T_trivial)=2` is imported from
  committed `R17K4-08`; `Q(T_pauli) in {2,3}` remains open.
- `R17PAULI-03` and `R17TCSFA-05` state the party-0 vs D-leg gauge hypotheses
  explicitly (D6); `R17PAULI-09` records the factor-16 translation count
  normalization and node-count convention (D5).
- `R17BALCON-04/notes` record the ordered r=6 triples (D7); `R17BALCON-05`
  carries the Kleinberg padding/threshold caveat (D9); `R17BALCON-08` records
  0-indexed parties 1,3 (D10); `R17BALCON-12` and the cross-pair threshold
  string are marked conditional on the external Kleinberg theorem (D11);
  `R17BALCON-02/notes` add the `balanced_gram_scalars=norm_sq/d` field
  semantics note (D8).
- The historical 52 confirmed / 14 qualified / 6 open / 0 refuted verdict
  ledger and D1-D12 registers are preserved unchanged in `data/results.json`.
