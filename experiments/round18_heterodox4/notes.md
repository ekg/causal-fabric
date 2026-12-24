# Round-18 wave-4 lane `round18_heterodox4` — independent heterodox audit of post-rejection remediation and theorem robustness

Owner `round18-heterodox4` · prefix `R18HET4-` · round 18 · directory
`experiments/round18_heterodox4/` · runner
`python3 -m experiments.round18_heterodox4.run_all` · tests
`python3 -m pytest -q tests/test_round18_heterodox4.py` · audited base/head
`d34c40d`.

This lane is the continuing standing independent heterodox auditor for goal
`my0rmxio-n1hkoc`.  It owns only `experiments/round18_heterodox4/**` and
`tests/test_round18_heterodox4.py`.  Committed sibling lanes and root
documents are read only as text/JSON/TSV (never imported, executed or edited);
62 target artifacts are SHA-256 pinned in `manifest.json`.  All arithmetic is
exact: Python `int`, `fractions.Fraction`, GF(2) bit-mask cyclic polynomials,
exact GF(4) tables, exact integer Gram matrices and exact rational
RREF/charpolys.  No floats, RNG, wall clock, third-party library or
sibling-lane import is used.  Bounded computations certify finite facts only.

---

## 0. Short verdict

The rejection remediation at `d34c40d` is **artifact-synchronized but not
semantically complete**.  All 27 round18 lane manifests match their current
files (`results_sha256`, `results_bytes`, owned source hashes), and the
central rejected claims were corrected in `claims.tsv`, root `claims.tsv`,
results statement fields and manifests where checked.  However this lane
found residual stale text/subclaims and one stale results theorem statement:

1. **`ca_bridge` residual overclaims.**  `data/results.json`
   `theorem_statements.R18CAB-04.statement` still asserts
   `V*X_A >= 4N vs N^2(N/2-1)` **without** the full-window restriction now
   present in `claims.tsv` and results `R18CAB-03`.  The sparse class-K
   presentation `N=8`, `Q=P_150^{-1}` mask `109`, `O={0,+-2,+-3}`, `m=4`
   gives `X_A=20` (formula `24`), `V*X_A=160 < 192 = N^2(N/2-1)`.  The
   notes body further retains the unqualified `X_A` formula, the refuted
   reversible-linear zero-gap prose (sec.0 item 7 and sec.7.3), and six
   wrong semigroup max-word-length entries (`N=2,3,4,6,9,12`).
2. **`geometry_monotones` notes and claim 06 stale.**  Results are corrected
   (`OA_plus/OA_minus` slice span/algebra `16`, centre `1`, word spans
   `[16,16,16]`, generation degree `1`; profile `[4,16,16,4,16,4,4]`, PT
   rank `16` both).  Yet `notes.md` still contains six stale OA passages
   (`dim L=4`, five-tensor isospectral group, PT rank `10`, `C^4` type,
   `dim A=4` at identity, `OA_minus` word span `[4,10,16]`), and
   `claims.tsv`/root `R18GEOM-06` still say `OA_minus m*=3` while
   `R18GEOM-02` and results give `m*=1`.
3. **`moment_spectral` D_2 notation wrong in text.**  `R18MOM-02`
   `claims.tsv`, `notes.md` line 132 and root `claims.tsv` write
   `D_2 = (diag(1,sqrt2))^{x3} GHZ_3` with profile `{1/3,2/3}`.  That
   all-legs-filtered state has squared weights `1:8` (`{1/9,8/9}`); the
   correct `D_2=|000>+sqrt(2)|111>` has squared weights `1:2` and is the
   label in `results.json`.
4. **`ca_spacetime` notes residual slip.**  Results/claims/root/manifest carry
   the identity `Omega_min(T_1)=0` and `n>=5` caveats, but `notes.md` line
   272 still says at `rho=0,tau=0` "both sides 0" (whereas
   `n(2*0+1)=n`), and the Part A / `(v)` displays remain unqualified.
