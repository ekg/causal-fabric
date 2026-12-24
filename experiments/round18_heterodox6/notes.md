# Round-18 Wave-9 lane `round18_heterodox6` — independent heterodox audit after wave-7/8/reconciliation fixes

Owner `round18-heterodox6` · prefix `R18HET6-` · round 18 · active goal
`my0rmxio-n1hkoc` · directory `experiments/round18_heterodox6/` · runner
`python3 -m experiments.round18_heterodox6.run_all` · tests
`python3 -m pytest -q tests/test_round18_heterodox6.py` · audited base/head
`1c9c316`.

This lane owns only `experiments/round18_heterodox6/**` and
`tests/test_round18_heterodox6.py`.  All 48 committed other `round18_*` lanes
and root documents are read only as text / JSON / TSV (never imported,
executed or edited).  All arithmetic is exact: Python `int`,
`fractions.Fraction`, exact rational ranks, exact symbolic polynomials over
`Q`, GF(2) cyclic-polynomial bit masks, and bounded exact finite grids.  No
float literal, RNG, wall clock, third-party library or sibling-lane import is
used.  Bounded computations certify finite facts only.

Startup primary-literature verification executed before lane files were
written: `web_search` response `my0ztw1rtejfkf`; `fetch_content` responses
`my0ztpzu6xnwns` (WZ25 author PDF), `my0ztymmpjmgrx` (arXiv:2404.16349v3),
`my0zw8o8maps44` (arXiv:2503.22633v1), `my0zw8ka61lp7m`
(arXiv:2307.07970v2).  Exact URLs, versions and theorem labels are in
`sections.py` and `data/results.json`.

---

## 0. Short verdict

The post-fix mathematical content of the audited targets survives independent
exact recomputation.  **No promoted mathematical theorem of the audited
wave-4..7 targets is refuted by this audit.**  The audit confirms:

* the balanced 1-uniform rigidity refutation (GHZ_3/GHZ_4 exact nonunitary
  invertible stabilizers), the PT-rank LU-only filter witness `4 -> 16`, and
  the slice-space determinant GL replacement (d=4 symbolic factorizations,
  11-pair pattern ledger);
* target 13/46 supersession in root/lane claims and in the manuscript/report,
  with exact target/crossing tables;
* the `round18_spectral_exotic2` mixed-radix `kron_tensor` fix (`K1=12`,
  `W3 (x) Tx` profile `[2,4,4]`, `phi_K(W3^(x)2)=4=2*2`; old `3!=4` witness
  invalid), with claims/results/tests/manifest consistent (notes body still
  carries the pre-fix sentence plus an appended correction);
* the `round18_ca_analytic` intrinsic non-subadditivity witnesses and
  layout-wise subadditivity;
* the CA intrinsic cost scope (per-tensor `Aff(Z_n)` minima, shared-layout
  no-go, `S_n`-robust `Lambda`, no `B(T)` bridge, honest ties);
* the group-algebra asymptotic conditions `Q~=d` exact and
  `R~=sum_i n_i^omega` conditional on the cited WZ25/Strassen direct-sum
  theorem, with the reverse criterion equivalent to `omega=2` or all blocks
  of size 1 (and `omega>2` separation open);
* the manuscript's reference/DOI/proof-block fixes (5.2/5.3 now have proof
  blocks; reference 25 includes Christandl; 28 references, 21 unique DOI
  mentions).

The audit also registers 18 discrepancies `D01-D18` (1 high, 4 medium, 10 low,
3 informational), notably:

1. **High — `R18CAA-10` root status inversion.** `tools/build_claims.py`
   `canonical_status` maps any raw status containing `refuted` to `refuted`;
   lane raw status is `proved (refuted subadditivity)` and the claim proves
   Theorem R18CAA-07.  The root status is a mislabel, not a refutation of the
   theorem.
2. **Medium — live manifest self-hash mismatches.** `round18_spectral_moment3`
   `owned_source_sha256.claims.tsv` and `round18_spectral_frontier`
   `cited_text_sha256` for `round18_heterodox/notes.md` do not match the
   current committed files; 51 `audited_target_sha256` entries across 6 audit
   lanes are stale snapshots (expected post-remediation drift).
