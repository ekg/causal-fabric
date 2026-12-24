# Round-18 manuscript / artifact consistency audit (`round18_manuscript_audit`)

Goal `my0rmxio-n1hkoc`; base commit `30b6ffb`; owner `round18-manuscript-audit`;
claim prefix `R18MANA-`.

Independent Round-18 audit of the **post-rejection remediation and publication
artifacts**: `manuscript_round18.md`, `report_round18.md`, `GOAL_SPEC.md`,
`STATUS.md`, `README.md`, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`,
`REFINEMENT.md`, `claims.tsv`, and all 27 committed `experiments/round18_*`
lane manifests / results / claims / notes.  Sibling lanes and documents are
read **only** as committed text / JSON / TSV; nothing outside
`experiments/round18_manuscript_audit/**` and
`tests/test_round18_manuscript_audit.py` is written.

## 0. Short verdict

**No refuted Round-18 result is promoted** in any canonical manifest, results
file, claim row or manuscript theorem.  Every manuscript certificate that can
be re-derived from small exact arithmetic reproduces exactly.  The
discrepancies found are **documentation / hygiene level**, not mathematical:

* two lane `notes.md` files still carry **pre-correction prose**
  (`geometry_monotones` GF(4) OA numbers, `ca_bridge` overbroad reversible
  wording) that contradicts their own `results.json` / `claims.tsv` (D01,
  D02);
* one **doc count** mismatch (`GOAL_SPEC.md` lists `round18_wave2_audit` with
  12 claims; lane, manifest and global ledger have 15) (D04);
* one **unverifiable snapshot number** ("3,491 tests across 282 files": the
  282 files match, static `def test_` count is 3,436) (D05);
* five **stale audit-lane target-snapshot hashes** for targets remediated
  after those audits (D07);
* **five bibliography metadata defects** plus **one missing reference**
  (CLVW20 = arXiv:1809.08185v2, the source of the `Q(M_2)=2` novelty
  refutation) and one placeholder/identifier collision (D08-D10);
* manuscript presentation: Theorems 5.2/5.3 have no explicit proof block and
  the References section ends with an unterminated italic block (D11, D12).

Verdict ledger: **20 components — 10 confirmed, 10 qualified, 0 refuted,
0 open**.  Discrepancy register: **17 entries — 3 medium, 10 low, 4
informational**.

## 1. Scope, method, arithmetic

* **Exact recomputation** in `core.py` from definitions reproduced locally
  (no sibling import): Pauli slice normal form and box, `M_2` slice block
  identity / rank spectrum / box / `M_2⊗M_2=M_4` / party padding, the coherent
  threshold table, group-basis profiles and partial-transpose ranks,
  GF(4) OA and catalogue slice algebras with word spans, operator-matriod
  `T_sk`/`S'` invariants (`maxrank`, `ncrank`, blow-up rank), and the
  Rule-150 cyclic identities with the audit-refuted reversible
  counterexamples.
* **Read-only artifact parsing**: 27 manifests, 27 results files, 27 claims
  files, the global `claims.tsv` (4,397 rows), the Round-18 docs, the
  manuscript, and `tests/test_*.py`.
* Arithmetic is Python `int` and `fractions.Fraction` only; the only
  non-trivial enumeration is a finite `F_7` subspace census for `ncrank`.
  **No floats, no RNG, no clock, no network calls in the lane** (primary-source
  checks were done once before writing lane files and are recorded as data).

### Primitive-source provenance (recorded before any lane edit)

| id | source | verified |
|---|---|---|
| CVZ18 | Christandl–Vrana–Zuiddam, arXiv:1709.07851v3, JAMS 36(1) (2023) 31–79, DOI 10.1090/jams/996 | title/id/DOI (`ref 1`) |
| VZ26 | Vrana–Zuiddam, *The asymptotic spectrum of tensors is connected*, arXiv:2611.34664v1 (2026-11-25, unrefereed) | id/title/authors/date (`ref 2`) |
| CLVW20 | Christandl–Lucia–Vrana–Werner, SciPost Phys. **9**, 042 (2020), arXiv:1809.08185v2, DOI 10.21468/SciPostPhys.9.3.042 | id/DOI + **Proposition 15**: `MaMu_n` does not restrict to `GHZ_{n²-n+1}`, i.e. exact subrank `<= n²-n` (n=2 ⇒ `Q(M_2) <= 2`) — **missing from the manuscript reference list** |
| MP25 | van den Berg–Lysikov–Nieuwboer–Walter–Zuiddam, *The moment polytope of matrix multiplication is not maximal*, arXiv:2503.22633v1 | **Thm 1.2** (bounded convex rational polytope) and **Thm 1.4** (`Delta(U_{n²}) ⊄ Delta(M_n)`) confirmed; no Thm 1.1; manuscript title/authors wrong (`ref 18`) |
| AL26 | J. Alman, B. Li, *Asymptotic Rank Speedup Theorems, Revisited*, arXiv:2605.21738v2, CCC 2026, DOI 10.4230/lipics.ccc.2026.36 | id/DOI/title/authors (`ref 17` wrong) |
| HMR19 | D. Hernández Serrano, A. Martín del Rey, *A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule*, AMC **357** (2019) 23–34, DOI 10.1016/j.amc.2019.03.060 | DOI/title/authors (`ref 11` wrong); Theorem 4 numbering not re-checked |
| KMZ20 | S. Kopparty, G. Moshkovitz, J. Zuiddam, arXiv:2002.09472v3, LIPIcs CCC 2020 art. 35, DOI 10.4230/LIPIcs.CCC.2020.35 | authors (`ref 5` initial `K.` → `S.`) |
| VVWXZ24 | arXiv:2307.07970 (SODA 2024, DOI 10.1137/1.9781611977912.134); the 2024 improvement is arXiv:2404.16349 (DOI 10.1137/1.9781611978322.63) | `ref 21` uses the placeholder `arXiv:2404.xxxxx` |
| HEX2612 | `hexagonmath.org/pdf/2612.04515v1` (AI-generated, unrefereed) | numeric id collides with the unrelated arXiv:2612.04515 (hep-ex); no promoted claim depends on it |

Search/fetch response ids: `my0y87tfzm1u1b`, `my0y8b0l7pfyzi`,
`my0y94hjcauyoh`, `my0y9hi6sdlrk9` (search) and `my0y8nr4bvgsop`,
`my0y8xm2gi3t5q` (fetch).

## 2. (1) Refuted claims are not promoted

| target | remediation checked | result |
|---|---|---|
| `round18_coherent_construction` Thm 1 forward / Thm 2 `Q(T_omega)<=N/2` / `Q<=2^{2n-1}` / n<=6 finite-witness obstruction | claims `R18CCOH-03/04/05/06/10` are `conjectural`; `results.json.finite_bound_theorem.Q_upper_formula = "NOT PROMOTED (conditional only on open Theorem 2)"`, status `OPEN/refuted-proof`; `exploration_note` states scratch-only, "not reproducible evidence"; no `proved` claim asserts `Q <= 2^{2n-1}` | **confirmed** (qualified: stale conditional key names `theorem_bound_2pow2n_1`, `theorem_bound_sequence`, D03) |
| `round18_ca_bridge` reversible notes | claim `08` is `refuted` (general invertible circulant no-separation refuted by N=8 Rule-150 masks 131/109); claim `12` narrows O3 to the permutation-shift subclass | **qualified**: `notes.md` §0 and §7.3 keep "no separation inside reversible linear ring CA" / "inside the reversible linear class the … gap 0", and §7.2 keeps the mislabeled `P_102` (D02) |
| `round18_ca_spacetime` n>=5 / identity scope | claims state `n>=4` formulas, `P_4=Q_4` self-inverse degeneracy, `Omega_min(T_1)=0`, separation for distinct pairs `n>=5`; notes carry the same | **confirmed** |
| `round18_geometry_monotones` GF(4) OA | claims/results/manuscript use corrected profile `[4,16,16,4,16,4,4]`, PT 16, `Mat_4`, word spans `[16,16,16]`, `m*=1`; pre-audit values survive only as historical/refuted records | **confirmed in results/claims/manuscript, qualified in notes prose** (D01) |
| `round18_operator_matroids` OA `dim W` | claim `R18OPMAT-04` gives `dim W = 16` for `OA_plus/OA_minus` with `maxrank=ncrank=4`; catalogue rows updated; earlier `dim_W=4` row preserved as refuted | **confirmed** |

## 3. (2) Manuscript proofs: completeness, consistency, references

Statements: 13 (`Lemma 2.1–2.3`, `Theorem 2.4`, `Lemma 3.1`, `Theorem 3.2`,
`Theorem 4.1`, `Theorem 5.1–5.3`, `Theorem 6.1–6.3`).  11 of the 13 provide a
proof or bound derivation ending in `QED` (9 with an explicit `*Proof.*`
marker; 2.4 and 3.2 use `*Lower bound.*`/`*Upper bound.*` blocks ending in
`QED`); **Theorems 5.2 and 5.3 have no proof marker and no `QED`** — the
argument sits inside the statement paragraph (D11).  All internal
cross-references resolve.  The number forms `Lemma 1.8`, `Theorem 1.1`,
`Theorem 1.4` and `Theorem 4.1` also occur in the reference list (refs 12, 2,
18 and 7; note the collision with the internal Theorem 4.1), and
`Theorem 4.22` is from ref 20.

Exact recomputation of manuscript certificates:

* **Section 2.** `Q0^T S_c Q1s = 2 (X_c ⊗ I_2)` for all four `c`;
  `det Q0 = 4`, `det Q1s = -4`; `X_c` basis of `M_2`; `det S_c = -1`;
  `T_pauli` support 16 with 12 `+`/4 `-`; box terms exactly
  `(0,0,0,0)` and `(1,2,3,3)`, both `+1`, size-2 matching; Case `dim W = 3`
  label enumeration: **60** valid patterns (36 all-nonzero, 24 with one zero
  slot), all having a singleton label; the refuted naive singular-span
  inference counterexample `E_01,E_10,E_11` has ranks `1,1,1`, span rank 3,
  sum determinant `-1`.  Sylvester bound `3+3-4 = 2`.
* **Section 3.** `M_2` A-slice supports match the manuscript exactly; row
  permutation `(0,2,1,3)` gives `blockdiag(N,N)`, `rank S(c) = 2 rank N` on
  all 81 grid tuples, nonzero ranks `{0,2,4}`, no rank-one element
  (`R(M_2) >= 5`); box `{(0,0,0),(1,3,2)}` is a size-2 matching;
  `M_2 ⊗ M_2 = M_4` under the Kronecker label map; the padded pair has the
  flat profile `[4,4,4,1,4,4,4]` (supports 8 vs 4).
* **Section 4.** `(r_1..r_8) = (4,13,46,163,582,2076,7415,26483)` as the
  least `r` with `16^n r^3 > 729^n`;
  `2^{n-1}(2^n+1)-1 = (2,9,35,135,527,2079,8255,32895)` is below the target
  for `n<=5`, above at `n=6` (2079 > 2076) and for `n>=7`; class-K `4^n`
  equals the target only at `n=1`; `(9/2^{4/3})^3 = 729/16 > 27`.
* **Section 5.1/5.3.** Group-basis profiles `[d,d,d²,d,d²,d,d]` with flat
  singleton Gram `d I_d`, PT ranks `4` (C_4 trivial), `4`/`16` (F_2²),
  `8`/`32` (F_2³) — matching `d²/|R|`; corrected GF(4) OA tensors give
  `[4,16,16,4,16,4,4]`, PT 16, `Mat_4` with word spans `[16,16,16]`;
  `T_trivial/T_alt` give `C^4` `[4,4,4]`, `T_pauli/K_4` `Mat_4` `[4,16,16]`;
  `K_4` profile `[4,4,16,4,4,4,4]`; the moment-polytope hierarchy numbers
  (`D_2`/`W_3`: 1 bit vs `log2 3 − 2/3`, `3/2 < 2`, support functional
  `w=-(1,1,1)` suprema `-3/2` vs `-2`, regions `P1 ⊊ P2 ⊊ P3`) match
  `round18_gauge_reformulation` / `round18_moment_spectral` verbatim.
* **Section 5.3 (`T_sk`/`S'`).** Identical reduced-Gram characteristic
  polynomials on all masks (`(L-2)^3`, `L^6(L-2)^3`, `L^26(L-6)`), `maxrank`
  2 vs 3 (witness `det(-(N1+N2+N3)) = -2`), `ncrank = 3` on both (F_7
  shrunk-subspace census), a **rank-6 `d=2` blow-up element** (found within 94
  exact candidates, ratio `6/2 = 3`), `maxrank <= ncrank < 2 maxrank`, and
  `W_row ⊗ W_col` `maxrank 1 → 2` non-multiplicativity.
* **Section 6.** `P_n Q_n = 1`, support `2k+1` with the residue condition,
  `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, `P_4=Q_4` only, on 11 declared
  `n`; `N=2^m` family `W_R_min = 4N` vs `N^2` for `m=3..7`; counterexamples
  `N=8` masks 131/109 (`rho 1 vs 3`, `W_R_min 32 vs 64`) and `N=5` masks
  19/13 (`rho 1 vs 2`, `20 vs 30`).

References: the manuscript cites `arXiv:1809.08185v2` in §3 and §7 (the
novelty refutation of `Q(M_2)=2`) but has **no entry** for it (D08), and five
entries carry verified metadata defects (D09); the `hexagon:2612.04515v1`
identifier is not resolvable and numerically collides with an unrelated arXiv
paper (D10).  No overclaim was found: novelty of `Q(M_2)=2` is explicitly
refuted, `omega>2` is never claimed, no quantum/SR/physics or
completed-theory claim appears, and every conditional result is labelled.

## 4. (3) Claim / manifest / doc counts and provenance

* 27 committed `round18_*` lanes (28 including this audit), 4,397 total claims,
  387 Round-18 claims with status vector **255 proved / 98 independently
  reproduced / 22 conjectural / 12 refuted** — exactly the `STATUS.md` /
  `GOAL_SPEC.md` / `README.md` / `REFINEMENT.md` snapshot.
* All 27 manifests' `claim_count` equal their `claims.tsv` row counts; all 10
  report audit-ledger check counts and all manuscript Appendix A check counts
  equal the manifests; `round18_ca_bridge` has no `check_count` field (D16),
  consistent with the manuscript's "checks all pass" wording.
* Single doc count mismatch: `GOAL_SPEC.md` lists `round18_wave2_audit` with
  12 claims (actual 15; every other listed count matches) — D04.
* Provenance: **27/27** `results_sha256` match; **326/331** path-keyed source
  hashes match; the 5 mismatches are audit-lane `audited_target_sha256`
  entries whose targets were remediated after those audits (D07).  All
  `owned_source_sha256` and `source_sha256` entries match current bytes.
* `282` `tests/test_*.py` files match the snapshot; the static count of
  `def test_` is **3,436**, not 3,491 (D05).  `174` hash entries reproduce as
  `147 source_sha256 + 27 results_sha256` (D06; beyond that the 27 manifests
  carry 331 path-keyed hash entries over 248 distinct paths plus 8
  primary-source quote hashes).
* Four lanes use bare numeric claim ids (`ca_bridge`, `ca_spacetime`,
  `geometry_monotones`, `mm_connection`); `tools/build_claims.py` prefixes
  both conventions (D15).

## 5. (4) Code/test hygiene and exact arithmetic

No lane in `experiments/round18_*` is imported by this audit; every number
used here comes from `core.py`'s own exact implementations.  The audited
lanes' `results.json` files all report passing checks (aggregate booleans or
per-check `ok`/`passed` fields; 27/27 `results_sha256` match their manifests'
recorded hashes, so the committed results are the ones the manifests pin).
All 27 lanes record startup web_search ids and exact primary-source versions.
This lane adds no floats, RNG, clock or sibling imports, and its own manifest
pins SHA-256 of all seven lane/test files.

## 6. (5) Open problems preserved

`manuscript_round18.md` §8, `report_round18.md` §3, `GOAL_SPEC.md` G14,
`STATUS.md`, `README.md`, `ASSUMPTIONS.md`, `REFINEMENT.md` and
`COUNTEREXAMPLES.md` all retain the open frontier: exact coherent
`Q~(T_trivial)`, `Q~(T_pauli)` in `[9/2^{4/3},4]` and equality/difference,
`Q(T_pauli^{⊗n})` at `n>=6`, `Q(T_trivial^{⊗n})` at `n>=2`, `omega>2`,
`R~(U_3)>3`, `Q~` of OA±/twisted/`K_4`-adjacent families, exotic universal
spectral points, CA general-N fibers and layout-invariant costs, and the
source Euclidean `P_E` thresholds.  Historical refuted/qualified verdicts are
retained in the audit lanes.

## 7. Verdict ledger (20 components)

| id | component | verdict |
|---|---|---|
| V01 | Thm 2.4 (`Q(T_pauli)=2`) exact certificates | confirmed |
| V02 | Lemma 3.1 / Thm 3.2 (`Q(M_2)=2`) proof structure | qualified (all-field scope) |
| V03 | §4 coherent target table and obstructions | confirmed |
| V04 | Thm 4.1 quadratic bound and provenance caveat | qualified (symbolic, unrefereed origin) |
| V05 | coherent_construction remediation (no promoted `Q<=N/2`) | confirmed |
| V06 | coherent_construction `results.json` key hygiene | qualified (D03) |
| V07 | Thm 5.1/5.3 group-basis profile and PT ranks | confirmed (d<=8 recomputed) |
| V08 | Thm 5.2/5.3 proof presentation | qualified (D11) |
| V09 | §5.2 moment-polytope / orbit-supremum statements | confirmed |
| V10 | GF(4) OA corrected values in results/claims/manuscript | confirmed |
| V11 | geometry_monotones notes prose consistency | qualified (D01) |
| V12 | ca_spacetime n>=4 / n=4 / identity / n>=5 scope | confirmed |
| V13 | ca_bridge reversible remediation claims vs notes | qualified (D02) |
| V14 | `T_sk`/`S'` operator-matriod separation | confirmed |
| V15 | party-count padding profile | confirmed |
| V16 | claims / manifest / docs count consistency | qualified (D04, D05, D06) |
| V17 | provenance hash verification | qualified (D07) |
| V18 | bibliography completeness and metadata | qualified (D08-D10) |
| V19 | manuscript structural hygiene | qualified (D11, D12) |
| V20 | open problems and honest negatives preserved | confirmed |

## 8. Discrepancy register (17 entries; 3 medium / 10 low / 4 informational)

`D01` geometry_monotones notes stale pre-GF(4) OA prose (medium) ·
`D02` ca_bridge notes overbroad reversible prose + `P_102` label (medium) ·
`D03` coherent_construction stale conditional key names (low) ·
`D04` GOAL_SPEC `wave2_audit` 12 vs 15 (low) ·
`D05` "3,491 tests" snapshot vs 3,436 static (low) ·
`D06` "174 hashes" counting rule (low) ·
`D07` five stale audit target-snapshot hashes (informational) ·
`D08` missing CLVW20 reference (medium) ·
`D09` refs 5, 11, 17, 18, 21 metadata defects (low) ·
`D10` `hexagon:2612.04515v1` id collision (low) ·
`D11` Thm 5.2/5.3 missing proof blocks (low) ·
`D12` unterminated italic at end of References (low) ·
`D13` "reduced Gram" two normalizations (low) ·
`D14` report audit-ledger column label (low) ·
`D15` mixed claim-id conventions (informational) ·
`D16` ca_bridge manifest without `check_count` (informational) ·
`D17` this lane not yet registered in tools (informational).

## 9. Correction recommendations

1. **Docs**: fix the `GOAL_SPEC.md` `wave2_audit` count to 15 (D04); state
   the counting rules for the test and hash snapshots (D05, D06).
2. **Manuscript**: add the CLVW20 reference with DOI
   `10.21468/SciPostPhys.9.3.042` (D08); fix refs 5/11/17/18/21 metadata and
   the hexagon citation (D09, D10); give Theorems 5.2/5.3 explicit proof
   blocks and close the italic block (D11, D12); fix the "reduced Gram"
   normalization wording (D13).
3. **Lane prose only** (no claim changes): post-audit correction banners in
   `geometry_monotones` §0/§3/§4 (D01) and `ca_bridge` §0/§7.2/§7.3 (D02);
   rename the conditional keys in `coherent_construction/results.json` (D03).
4. **Audits**: annotate the five stale `audited_target_sha256` entries as
   pre-remediation snapshots (D07).
5. **Report**: relabel the audit-ledger column as audited target components
   (D14).
6. **Coordinator**: register prefix `R18MANA-` and the runner line, and update
   the 27-lane count to 28 (D17).

## 10. Open questions and residual risks

* This is a text/JSON/TSV plus exact-small-arithmetic audit: the symbolic case
  analyses (Lemma 2.3, the Theorem 3.2 two-cover cases, the Theorem 4.1
  Cauchy–Schwarz argument) are audited structurally and by the recorded lane
  audits, not re-proved line by line.
* Not recomputed here: group-basis PT ranks at `d = 9, 16` and the nonabelian
  `D_4/Q_8` (read from the lanes), 27 of the 38 committed CA formula `n`
  values, the exhaustive all-cut spectrum censuses, and the `m > 7` Rule-150
  certificates.
* Theorem numbers not re-fetched: Vrana–Zuiddam arXiv:2611.34664v1
  Thm 1.1/1.9/6.7/6.8; Hernández Serrano–Martín del Rey (2019) Theorem 4;
  Alman–Li arXiv:2605.21738v2 Thm 1.2/1.3/Table 1.
* Full pytest was not run in this lane (out of scope), so the "3,491 tests"
  figure is unresolved rather than refuted.
* Residual risks: prose staleness in two notes files, stale audit snapshots,
  and bibliography defects weaken traceability (not the mathematics).
