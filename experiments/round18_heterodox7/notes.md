# Round-18 Wave-13 lane `round18_heterodox7` — independent heterodox audit of wave-8..12 targets

Owner `round18-heterodox7` · prefix `R18HET7-` · round 18 · active goal
`my0rmxio-n1hkoc` · directory `experiments/round18_heterodox7/` · runner
`python3 -m experiments.round18_heterodox7.run_all` · tests
`python3 -m pytest -q tests/test_round18_heterodox7.py` · audited base
`ea9e198`.

This lane owns only `experiments/round18_heterodox7/**` and
`tests/test_round18_heterodox7.py`.  All 59 committed other `round18_*` lanes
and all root documents are read only as text / JSON / TSV (never imported,
executed or edited).  Arithmetic is exact: Python `int`,
`fractions.Fraction`, GF(2) bit masks, Q(i) pairs and exact polynomial dicts
over Q.  No float literal, RNG, wall clock, third-party library or sibling
import is used.  Bounded computations certify finite facts only; the runner
completes in about 2 s (well under 60 s; large committed certificates are
recorded as structural context rather than rebuilt where noted).

Startup primary-literature verification: `web_search` response ids
`my111d4x4u47at` and `my111c8xflvexg`; `fetch_content` ids `my111g5e1d6unl`
(arXiv abstracts GZ25 2307.06115v2, KMZ 2002.09472v3, CVZ 1709.07851v3) and
`my111m2yi6m2l6` (GZ25 HTML Lemma 2.5; WZ25 author PDF Theorem 4.22).  Exact
versions/URLs/theorem labels are in `sections.py` and `data/results.json`.

---

## 0. Short verdict

The central promoted theorems/certificates of the audited wave-8..12 targets
survive independent exact recomputation.  **No main promoted mathematical
theorem of the audited targets is refuted by this audit.**  New negative /
qualified findings:

1. **Refuted subclaim (medium): MMAS2 order-8 chain "matched flat profile".**
   `R18MMAS2-09` and its notes/results say the three members of both the
   order-8 and order-16 chains have matched complete flat profile `[d,d,d]`.
   Exact Gram spectra show `C^4 + M_2` (dims 8) has singleton normalized
   spectrum `{1/12 (x4), 1/6 (x4)}` and is **not flat/balanced**, hence is not
   matched with `Delta_8`/`M_2^oplus2` (both `1/8 (x8)`).  The order-16 triple
   (`Delta_16`, `M_2^oplus4`, `M_4`) is flat/matched.  The unconditional
   asymptotic chain and omega-threshold statements survive without the
   matched-profile label.
2. **Refuted prose/parenthetical (low): OA3 unit-`I` claim.** `R18OA3-08`
   says `I(<r>_4)=0 for r<=2 and for unit tensors generally`; exact epsilon
   contractions give `I(<2>_4)=I(<3>_4)=0` but **`I(<4>_4)=24`**.  The
   normalization failure still holds (`24 != 4`), and `OA+`/`OA-` separation
   via `R` is unaffected.
3. **Committed audit-lane artifacts fail at head.** `round18_heterodox6`
   results `all_checks_pass=false` (failed `C03`) while its manifest says
   `failed_checks=[]`; `round18_reconciliation_audit` fails
   `claims_ledger_integrity` and `mm_windows_exact`; `round18_source_novelty2`
   fails `reconciliation_and_manuscript_audit`.  Manual lane-local pytest:
   heterodox4 2, heterodox5 2, heterodox6 4, source_novelty2 3,
   reconciliation_audit 4 failing tests.  Target-lane tests all pass.
4. **Stale docs & manifest drift.** STATUS/README/GOAL_SPEC G14/report still
   declare 27 lanes / 4,397 claims / 3,491 tests / 282 files / 174 hashes,
   while head has 59 lanes / 4,830 claims (820 R18: 583/159/55/23) / 314 test
   files / 3,868 static `def test_` / 59 manifests; wave-8..11 lanes absent
   from those docs.  One live self-hash mismatch (`spectral_frontier`
   cited `round18_heterodox/notes.md`); 134 audited-target snapshot drifts
   across 6 audit lanes.
5. **Stale body/flag residues preserved:** `algebraic_asymptotic`
   results/sections boolean `non_gl_and_single_copy_incomparable_by_balanced_rigidity: true`
   and notes body still argue the refuted balanced-rigidity lemma;
   `mm_decouple` notes body still calls `Q~(Alt_3)` open in `[2,3]`;
   `spectral_exotic2` notes body and one results string retain pre-fix
   `K1=6`/`phi_K=3` values.  `ca_memory3` notes selected-rows table
   mislabels the `W(Q)` column (uses `span_circ(Q)=2k`).  Manuscript still
   says Section 4.7 N=16 box maximum open `[6,8]` while 4.8 settles it at 6.

---

## 1. Checks / results at a glance

Runner: 14 deterministic checks (`C01`–`C14`), 0 failures.  Owned files:
`__init__.py`, `core.py`, `sections.py`, `run_all.py`, `notes.md`,
`claims.tsv`, `manifest.json`, `data/results.json`; test
`tests/test_round18_heterodox7.py`.