3. **Medium — balanced-rigidity residue in results/sections/body notes.**
   `round18_algebraic_asymptotic` results/sections still set
   `non_gl_and_single_copy_incomparable_by_balanced_rigidity = true` and its
   results/notes body still argue the refuted lemma, while `claims.tsv` and
   an appended notes correction withdraw it.  Similar body-text residue exists
   in `algebraic_sep`, `moment_asymptotic`, `moment_spectral`,
   `gauge_reformulation`, `heterodox`, `heterodox2`, `spectral_monotones2`,
   `wave2_audit`, `coherent_obstruction` notes.
4. **Medium — residual stale claim row.** `R18COHAUD-09` still states
   `Q(T_trivial^{x2}) in [6,16]` with target 13 open without a supersession
   marker; `R18CN6-04` proved target 13 impossible (`<=11`).  `R18HET5-04`
   describes `R18CN2E-08`/`R18CTN2-07` as still stale, while both now carry
   supersession markers (heterodox5 D05/D06 resolved).
5. **Low — docs counts and audit-table rows.** `GOAL_SPEC.md` G14,
   `STATUS.md` Round-18 initial snapshot, `README.md` Round-18 snapshot and
   `report_round18.md` section 4 still say 27 lanes / 4,397 claims /
   387 Round-18 / 3,491 tests / 282 files / 174 hashes, while the committed
   tree has 48 lanes, 4,684 claims (674 Round-18: 471/139/44/20), 303 test
   files (48 Round-18), 48 results hashes and 314 verify-style hash entries.
   Appendix B.5 and report section 2 say `round18_manuscript_audit` is 17/17
   pass while its committed `results.json` says `all_checks_passed=false`
   with 3 failed checks; the report's `round18_heterodox2` verdict counts also
   mismatch its committed results.
6. **Low — manuscript residue.** Section 7 references a non-existent
   `source_novelty2`; Appendix A covers 21/48 lanes and Appendix B 18/48;
   four numbered statements (Theorems 4.3, 4.4, 4.5, 5.4) lack an explicit
   `*Proof.* ... QED` block; Theorem 5.4's parenthetical
   `(i.e. A_{G,alpha} is GL-equivalent to <d>_3)` is valid only for the
   all-blocks-size-1 branch (at `omega=2` the equivalence is asymptotic only).
7. **Low — primary-source metadata.** Reference 12 records
   `omega <= 2.371552` (arXiv:2307.07970v2/SODA 2024); WZ25 (Aug 2025) quotes
   `omega < 2.371339`; the fetched arXiv:2404.16349v3 (19 Aug 2026) states
   `omega < 2.371177` improved from `2.371552`, and the manuscript does not
   cite it as an omega-bound source.
8. **Failing committed audit artifacts.** `round18_manuscript_audit`
   (3 failed checks) and `round18_reconciliation_audit`
   (`claims_ledger_integrity` failed after later claims counts) have
   `all_checks_passed=false`; existing tests for `heterodox5` (2 failures)
   and `reconciliation_audit` (5 failures) fail at current head because they
   assert earlier snapshot counts/hashes.

No target file was edited; all findings and recommendations are recorded here
and in `data/results.json`.

---

## 1. Manifest / root integrity and exact counts (`C03`, `C12`, `C13`)

At base `1c9c316` (excluding this lane):

* 48 `round18_*` lane directories; 48/48 manifests have matching
  `results_sha256`/`results_bytes` and `claim_count` equal claims.tsv rows;
  all 48 are registered in `tools/build_claims.py` and `tools/reproduce.sh`.
* root `claims.tsv`: 4,684 rows; 674 Round-18 rows with status vector
  471 proved, 139 independently reproduced, 44 conjectural, 20 refuted;
  0 duplicate ids; all 674 lane rows map to root ids (prefix map parsed from
  `tools/build_claims.py` as text) with zero canonical-status diffs.