5. **`coherent_construction` Theorem 1/2 is honestly open.**  `results.json`,
   notes, claims and manifest all say the forward reduction lemma is refuted
   and Theorem 2 `Q(T_omega)<=N/2` is OPEN; brackets are `[6,16]`/`[6,12]`
   and no `2^{2n-1}` bound is promoted.  Only legacy labels remain (check
   name `coherent_N8_certificate_Q_equals_4`, threshold key
   `theorem_bound_2pow2n_1`) with explicit conditional/not-promoted detail.
6. **`operator_matroids` and `geometry_compression` fixes are consistent.**
   GF(4) OA dim_W `16` and the `A_triv/A_pauli` balance correction propagate
   cleanly through core/results/claims/notes.
7. **Promoted theorems survive independent robustness checks.**
   `Q(T_pauli)=2` (contraction/Pauli route), `Q(M_2)=2` (two-cover proof plus
   box and 81-tuple slice block identity), and the operator/matroids
   `T_sk/S_prime` matched-spectrum `maxrank` separation (`2` vs `3`) all
   reproduce exactly; no proof gap or counterexample was found.  `Q(M_2)=2`
   novelty is refuted by CLVW20 v3 Proposition 15 (n=2); KMZ20 gives only
   border subrank `3` over algebraically closed fields.
8. **Theorem 2 is open and endangered at N=16.**  The quadratic bound gives
   `Q(T_pauli^{x2}) <= Q(M_4) <= 9 > 8 = N/2`, while the proved lower bound
   is `6`; similarly at N=64 `35 > 32` vs lower `12`.  Upper bounds above
   `N/2` do not refute Theorem 2, but an explicit `<9>_4 <= T_pauli^{x2}`
   would.

---

## 0.1 Post-audit coordinator remediation update

After this audit (base `d34c40d`), the coordinator fixed all residual stale
items listed below in the target lanes: `ca_bridge` R18CAB-04 full-window
caveat/notes/permutation-shift reversible scope/semigroup table, corrected
`geometry_monotones` OA notes and claim06 (`m*=1` for OA_minus),
`ca_spacetime` identity displays (`Omega=0<n`), and `moment_spectral`
`D_2=(diag(1,2^{1/6}))^{x3}GHZ_3=|000>+sqrt(2)|111>` notation.  The historical
audit findings remain in Section 0 below and in claims `R18HET4-03/14/16`;
the runner's current read-only report (`C04_post_audit_residual_remediation_confirmed`)
verifies all residual flags are now false and corrected caveats/values are
present.  At the audit snapshot, the findings were real and load-bearing; no
historical verdict is erased.

## 1. Scope, provenance and exact arithmetic

Targets audited read-only (hashed in `manifest.json`): `ROUND18_BRIEF.md`,
root `claims.tsv`, `report_round18.md`, `manuscript_round18.md`, prior
heterodox lanes `round18_heterodox{,2,3}`, wave audits
`round18_wave{1,2,3}_audit`, `round18_coherent_audit`,
`round18_coherent_construction`, `round18_geometry_monotones` (post-fix),
`round18_ca_bridge_audit`, `round18_ca_nonlinear`, `round18_ca_spacetime`,
`round18_ca_bridge`, `round18_operator_matroids`, `round18_moment_spectral`,
`round18_spectral_frontier`, `round18_coherent_algebra`,
`round18_mm_audit`, `round18_geometry_compression`.

Startup web activity (before lane edits): `web_search` response id
`my0y2tonkpd0if` (three queries); `fetch_content` response ids
`my0y2tocfx5qvh` (CLVW20 arXiv abstract), `my0y2ulsmjtkcz` (KMZ20 ar5iv
HTML), `my0y2yi9mieccx` (CLVW20 arXiv HTML v3), `my0y32d6njdtwp` (CVZ17
arXiv HTML).  Exact URLs, versions, DOIs, theorem labels and normalized quote
SHA-256 are in `results.json.primary_sources`.

Verified directly from fetched pages:

* **CLVW20** Christandl-Lucia-Vrana-Werner, SciPost Phys. 9, 042 (2020),
  DOI `10.21468/SciPostPhys.9.3.042`, arXiv:1809.08185v3 (3 Sep 2020),
  Proposition 15: `MaMu_n(3)` does not restrict to `GHZ_{n^2-n+1}(3)`.  At
  `n=2`, `MaMu_2(3)=M_2` and `n^2-n+1=3`, so `Q(M_2)<=2`.  Caveat: the
  `Setting n=2 ... 2 2 2 not >= 3` sentence quoted by `round18_mm_audit` was
  from a v2 PDF; the fetched v3 HTML has the equivalent Proposition 15
  statement, which is what this lane uses.
* **KMZ20** Kopparty-Moshkovitz-Zuiddam, Discrete Analysis 2023:1 (27 Apr
  2023), DOI `10.19086/da.73322`, arXiv:2002.09472v3: Theorem 1
  `Q<=GR<=SR`, Theorem 2 `Qbar<=GR`, Theorem 3/6.1
  `Qbar(<e,h,l>)=GR(<e,h,l>)=eh-floor((e+h-l)^2/4)` when `e+h>=l`; in
  particular `Q(<m,m,m>) <= Qbar = GR = ceil(3m^2/4)`.  Geometric rank is
  defined over an algebraically closed field; over Q only
  `2<=Qbar_Q(M_2)<=3` follows.
* **CVZ17** Christandl-Vrana-Zuiddam, JAMS 36(1) (2023) 31-79, DOI
  `10.1090/jams/996`, arXiv:1709.07851v3: Theorem 1.1 spectral theorem,
  Example 1.4 gauge points `zeta_(i)(f)=dim V_i`, Proposition 1.6
  `Q~=min xi`, `R~=max xi`, Theorem 3.30/Corollary 3.31 quantum
  functionals, and `E_theta(t)` equalling the entanglement-polytope
  optimisation over `Delta_t`.
* Carried/unfetched (flagged): HSMR2019, Strassen 1987/1988/1991, Landsberg
  JAMS 2006, and 2025/2026 preprints `arXiv:2503.22633v1`,
  `arXiv:2611.34664v1`, `arXiv:2604.18283v2`, Hexagon `2612.04515v1`.
  No priority is claimed.

---

## 2. Post-rejection remediation consistency audit

`manifest_integrity_report()` checks all 27 round18 lanes:
`results_sha256`/`results_bytes` and every `source_sha256` (or
`owned_source_sha256`) entry match current files (0 failures).

`remediation_consistency_report()` reads claims/notes/results/manifest as
text/JSON and records:

* **Coherent construction** (`R18CCOH-03/04`, `R18CAB` etc): results
  `finite_bound_theorem.status = "OPEN/refuted-proof (post-audit
  remediation)"`, `Q_upper_formula = "NOT PROMOTED (conditional only on open
  Theorem 2)"`, brackets `[6,16]`/`[6,12]`, reduction statement forward
  `OPEN`, manifest notes `OPEN`, claims `R18CCOH-04` open/conjectural.  Only
  stale labels: old check name and threshold-table key; detail/statement
  explicitly conditional.
* **CA nonlinear**: `R18CAN-02/07` claims/root/results/notes all carry the
  non-identity/tau>=1 caveat and identity `Omega=0<n`.
* **CA spacetime**: results/claims/root/manifest carry identity
  `Omega_min(T_1)=0` and `n>=5` distinctness; notes residual slip at line
  272 and unqualified displays.
* **CA bridge**: results `R18CAB-08.status = "refuted"`, R18CAB-03 statement
  carries sparse caveat; claims/root R18CAB-04 carry `full-window`; **but**
  results R18CAB-04 statement does not, and notes sec.0/4/5/7.3 remain stale.
* **Geometry monotones**: results/claims 02/03/10 corrected; notes body and
  claim06/root06 stale.
* **Operator matroids**: core GF(4) table corrected, results `dim_W=16`,
  claims/notes correction paragraph consistent.
* **Moment spectral**: results D2 label correct; claims/notes/root notation
  wrong.
* **Geometry compression**: `A_triv/A_pauli` both balanced consistent in
  claims/results/notes.
* **Root claims**: all 152 lane ids present; 10 status-taxonomy differences
  (moment conditional statuses collapsed to `proved`, `open`->`conjectural`
  in GEOM/OPMAT/CALG) — informational but potentially hides conditionality.

---