**OA3 (`C03`).** Slice determinant polynomials at d=4: C4 10 monomials =
−∏ four Q(i) character forms; F2² trivial 11 = ∏ four real character forms;
F2² Pauli 10 = −q² with q=λ0²−λ1²−λ2²+λ3².  GL scaling factor 6 exact.
Block ledger: 12 multisets sum d_i²=order; power totals d^n at n=1,2,3;
D4/Q8 n=2 multiset `{1:16,2:16,4:4}`.  13 same-order pairs, 11 separated for
all n; unseparated `(C4_triv,F2²_triv)` and `(D4,Q8)`; tensor-power
identities `F2²_triv²=F2⁴_triv`, `F2²_pauli²=F2⁴_k2` exact.  Epsilon values
`OA+ 96, OA- 48, F2²triv 192, F2²pauli 0, K4 288, m0/m1 0, <2>₄ 0,
<3>₄ 0, <4>₄ 24`; `R(OA+)=1/84934656`, `R(OA-)=-1/5308416`; dual slice
maxrank on `03|12` = 3 (m0: rank-3 witness, zero 4×4 determinant polynomial,
1-dim common kernel) vs 2 (m1: rank-2 witness, 2-dim common kernel).

**CRM (`C04`).** Targets `4,13,46,163,582,2076,7415,26483,94586,337826,
1206594,4309533`; crossing caps `3,11,45,181,724,2896,11585,46341`; boundary
and minimality checks exact.  N=4 and N=16 boxes exact (6 triples, distinct
legs, upper floor(18/3)=6).  Mixing grid 48 invertible r=2 matrices, 2304
pairs, 32 diagonal-condition pairs all equal matching weighted permutations.
Monomial/Kleinberg table n≤24 has only exception n=12.  CALG multiset size
2079, max(t+u)=65, sums `4223/66`.  Diagonal excess 70/140/56.

**MF4 (`C05`).** Basis rank vectors det −8; 49 direct-sum/Kronecker laws
recomputed.  Nonlinear witnesses exact (mean7 17/7≠121/49; geom7 2592>2048;
two_two_mean 8/3≠25/9; min7 3>2; prod22 8≠2).  `Tx⊗Ty` dims (4,4,4),
party flattening ranks [2,2,4], slice rank 2>1.  Slice-rank windows:
`Y3=U3=T_sk=S_prime=3`, `W3=Td=<2>₃=2`, `M2∈[3,4]` (lower 3 via mixed
obstruction, upper 4).  Koszul values match; K1 restriction monotonicity
witness 2→4 and ambient formula r(d−1) exact; raw K1 normalization,
additivity, multiplicativity fail (12≠4); `phi_K(W3)=2`, `phi_K(W3⊗W3)=4`.

**MMH (`C06`).** Koszul closed-form cap verified n=2..6 (`6,81/5,30,625/13,70`)
and proved analytically.  M2 witness P gives GF(2) rank 12 (committed
exhaustive 4096-projection count 2520 recorded as context, not rebuilt).
Quadratic asymptotic identity equals min cut; exact integer sandwiches;
Strassen 7-term = M2 and 49-term M4 exact; big-integer checks
`2^74111<7^31250`, rank-product brackets.  Exact rectangular values
`(2,2,5)=4, (2,2,6)=4, (2,3,5)=5, (2,3,6)=6, (2,4,5)=6`; open windows
`(3,3,5) [6,7]`, `(3,4,4) [7,8]`; rank-product upper table matches.

**MMAS2 (`C07`).** KMZ formula all 64 formats, `ceil(3m²/4)` m=1..6, 37
min-dimension-1 equalities; GR_C table 11 records with strict gaps; order-16
GR power equality k=1..3; chain polynomials zero at x=4 and positive x>4;
padding profiles `[4,4,4,1,4,4,4]`; corrected endpoints `[1,2^ω]`/`[1,4]`.
Order-16 triple matched; order-8 triple NOT matched (D01).

**CM3 (`C08`).** All 256 ECA rules classified: q_min `{1:6,2:22,3:88,4:140}`;
delay nondecreasing 256/strict 254; left-permutive list and right-only q3
list exact; extreme-permutive formula all rules.  Rule-150 family all 38
n∈[4,60], 3∤n verified; Frobenius 21 checks; wrap n=4 and layout-conflict
n=8 witnesses exact; nonlinear `(24^k,66^k)` q_min 10 vs 8 for k=2,3,4;
all 24 b=2 block permutations affine (periodic state counts read from
committed certificate, not rebuilt).

**GC2 (`C09`).** Direct PT ranks: C6 6, S3 18, Z2Z4_triv 8, Z2Z4_nontriv
32, D4_triv 20, D4_nontriv 32, Q8_triv 20; block formula `sum d_i^4` matches
all 14 committed PT ranks.  Twisted determinant column-permutation identity
verified exactly on 5 small records (eps −1 for S3/D4/D4_nontriv).  GF(2)
cohomology all 8 groups recomputed, class counts `1,1,2,2,1,2,2,2`.  PT-sep
pairs 17, rank-window-sep pairs 15.