* 303 `tests/test_*.py` files (48 Round-18) excluding this lane.
* manifest hash groups: 466 `audited_target_sha256`, 266 `source_sha256`,
  77 `owned_source_sha256`, 12 `primary_source_quote_sha256`,
  7 `cited_text_sha256`, 6 `read_only_provenance_sha256`; 769 path-hash
  entries match; 53 mismatch = 51 audited-target snapshot drifts + 2 live
  self-hash mismatches.  `verify_round18`-style count is 314 (48 results +
  266 source/owned-style checked entries).
* root doc hashes are recorded in the lane manifest; root docs exist.

## 2. Balanced-rigidity refutation and determinant replacement (`C04`, `C05`)

**GHZ counterexample.** For `n=3,4`, `GHZ_n=sum_{k in {0,1}}|k...k>` has
unnormalised singleton Gram diag(1,1) at every party (balanced).  Local maps
`diag(1,2)` on party 0 and `diag(1,1/2)` on party 1 (identity elsewhere) are
invertible (determinants 2, 1/2, 1) and fix the tensor exactly.  Party-0
Gram is diag(1,4), so the map is non-unitary.  This refutes the sibling
balanced 1-uniform rigidity inference; `R18AR-04` is root status `refuted`.

**PT rank is LU-only.** Exact rational partial transpose of `rho_01`:
`T_C4_trivial` and `T_F2_2_trivial` rank 4, `T_F2_2_pauli` rank 16; the
invertible spectator filter `diag(1,2,1,1)` on party 2 (det 2) changes
`T_F2_2_trivial` PT rank 4 -> 16.  PT differences therefore prove non-LU
only, not non-GL.

**Determinant replacement.** Slice matrices `M_c[a][b]=alpha(a,b)` on
`a*b=c` are all full rank (4/4) for C4 trivial, F2^2 trivial and F2^2
Pauli.  Exact symbolic determinant expansion over Q (24-term permutation
sum) gives:

| record | monomials | exact relation |
|---|---:|---|
| `T_C4_trivial` | 10 | `D_T = -prod_phi` 4 linear character forms |
| `T_F2_2_trivial` | 11 | `D_T = prod_phi` 4 linear character forms |
| `T_F2_2_pauli` | 10 | `D_T = -q^2`, `q=lambda0^2-lambda1^2-lambda2^2+lambda3^2` |

`q` has symmetric coefficient matrix rank 4, hence is an irreducible
quadratic over C.  Under left-right slice transformation `M -> A M B^T`
(test `det A=det B=2`) the determinant scales by `det(A)det(B)` exactly.
The 12-record declared ledger yields 13 within-order pairs, 11 with differing
determinant patterns and 2 equal-pattern pairs (C4 trivial vs F2^2 trivial;
D4 vs Q8).  `R18AR-05/06/07/08` are root `proved`.

Residual gap: d=8/16 factor-pattern classes and nonabelian cocycle block
formula were read from committed R18AR-06/07 certificates rather than rebuilt.

## 3. Target 13/46 supersession (`C06`)

Exact independent tables:

```
n:        1   2   3    4    5    6     7     8
target_n: 4  13  46  163  582  2076  7415  26483
r_max:    3  11  45  181  724  2896 11585  46341
```

Each target is the exact least `r` with `16^n r^3 > 729^n` (both boundary
sides checked); each `r_max` satisfies `2r^2-r <= 16^{2n} < 2(r+1)^2-(r+1)`.
Obstructions: `2*11^2-11=231 <= 256 < 276`, `2*45^2-45=4005 <= 4096 < 4186`.
Trivial targets n=1..3 and Pauli targets n=1..5 are obstructed; trivial n=4..8
and Pauli n=6..8 remain open.  Root claims `R18CN2E-08`, `R18CTN2-07`,
`R18CN2E-03`, `R18CN2E-09` all carry supersession markers; manuscript
section 4.3/4.4 and report item 3/frontiers are updated.  Automated scan finds
no unqualified target-13/46-open phrase beyond historical quotes; residual row
`R18COHAUD-09` and historical diagnostic `R18HET5-04` are recorded in `D05`,
`D06`.

## 4. `spectral_exotic2` kron fix / claims / tests / manifests (`C07`)

