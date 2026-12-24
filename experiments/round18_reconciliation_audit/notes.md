# Round-18 reconciliation / consistency audit (`round18_reconciliation_audit`)

Goal `my0rmxio-n1hkoc`; base commit `47a5794`; owner
`round18-reconciliation-audit`; claim prefix `R18RECA-`.

Text-only consistency auditor of the **committed** Round-18 integration: the
42 committed `experiments/round18_*` lanes, the integrated `claims.tsv`, the
eight Round-18 documents (`manuscript_round18.md`, `report_round18.md`,
`GOAL_SPEC.md`, `STATUS.md`, `README.md`, `ASSUMPTIONS.md`,
`COUNTEREXAMPLES.md`, `REFINEMENT.md`) and the tools scripts.  Nothing outside
`experiments/round18_reconciliation_audit/**` and
`tests/test_round18_reconciliation_audit.py` is imported or written; sibling
artifacts are read only as committed text / JSON / TSV.

Command: `python3 -m experiments.round18_reconciliation_audit.run_all`
Tests: `python3 -m pytest -q tests/test_round18_reconciliation_audit.py`

## 0. Short verdict

**No mathematical contradiction was found** in the central Round-18 results
(`Q(T_pauli)=2`, `Q(M_2)=2`, the coherent target/crossing/quadratic tables,
the group-algebra asymptotics, the OA GF(4) corrections, the CA Rule-150 and
bridge scopes, the determinant GL invariants, the layout-invariant radii).
The committed lanes, the integrated ledger and the manuscript agree on every
recomputed certificate.

The discrepancies are of four kinds and are all registered with file:line,
evidence and a correction recommendation (59 entries recomputed on every run):

1. **Stale snapshot counts** in `GOAL_SPEC.md:261`, `STATUS.md:442`,
   `README.md:96`, `report_round18.md:159` (27 lanes / 4,397 claims / 387
   Round-18 claims / 3,491 tests / 282 files / 174 hashes / 27 manifests) while
   the committed tree has 42 lanes, 4,603 claims (593 Round-18:
   407 proved / 127 independently reproduced / 40 conjectural / 19 refuted),
   297 `tests/test_*.py` files with 3,637 static `def test_` functions and 552
   manifest hash entries (42 results + 510 group entries).
2. **Stale mathematical statements**: `report_round18.md:39` still places
   `T_trivial^{x2}` in `[6,16]` with target 13 open (current unconditional
   `[6,11]`, targets 13 and 46 impossible by R18CN6-03/04) and section 3
   lists `Q(T_trivial^{xn})` open at `n>=2` (open range is `n=4..8`); README
   truncates the target list to `4/13/46/163/582`; wave-4..7 results
   (crossing-cut Sylvester theorem, slice-determinant GL invariants, the
   R18AR-04 refutation of balanced 1-uniform rigidity, `Q(M_5) in [12,14]`,
   group-algebra `Q~`/`R~` theorems, `4^n-2` Fourier bound, s-window inverse
   theorem, layout-invariant radii, moment/orbit-supremum hierarchy) are
   documented only in the manuscript.
3. **Ledger and manifest hygiene**: the integrated ledger inverts the status
   of `R18CAA-10` (`proved (refuted subadditivity)` -> `refuted`) and flattens
   22 qualified `proved_*` statuses to `proved`; five lane manifests carry
   stale `owned_source_sha256` self-hashes for their own `claims.tsv`/
   `notes.md`; 47 `audited_target_sha256` entries are expected
   post-remediation snapshot drift; `tools/verify_manifests.py` does not
   verify the `owned_`/`audited_`/`cited_`/`primary_source_quote_` groups.
4. **Broken references / metadata**: manuscript section 7 names six wave-7
   lanes (`heterodox5`, `source_novelty2`, `coherent_frontier2`,
   `spectral_moment3`, `ca_process2`, `mm_frontier2`) that do not exist at
   base `47a5794`; Appendix B.5 reports `round18_manuscript_audit` as 17/17
   checks while its committed `results.json` records `all_checks_passed =
   false` with three failed checks; the report audit ledger omits
   `round18_manuscript_audit` and `round18_heterodox4` and mis-states the
   `round18_heterodox2` verdict counts; reference 25 still lists
   M. Christandl as an author of arXiv:2503.22633v1; and
   `round18_manuscript_audit` D09 wrongly attributes `omega <= 2.371552` to
   arXiv:2404.16349 (the primary abstract of arXiv:2307.07970v2 gives
   `omega <= 2.371552`, improved from 2.371866).

## 1. Contract and method