**Residues (`C10`–`C11`).** Majorization counterexample
`(4/7,1/7,1/7,1/7)` majorizes flat; flat minimum.  GZ25 Lemma 2.5 fetched and
root `R18MMD-10` updated; target13/46 obstructions exact and superseded rows
annotated (0 live unqualified root phrases); GHZ_3/GHZ_4 stabilizer witness
and `R18AR-04` refuted; SPX2 mixed-radix `K1(W3⊗W3)=12`, `phi_K=4`, old
`3!=4` invalid; stale residues flagged in D05–D07, D10, D11.

---

## 2. Discrepancy register summary (full ledger in results.json)

| id | severity | finding |
|---|---|---|
| D01 | medium | MMAS2 order-8 chain matched-profile claim false (`C^4+M_2` spectrum 1/12×4,1/6×4) |
| D02 | medium | `heterodox6` committed results C03 fail / all_checks_pass false, manifest `failed_checks=[]`, snapshot counts 50/4712 vs 59/4830 |
| D03 | medium | committed audit results/tests failing at head (heterodox6, reconciliation_audit, source_novelty2; manual heterodox4/5 failures) |
| D04 | medium | stale root-doc snapshot counts and missing wave-8..11 lane coverage |
| D05 | low | balanced-rigidity boolean/body residue in `algebraic_asymptotic` |
| D06 | low | `mm_decouple` notes body / `R18HET5-12` stale Alt3-open wording |
| D07 | low | `spectral_exotic2` notes body and one results string retain K1=6/phi_K=3 |
| D08 | low | 1 live manifest self-hash mismatch + 134 audited-target drifts |
| D09 | low | 7 lanes with bare numeric claim ids; 19 conditional statuses flattened to proved |
| D10 | low | manuscript Section 4.7 N=16 box "open [6,8]" contradicts Section 4.8 |
| D11 | low | `ca_memory3` notes selected-row `W(Q)` column mislabelled (lists 2k) |
| D12 | info | OA3 `{1,2,...,2^n}` ambiguous; exact degree set is `{2^j:0≤j≤n}` |
| D13 | info | unrefereed/AI-generated/2026 provenance caveats carried |
| D14 | info | audit snapshot registers (reconciliation/source_novelty2) now stale vs head |

Recommendations are in `results.json.recommendations`; no target file was
edited, only findings routed.

---

## 3. Verdict ledger counts

20 verdicts: **12 confirmed, 3 qualified, 4 refuted, 1 open**.  Refuted
entries: V03 OA3 unit-I parenthetical; V09 MMAS2 order-8 matched-profile
claim; V18 committed audit-lane failing results/tests; V19 stale root-doc
counts.  Confirmed entries include OA3 determinant/dual/all-n, CRM, MF4, MMH,
MMAS2 GR/Qbar/padding/chains, CM3, GC2, majorization/Alt3/targets/balanced
rigidity/SPX2, and the residue ledger.  No main promoted theorem of the
audited targets is refuted; the order-8 matched-profile error is a subclaim
of MMAS2-09 that does not affect the GR/Qbar formula, endpoints, padding
correction, or unconditional chain inequalities.

---

## 4. Open ledger and residual risks

* `omega>2`; exact coherent `Q~(T_trivial), Q~(T_pauli)` in `[9/2^{4/3},4]`;
  exact `Q(M_m)` (m≥5), `R(M_3)`, `R(M_4)`; exotic spectral points and
  M-equality questions; CA layout-free operational cost / exhaustive b≥3
  partitioned classification.
* Not rebuilt in-lane to keep runner <60 s: direct PT rank for `A4_nontriv`
  and 512-realified `Z4Z4_wi` (formula verified via 7 small direct records
  and all 14 committed block/PT values); exhaustive 4096 M2 projection scan
  (witness P verified; committed count 2520 recorded); periodic b=2 state
  counts (affine 24=AGL(2,2) verified; counts read from committed certificate);
  full 16-format Koszul cap catalogue (4 small formats + closed form n≤6).
* Symbolic theorem proofs (CRM-1/2, MF4 classification, CM3 delay/permutive,
  GC2 projective orthogonality/determinant theorem) are audited structurally
  and via small exact certificates, not formalized.
* Snapshot at base `ea9e198`; later integration changes counts/hashes/text.
  Unrefereed 2025–2026 preprints and AI-generated Hexagon note remain
  caveated.  No priority, novelty, quantum/SR/physics, biological/agency or
  completed-theory claim is made.

---

## 5. Reproduction and hashes

```
python3 -m experiments.round18_heterodox7.run_all
python3 -m pytest -q tests/test_round18_heterodox7.py
```

Runner writes canonical `data/results.json` and `manifest.json` with
`results_sha256`, `results_bytes`, owned source hashes and test hash.  At the
committed files the runner reports 14/14 checks passed, 0 failures, verdict
counts `{confirmed: 12, qualified: 3, refuted: 4, open: 1}`, discrepancy
severities `{medium: 4, low: 7, informational: 3}` (exact hash/bytes are in
`manifest.json` and in the final report).