Independent exact Koszul ranks (Λ^p A ⊗ B* -> Λ^{p+1} A ⊗ C):

* 3-party: `M2=[4,16,16,4]`, `Delta_4=[4,12,12,4]`, `T_sk=[3,9,3,0]`,
  `S_prime=[3,8,3,0]`, `<2>_3=[2,2]`, `<3>_3=[3,6,3]`,
  `<4>_3=[4,12,12,4]`, `W3=[2,2]`, `Tx=[2,2]`.
* Kronecker (mixed-radix): `K1(W3⊗W3)=12`, `K1(W3⊕Tx)=12`; cut profiles
  `W3=[2,2,2]`, `Tx=[1,2,2]`, `W3⊗Tx=[2,4,4]`.
* `phi_K` unit values 2,3,4 on `<2>_3,<3>_3,<4>_3`; `phi_K(W3⊗W3)=4=2*2`.
  The old `phi_K=3!=4` multiplicativity-failure witness is invalid; raw `K1`
  still fails normalization (`12!=4` on `<4>_3`), additivity (`12!=4`) and
  multiplicativity (`12!=4`).

Committed `results.json`/`claims.tsv`/tests use the fixed values; manifest
`results_sha256` matches; `notes.md` body retains pre-fix `K1=6`/`phi_K=3`
text but an appended post-audit correction block states the fixed values
(`D17`).

## 5. `ca_analytic` non-subadditivity and status (`C08`)

Exact GF(2) ring witnesses for `R^*(pq) > R^*(p)+R^*(q)`:

| n | p (dec) | q (dec) | pq | R*(p) | R*(q) | R*(pq) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 7 (`0b111`) | 37 (`0b100101`) | 251 | 1 | 1 | 3 |
| 10 | 7 | 73 (`0b1001001`) | 511 | 1 | 1 | 4 |
| 11 | 7 | 21 (`0b10101`) | 107 | 1 | 1 | 3 |
| 12 | 11 (`0b1011`) | 137 (`0b10001001`) | 1491 | 2 | 2 | 5 |

All factors are units.  Layout-wise radius subadditivity
`rho(phi_m(pq)) <= rho(phi_m(p))+rho(phi_m(q))` holds on 16,586 exact checks
for n=4..7 with 0 failures.

**Status inversion:** lane `R18CAA-10` raw status is
`proved (refuted subadditivity)`, but root status is `refuted` because
`canonical_status` tests `"refuted" in raw` first.  The theorem
(Theorem R18CAA-07) is proved; only intrinsic subadditivity is refuted.  Also
`R18CAA-14` raw `proved (register) / open (O6)` becomes root `proved`, and 25
R18 lane statuses with conditional/open/region qualifiers flatten to `proved`
(conditionality remains in claim/assumptions text).

## 6. CA intrinsic cost scope (`C09`)

Independent exact GF(2) checks for all 38 `n in [4,60]`, `3 ∤ n`:
`P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}=D_k(S^3)` with `k=floor((n-1)/3)`;
support `3` vs `2k+1`; `rho(P)=1` vs `rho(Q)=floor((n-1)/2)`; intrinsic
`R^*(P)=1` vs `R^*(Q)=k`; shared-layout minimum gap `0` if `n≡1 mod 3`,
`1` if `n≡2 mod 3`; maximum shared gap `floor((n-1)/2)-1`.  Degeneracies:
`n=4` `P=Q`; `n=5` same `Aff` orbit and `R^*` tie; first intrinsic
separation at `n=7`.  Intrinsic state counts at n=5,7,8,10,11,13 are
`4` vs `4,16,16,64,64,256` (`2^{2k}`).  Generalized `B_h` family: 60 exact
rows (h=1..5, k=1..6, both residues) satisfy `B_h^{-1}=D_k(S^d)`, support
`2h+1` vs `2k+1`, fixed `rho` `h` vs `floor((n-h)/2)`, layout-min `rho^circ`
`h` vs `k`.

Scope checks: costs are minima over declared `Aff(Z_n)` applied separately
per tensor; `Lambda` is `S_n`-robust; shared-layout no-go recorded;
independent-minimization non-subadditivity recorded; no `B(T)` function can
witness the separation; rule-level bridge only; honest ties (depth 1,
spacetime volume n, depth-1 peak memory 0) recorded.