## 3. GF(4) OA tensors (independent exact recomputation)

Encoding `i = lowbit + highbit*omega`, `omega^2=omega+1`:
`gf4_true_mul = [[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]]`.

| tensor | canonical profile masks (1,3,5,7,9,11,13) | all flat | PT rank leg0 | slice dim L / dim A / centre | word spans | m* |
|---|---|---|---|---|---|---|
| `T_trivial` | `[4,4,16,4,16,4,4]` | yes | 4 | `4/4/4` | `[4,4,4]` | 1 |
| `T_pauli` | `[4,4,16,4,16,4,4]` | yes | 16 | `4/16/1` | `[4,16,16]` | 2 |
| `OA_plus` | `[4,16,16,4,16,4,4]` | yes | 16 | `16/16/1` | `[16,16,16]` | 1 |
| `OA_minus` | `[4,16,16,4,16,4,4]` | yes | 16 | `16/16/1` | `[16,16,16]` | 1 |

Both OA conventions (`i+omega j` and `omega i+j`) give the same profile/PT.
The historical buggy table `[[0,0,0,0],[0,3,1,2],[0,1,2,3],[0,2,3,1]]` is
not a field (`1*1=3`, `2*2=2`), gives `buggy_OA_plus == T_trivial`,
profile `[4,4,16,4,16,4,4]`, and PT ranks `4` and `10`.  Results in
`geometry_monotones` and `operator_matroids` match the true values; notes body
and claim06/root06 do not.

---

## 4. Coherent construction Theorem 1/2 and quadratic bound

Exact counterexample to the forward theorem-1 proof lemma: `T1=E11`,
`T2=E22`, `T3=E11`, `u1=E11+E12`, `u2=E22`, `u3=-E12` gives
`sum_c T_c (x) u_c = E11(x)E11 + E22(x)E22`, `dim span{u_c}=3>2=dim D_2`,
and `u1` non-diagonal.  Thus the forward reduction is not established; the
converse and both n=2 boxes remain valid.

Thresholds `r_n = min{r:16^n r^3>729^n}` are `4,13,46,163,582,2076,7415,26483`
(minimality checked both sides).  Quadratic bound integer refinement
`min_j floor(r[j(j+1)+(r+1-j)(r-j)]/(r+1)) = r(r+1)/2 - 1` for even `r`
gives Pauli upper bounds `2,9,35,135,527,2079,8255,32895` for n=1..8,
obstructing targets at n<=5 and leaving margin `2079-2076=3` at n=6.
n=2 boxes: both tensors select exactly 6 terms
`(0,0,0,0),(1,6,7,7),(2,9,11,11),(4,14,10,10),(8,13,5,5),(15,12,3,3)` with
trivial coefficients all `+1` and Pauli `[1,1,-1,1,-1,-1]`; each leg
projection is bijective and all coefficients nonzero, giving `<6>_4` after
local rescaling.  Theorem 2 is open; at N=16 quadratic upper `9 > 8 = N/2`
with lower `6`; at N=64 upper `35 > 32` with lower `12`.  Only a lower
witness `>N/2` would refute.

---

## 5. `Q(T_pauli)=2` and `Q(M_2)=2` robustness

Independent exact checks:

* Pauli matrices `I,Z,X,ZX`: all 16 products `P_aP_b=omega(a,b)P_{a^b}`,
  all 64 trace identities, basis rank 4.
* Contraction on leg 3 by all-ones gives virtual a `S_trivial` / `S_pauli`.
* Profiles `[4,4,16,4,16,4,4]` (ranks, flat, trace 16); support 16 and max
  flattening rank 16 imply exact rank = border rank = 16.
* Box `<2>_4 <= T_trivial,T_pauli` terms `(0,0,0,0),(1,2,3,3)`, coefficients
  `+1`; box `<2>_3 <= M_2` terms `(0,0,0),(1,3,2)`.
* `M_2` slice block rank formula `rank S(c)=2 rank([[c0,c2],[c1,c3]])` on all
  81 tuples `{-1,0,1}^4`, nonzero ranks `{0,2,4}`; no rank-1 slice.