* Exact arithmetic only: `int`, `fractions.Fraction`, GF(2) bit-mask
  polynomials mod `S^n-1`; no floats, randomness, clock or third-party
  imports (`arithmetic_hygiene` AST check over the owned modules).
* Bounded recomputations with declared caps: threshold table `n<=8`; `M_r`
  windows for `r in {2,3,4,5,6,7,8,9,16,32,64}`; Rule-150 family
  `4<=n<=60`, `3` not dividing `n`; layout radii over 12 declared `n`; ECA
  identity `N<=16`. Bounded computations certify finite facts only.
* The discrepancy register is **recomputed from the committed tree on every
  run**, so it stays accurate (rather than frozen) if the documents or lane
  manifests are repaired; every check therefore asserts an invariant or a
  live scan, never the persistence of a defect.

## 2. Exact recomputations (all pass, 0 mismatches)

| block | recomputed values | manuscript table |
|---|---|---|
| coherent targets | `target_n = 4,13,46,163,582,2076,7415,26483` (n=1..8), crossing bound `C_n = 3,11,45,181,724,2896,11585,46341`, quadratic `U_n = 2,9,35,135,527,2079,8255,32895` | Appendix B.1 (8/8 rows match) |
| certified lower bounds | `T_trivial: 2,6,16,36,96`; `T_pauli: 2,6,12,36,72` (n=1..5) | section 4.3 / B.1 note |
| current n=2/n=3 intervals | `T_trivial [6,11]`, `[16,45]`; `T_pauli [6,9]`, `[12,35]` | section 4.4 reconciliation |
| `M_r` windows | `2,6,9` exact; `[12,14]`, `[15,20]`, `[18,27]`, `[21,35]`, `[24,44]`, `[45,135]`, `[93,527]`, `[189,2079]` | Appendix B.2 (7/7 rows match) |
| omega | `2371552/1000000 = 74111/31250 < 3`; `4 <= 2^omega < 8`, `9 <= 3^omega < 14`, `16 <= 4^omega < 32 < 49` | section 3 / R18MM-06 |
| Rule-150 family | `P_n Q_n = 1`, support `2k+1` with residues `{0, n mod 3}`, `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, `P_4=Q_4`, `P_n != Q_n` for `n>=5` (all 38 declared `n`) | Appendix B.4 (7/7 rows match) |
| layout radii | `R*(P_n)=1`, `R*(Q_n)=floor((n-1)/3)` for 12 declared `n`; `R*(P_64)+R*(Q_64)=22<32` | section 6.5 |
| ECA labels | rule 90 = `l xor h` = `S+S^-1`, rule 102 = `c xor h` = `1+S`, rule 60 = `l xor c` = `1+S^-1`; `P_90^{2^k}=S^{2^k}P_60^{2^{k+1}}` unconditional, `P_102` form iff `N` divides `4*2^k` | R18CAB-07 / section 6.3 |

## 3. Ledger and manifest integrity (all invariants pass)

* `claims.tsv`: 4,603 rows, 593 Round-18; the 42 lane ledgers sum to exactly
  593 rows; 0 duplicate ids, 0 extra/missing rows, 0 field mismatches
  (claim, evidence, owner, round) after applying the 42-entry prefix map of
  `tools/build_claims.py`; 0 unclassified statuses.
* Manifests: 42/42 `results_sha256` and `results_bytes` match;
  238/238 `source_sha256` and 6/6 `read_only_provenance_sha256` match;
  42/42 `claim_count` equal the lane row counts; 552 hash entries in total
  (`results_sha256` 42, `source_sha256` 238, `owned_source_sha256` 63,
  `audited_target_sha256` 184, `read_only_provenance_sha256` 6,
  `primary_source_quote_sha256` 12, `cited_text_sha256` 7).
* Registration: all 42 committed lanes are in `ID_PREFIX`, `LEDGERS`,
  `tools/reproduce.sh` and `tests/test_<lane>.py`; 9 of 42 manifests use a
  repo-relative `results_file`, 33 a lane-relative one; `round18_ca_bridge` is
  the only manifest without `check_count` (it records aggregate
  `check_summary` booleans only).
* This auditor lane (`R18RECA-`) is the only unregistered lane: registering
  it is a coordinator action (owned paths forbid editing `tools/`).

## 4. Live status of the prior `round18_manuscript_audit` findings (D01–D17)

| id | prior severity | current status |
|---|---|---|
| D01 | medium | fixed — `geometry_monotones/notes.md` carries the corrected GF(4) OA block |
| D02 | medium | partially fixed — `ca_bridge` notes 7.3/claims corrected; section 7.2 still writes `P_102 = I + S^{-1}` |
| D03 | low | fixed — `coherent_construction` records `NOT PROMOTED` |
| D04 | low | open — `GOAL_SPEC` G14 still lists `round18_wave2_audit` with 12 claims (actual 15) |
| D05, D06 | low | open — test/hash snapshot counting rules still unstated |
| D07 | informational | expected drift — now 47 `audited_target_sha256` entries (16 at that audit) |
| D08 | medium | fixed — CLVW20 (arXiv:1809.08185v2) is reference 14 |
| D09 | low | partially fixed — refs 5/18/21 corrected; reference 25 author list still wrong |
| D10 | low | fixed — hexagon URL citation with the unrefereed/AI caveat |
| D11 | low | open — Theorems 5.2/5.3 still have no explicit proof block / QED |
| D12 | low | fixed — closing italic block of the References is terminated |
| D13 | low | partially fixed — unnormalized Gram trace stated locally, no single normalization convention in section 1 |
| D14 | low | open — report column still labelled "Target claims/entries" |
| D15 | informational | open — 5 lanes use bare numeric claim ids (`ca_bridge`, `ca_spacetime`, `geometry_monotones`, `mm_connection`, `mm_rank_sandwich`) |
| D16 | informational | open — `round18_ca_bridge` manifest has no `check_count` |
| D17 | informational | fixed — `round18_manuscript_audit` (R18MANA-) is registered |

New findings not in that register: the `R18CAA-10` status inversion, the
`proved_conditional_*` flattening, the five stale `owned_source_sha256`
manifest self-hashes, the manuscript wave-7 lane references, the Appendix B.5
17/17 label, the report audit-ledger omissions/`heterodox2` verdict counts,
the P_102/P_60 residual labels, the reference-25 misattribution and the D09
omega attribution conflict.

## 5. Primary provenance (fetched before any lane file was written)

Search response id `my0zbml9vv8ug8`; fetch response ids `my0zbpje1snznp`,
`my0zd8wtr1k4ap`.

* **arXiv:2307.07970v2** (v2 Sat, 4 Nov 2023; SODA 2024, DOI
  `10.1137/1.9781611977912.134`): abstract "the new bound on omega is
  `omega <= 2.371552` (improved from `omega <= 2.371866`)", `alpha >= 0.321334`.
  Confirms manuscript reference 12, R18MM-06 and R18MMA-10; contradicts the
  sub-item of `round18_manuscript_audit` D09 that assigns `omega < 2.371552`
  to arXiv:2404.16349.
* **arXiv:2404.16349** (Alman, Duan, Vassilevska Williams, Xu, Xu, Zhou;
  SODA 2025, DOI `10.1137/1.9781611978322.63`): "improved from the previous
  bound of `omega < 2.371552`" — i.e. it improves *further*.
* **arXiv:2002.09472v3** (v3 Wed, 26 Apr 2023; Discrete Analysis 2023:1, DOI
  `10.19086/da.73322`): "we use geometric rank to prove a tight upper bound
  on the (border) subrank of the matrix multiplication tensors, matching
  Strassen's well-known lower bound from 1987". Confirms reference 5 metadata
  (S. Kopparty, G. Moshkovitz, J. Zuiddam) and the `Q(M_2) <= Qbar(M_2) =
  GR(M_2) = 3` bound.

2025–2026 preprints (`VZ26`, `2503.22633v1`, `2604.18283v2`, `2605.21738v2`,
`hexagon:2612.04515v1`) remain unrefereed and were not fetched here.

## 6. Residual risks

* No pytest collection or Lean build was run inside the lane: "tests" numbers
  are static `def test_` counts and collected-test counts may differ; "Lake 65
  jobs" in the docs was not re-verified.
* Counts, hashes and the discrepancy register are a snapshot at base
  `47a5794`; later integration or doc repair changes them (the runner
  recomputes the register). Later commits on the shared main checkout (for
  example `82bdee6`, which integrates a `round18_coherent_frontier2` lane)
  already add some of the wave-7 lanes that the manuscript forward-references;
  the wave-7 broken-reference finding is therefore transient at this base.
* The audit verifies textual/numerical consistency and small exact
  certificates; it does not re-prove the symbolic theorems of the lanes, and
  the "no contradiction" verdict is a consistency verdict over committed
  artifacts.
* `canonical_status` is re-implemented from the text of
  `tools/build_claims.py`; if that function changes, the mapping table must be
  re-read.
* D01/D09/D13 "partial" classifications are keyword-based approximations of a
  prose repair.