## 7. Group-algebra asymptotics and conditions (`C10`)

`A_{F2^2,trivial}` and `A_{F2^2,Pauli}` both have exact flat profile
`[4,4,4]`.  Eleven declared wedderburn records satisfy `sum n_i^2 = d`:
`C^4, M_2, C^8, M_2^2, C^16, M_2^4, M_4, C^9, M_3, D4(C^4+M_2), Q8(C^4+M_2)`.
At `omega=2` `sum n_i^omega=d` exactly; for `omega>2` it is strictly `>d`
iff some block has size `>=2`.

* `Q~(A_{G,alpha})=d` unconditionally: lower bound `sum Q~(MM_{n_i}) =
  sum n_i^2 = d` via superadditivity, upper bound `d` from the flat
  quantum-functional value on `[d,d,d]`.
* `R~(A_{G,alpha})=sum_i n_i^omega`: exact using the Wedderburn decomposition
  `direct_sum_i MM_{n_i}` and **WZ25 Theorem 4.13** (Strassen direct-sum
  theorem `R~(oplus_i MM_{n_i})=sum_i R~(MM_{n_i})`, proved in the fetched
  PDF via Corollary 3.30 and Lemma 4.14), with Lemma 4.14
  `phi(MM_m)=phi(MM_2)^{log_2 m}` and Theorem 4.22 `Q~(MM_m)=m^2`.
* Reverse asymptotic restriction `A_{G,alpha} <~ <d>_3` holds iff
  `R~(A)<=d` iff `omega=2` or all blocks of size 1.  If `omega=2`, every
  spectral point equals `d` and the tensors are asymptotically equivalent to
  `<d>_3`; if some block `>=2` and `omega>2`, `R~>d` and the pair is a
  distinct asymptotic restriction class.
* Status conditions: `R18ALAS-05/06` root proved; `R18ALAS-07/08/10/11`
  conditional in lane and conjectural in root; `R18ALAS-15` open/conjectural.
* `omega` arithmetic: `2371552/1000000=74111/31250<3`; `4<=2^omega<8`,
  `9<=3^omega<14`, `16<=4^omega<32<49`.

**Manuscript wording issue:** Theorem 5.4 writes the reverse criterion
`iff omega=2 or all n_i=1 (i.e. A_{G,alpha} is GL-equivalent to <d>_3)`;
the parenthetical is only valid for the all-blocks-size-1 branch, while at
`omega=2` with a block size `>=2` the equivalence is asymptotic only.

Primary source metadata: WZ25 Aug-2025 quote says `omega < 2.371339`;
reference 12 gives `omega <= 2.371552` (arXiv:2307.07970v2/SODA 2024);
fetched arXiv:2404.16349v3 (19 Aug 2026) states `omega < 2.371177` improved
from `2.371552`.  The manuscript should cite arXiv:2404.16349 and state
version/date.

## 8. Manuscript proofs, references, DOIs and audit tables (`C11`)

* 18 numbered Theorem/Lemma statements (20 bold markers including proof-
  internal Lemma A/B); 14 have explicit `*Proof.* ... QED` blocks; missing:
  Theorems 4.3, 4.4, 4.5, 5.4.  Theorems 5.2 and 5.3 now have proof blocks
  (prior manuscript_audit D11 resolved).
* 28 references; 21 unique DOI mentions; ref25 includes M. Christandl
  (six-author arXiv:2503.22633v1; "et al." omits three authors); ref12
  `omega<=2.371552` with SODA DOI 10.1137/1.9781611977912.134; ref27
  Hexagon AI-generated caveat; ref28 WZ25 DOI 10.1090/bull/1880.
* Broken lane reference: section 7 says wave-7 `source_novelty2` (no such
  lane; correct lane is `round18_source_novelty`).