* Two-cover proof re-read (mm_connection Theorem 3): exact intersection
  dims `dim Q(u)cap Q(v)=2` if dependent else 0, same for
  `K(v)=C^2 tensor v^perp`; rank arithmetic `3+3-4=2`, branch `1+1<=3`,
  pigeonhole `2<3`.  No gap or characteristic/algebraic-closure assumption
  found.  This is a reading + exact finite certificate, not formalization.
* Prior art: CLVW20 v3 Proposition 15 at `n=2` gives `Q(M_2)<=2`; novelty of
  `Q(M_2)=2` is refuted.  KMZ20 only gives `Qbar(M_2)=GR(M_2)=3` over C.

---

## 6. Operator/matroids promoted theorem

`T_sk` (skew 3x3 slice basis) and `S_prime` (`N1=E11+E22`,
`N2=E12+E33`, `N3=E23+E31`) have identical full Gram charpolys on all 7
labelled masks: masks 1,2,4: `L^3-6L^2+12L-8`; masks 3,5,6:
`L^9-6L^8+12L^7-8L^6`; mask 7: `L^27-6L^26`.  All cuts flat, trace/norm^2
6, singleton ranks 3; full Gram matrices differ on pair cuts.  `maxrank` is
2 for `T_sk` (all 27 grid combinations skew det 0; `A1` rank 2) and 3 for
`S_prime` (witness `-(N1+N2+N3)` det `-2`).  `ncrank=3` both (explicit d=2
blow-up of `W_sk` rank 6; ambient upper 3).  Singleton ranks 3=local dimension
force invertible local maps for any restriction; `maxrank` GL-invariance gives
restriction-incomparability.  `maxrank`/`ncrank` fail multiplicativity:
`W_row`, `W_col` maxrank 1 each, tensor space maxrank 2 with witness
coeffs `(1,1,1,-1)` rank 2 and 2x2 block minor det `-2`.  Monotone but not
multiplicative, hence not a spectral point/price.

---

## 7. Cellular spacetime: inverse, layout, sparse offsets, semigroup

* All 38 `n in [4,60]`, `3` not dividing `n`: `P_nQ_n=1`, inverse support
  `{e mod 3 in {0,n mod 3}}` size `2k+1`, `rho(P_n)=1`,
  `rho(Q_n)=floor((n-1)/2)`, symmetric; `P_4=Q_4`, `P_n!=Q_n` iff `n>=5`.
* `n=5` conjugacy: `Pi(i)=2i mod 5` gives `Pi P_5 Pi^{-1}=Q_5` exactly
  (support mapped and 5x5 matrix conjugation); both layout-min radii 1.
* Unit decimation `m=k` (`n=3k+1`) or `k+1` (`n=3k+2`) maps `supp(Q_n)` to
  the radius `k=floor((n-1)/3)` ball for all 38 n and n=64; `gcd(m,n)=1`;
  layout-min radii `1` vs `k`.  N=8,16,32,64 shared gaps `[1,0,1,0]`,
  separate-optimum gaps `[1,4,9,20]`.
* Sparse offsets refute unqualified `X_A`: N=8 `P=S^{-1}`, `O={-1}`,
  `m=1`: `X_A=2` (formula 4), `V*X_A=16<32`; N=8 `Q=P150^{-1}` mask 109,
  `O={0,+-2,+-3}`, `m=4`: `X_A=20` (formula 24), `V*X_A=160<192`; full
  window gives 24.  This directly refutes results `R18CAB-04` unqualified
  statement.
* Identity `P=1`: empty `tau=0` presentation `Omega=0<n=5(2*0+1)`.
* Semigroup BFS `N=2..13`: sizes and unreachable units match notes/audit;
  reversal/inversion closed; 0 mixed duality pairs; max word lengths
  recomputed `2,2,3,4,4,9,7,11,10,35,9,26` vs notes
  `1,1,1,4,5,9,7,7,10,35,7,26`, mismatching at `N=2,3,4,6,9,12`.

---

## 8. Moment notation and remediation verdicts

`D_2=|000>+sqrt(2)|111>` has squared weights `1:2` -> profile `(2/3,1/3)`
(correct in `results.json`).  `(diag(1,sqrt(2)))^{x3} GHZ_3` has squared
weights `1:8` -> `(1/9,8/9)`; hence `R18MOM-02` claims/notes/root text is
wrong.  `geometry_compression` balance correction is consistent.

---

## 9. Hidden assumptions and conflations

* H1 manifests synchronized != claims/notes/results semantically consistent.
* H2 refuted status in claims not propagated to notes/results/root.
* H3 GF(4) fix not fully propagated to geometry notes/claim06.
* H4 quadratic upper `>N/2` does not refute Theorem 2; only lower witness does.
* H5 `Q(M_2)=2` known from CLVW20; proof independent, priority refuted.
* H6 quadratic bound generic-basis lemma unformalized/unrefereed source.
* H7 sparse offsets allowed in Model K; X_A formula class-W only.
* H8 layout/ring-generator dependence of CA radii.
* H9 monotone `maxrank/ncrank` not spectral points (fail multiplicativity).
* H10 finite certificates only.
* C1 artifact vs semantic remediation; C2 hash vs text consistency; C3 upper
  vs refutation; C4 proof vs novelty; C5 class-W vs class-K/U; C6 shift
  reversible subclass vs all invertible circulants; C7 LU vs GL vs monotone;
  C8 monotone vs multiplicative spectral point.

---

## 10. Redirected questions

* Q1 regenerate notes/results/root text mechanically from claims and add a
  CI consistency check (refuted/open markers vs claims).
* Q2 decide `Q(T_pauli^{x2}) in [6,9]` against `N/2=8`: construct `<9>_4` to
  refute Theorem 2 or repair the forward reduction lemma.
* Q3 exact `Q(M_m)` for `m>=3`: quadratic upper `<=6,<=9` vs CLVW20
  `m^2-m`; matching lower witnesses.
* Q4 read-set-sparsity penalty or explicit class-W restriction for `X_A`/
  `V*X_A`, plus layout-invariant operational cost.
* Q5 asymptotic rate of `maxrank/ncrank`; 4-party matched separations.
* Q6 promote 3-party rank/maxrank gaps to 4-party monotones or show
  `Q~=R~=16` blocks them.
* Q7 self-contained `p4 notin Delta(M_2)` / `Delta_4-M_2` strictness, away
  from unrefereed 2503.22633v1.
* Q8 complete Theorem 2 for all even N; N=16 is the sharpest test.

---

## 11. Verdict ledger and discrepancies

34 verdicts (`confirmed` 19, `confirmed_with_qualification` 5,
`refuted` 8, `confirmed_with_reframing` 1, `open` 1; computed in
`results.json.verdict_counts`): refuted entries are stale/subclaim items
(R18GEOM-06 m*=3, geometry notes OA passages, results R18CAB-04 V*X_A,
ca_bridge notes zero-gap and max-word-length, ca_spacetime notes slip,
R18MOM-02 D2 notation) plus the novelty claim for `Q(M_2)=2`.  No promoted
mathematical theorem is refuted.  Ten discrepancies D01-D10 recorded.  Root
claims have all 152 ids, 10 status taxonomy differences.

---

## 12. Reproducibility, owned files, residual risks

```
python3 -m experiments.round18_heterodox4.run_all
python3 -m pytest -q tests/test_round18_heterodox4.py
```

Runner writes deterministic canonical `data/results.json` (sorted keys,
indent 2, trailing newline, no floats/Fractions) and `manifest.json` (SHA-256
and bytes of results, 7 owned sources including this notes file and test, 62
audited target hashes).  12 checks, 0 failures.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test
`tests/test_round18_heterodox4.py`.

Residual risks: no target edit; residual stale text must be reconciled by
coordinator; Theorem 2 open with N=16 tension; quadratic generic-basis lemma
unformalized; unrefereed/carried sources as in Sec.1; finite caps only; CA
model restricted to 1D additive ring CA under cyclic-generator relabeling;
open problems (`omega>2`, exact `Q~` in `[c,4]`, exact `Q(M_m)` m>=5,
`R~(U_3)>3`, exotic spectral points, range-free causal separation) remain
open.  No priority or completed-theory claim is made.