* Appendix A mentions 21/48 committed lanes; Appendix B 18/48.
* Appendix B.5 and report section 2 list `round18_manuscript_audit` as
  17/17 pass while committed `results.json` has `all_checks_passed=false`
  with failed checks `artifact_counts_consistency`,
  `manifest_hash_verification`, `manuscript_structure_and_bibliography`;
  report row for `round18_heterodox2` (`14 confirmed, 6 qualified, 1
  refuted, 1 open`) mismatches committed `verdict_counts`
  (`confirmed 10, confirmed_with_counterexample 1,
  confirmed_with_qualification 4, confirmed_with_reframing 4, outdated 1,
  refuted 2`).
* `round18_reconciliation_audit` committed `results.json` has
  `all_checks_passed=false` with failed `claims_ledger_integrity` (counts at
  its base were later changed by integration).

## 9. Documentation counts and stale snapshots (`C12`, `C13`)

Current actual vs documented:

| item | actual at 1c9c316 | stale doc value |
|---|---:|---:|
| round18 lanes | 48 (+ this lane) | 27 |
| root claims total | 4,684 | 4,397 |
| Round-18 claims | 674 (471/139/44/20) | 387 (255/98/22/12) |
| test files | 303 (48 R18) | 282 |
| tests count | not run full | 3,491 |
| R18 manifest hashes | 48 results / 314 verify-style | 174 |
| R18 manifests | 48 | 27 |

Stale locations: `GOAL_SPEC.md` G14 summary line, `STATUS.md` Round-18
initial snapshot paragraph, `README.md` Round-18 bullet, `report_round18.md`
section 4.  Wave-4/5/6/7 update paragraphs are present in `GOAL_SPEC.md` G18,
`STATUS.md`, `README.md`, `report_round18.md`, `ASSUMPTIONS.md` G18,
`COUNTEREXAMPLES.md`, `REFINEMENT.md` R41.

## 10. Verdict ledger and discrepancy register (`C14`)

24 verdicts: **13 confirmed, 5 qualified, 5 refuted, 1 open**.  Refuted
findings are: `R18CAA-10` root status inversion; stale docs counts; stale
audit-table rows; two live manifest self-hash mismatches; committed
audit-lane tests now failing at head.  Discrepancy register D01-D18 in
`data/results.json` (1 high, 4 medium, 10 low, 3 informational), summarized
in Section 0.

## 11. Open ledger and residual risks

* `omega>2`; exact coherent `Q~(T_trivial), Q~(T_pauli)` in
  `[9/2^{4/3},4]`; exotic universal spectral points; moment equalities
  `M(T_trivial)=M(T_pauli)`, `M(OA+)=M(OA-)`; CA intrinsic composition/
  layout-free operational cost; source Euclidean `P_E` threshold d=2..24.
* Symbolic theorems (CGA-1, crossing-cut Sylvester, WZ25 direct-sum theorem,
  CA all-n proofs) are audited structurally or via primary quotes, not
  proof-assistant formalized.
* d=8/16 determinant factor patterns; some 4-party Koszul/analytic ranks;
  some Wedderburn representation certificates read as committed text.
* Some 2025-2026 preprints unrefereed; no priority/novelty claim.
* Snapshot audit at `1c9c316`; docs/manifests/claims change after later
  integration; no full pytest/Lean build/heavy scan was run in this lane.

## 12. Reproduction, owned files and caps

```
python3 -m experiments.round18_heterodox6.run_all
python3 -m pytest -q tests/test_round18_heterodox6.py
```

Runner writes deterministic canonical `data/results.json` (sorted keys,
indent 2, trailing newline) and `manifest.json` with SHA-256/bytes of
results, owned sources and all audited target artifacts.  14 checks,
0 failures.  Owned files: `__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`, `manifest.json`,
`data/results.json`; test `tests/test_round18_heterodox6.py`.

Caps (`results.json.parameters.caps`): manifest lanes 48, root claims scan
5000, target n<=8, PT matrix dim 16, unsigned poly vars 4, Koszul p<=3 /
dims<=4, GF(2) Rule-150 n<=60, units census n<=12, B_h h<=5/k<=6 (60 rows),
sigma* n<=13, manuscript scan 200k chars.  All finite checks certify finite
facts only; no priority or completed-theory claim is made.
