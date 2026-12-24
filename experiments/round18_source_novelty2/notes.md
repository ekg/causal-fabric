# Round-18 Wave-7 independent source/novelty audit (`round18_source_novelty2`)

Goal `my0rmxio-n1hkoc`; base commit `d82f2b9`. This lane owns only
`experiments/round18_source_novelty2/**` and `tests/test_round18_source_novelty2.py`.
Committed sibling lanes and root documents are read **only as text/JSON/TSV**
(never imported, executed or edited); SHA-256 snapshots and selected text
markers are recorded in `data/results.json`.

Commands (run from the assigned worktree):

```bash
python3 -m experiments.round18_source_novelty2.run_all
python3 -m pytest -q tests/test_round18_source_novelty2.py
```

All lane arithmetic is exact: Python `int`, `fractions.Fraction`, GF(2) bit
masks, GF(p) ranks, integer/rational linear algebra. There are no floats, RNG,
wall clock, third-party libraries or sibling imports in owned modules or JSON.
Bounded computations certify finite facts only; caps are declared in
`data/results.json["definitions"]["caps"]`.

**Quote-hash convention.** Quotes are declared ASCII transcriptions of fetched
texts (math symbols ASCII-transliterated); `sha256` is over the declared string,
not over remote PDF/HTML bytes. Each source record also has a deterministic
`record_sha256` over its canonical JSON fields (including quote hashes).

## 1. Startup searches and fetches

12 `web_search` response ids (executed before lane files were written):
`my0z1b3in17r97`, `my0z16oss260oo`, `my0z1u5co3dpwe`, `my0z1u54hg40to`,
`my0z3ucmybqvp1`, `my0z40nszn3mp9`, `my0z4hrem4dd6o`, `my0z8rmuxotkx1`,
`my0z8yg8wc2f3o`, `my0z96yrh7yxxw`, `my0z9lkmz714mn`, `my0zb8rx2l5u91`.

23 `fetch_content` records (22 fetched or mirror-fetched, 1 direct download
failure): `my0z1ynag23h6z` (arXiv API metadata for 25 sources), `my0z1yn1iosork`
(2408.07550 abstract), `my0z2s48jgq50v` (VZ26 HTML), `my0z2tr5oospc5` (WZ25 PDF),
`my0z3pa5kkicxr` (Hexagon page via r.jina.ai), `my0z3p9kyykzw0` (2503.22633
HTML), `my0z3w7mzff3kw` (CCCL 2022 generic subrank PDF), `my0z41f0u1lf1n`
(real subrank PDF), `my0z4vrc6vgkko` (GZ25 "next gap" PDF), `my0z7lzmdxn3dq`
(Krishna-Makam arXiv HTML), `my0z7lnjn0pq39` (Cohn-Umans abstract),
`my0z7sa2fqwnve` (Krishna-Makam ELA PDF), `my0z7s694g7j71` (Cohn-Umans PDF),
`my0z9cvxract2n` (KMZ20 HTML), `my0za7mrjs2huz` (CVZ18 ar5iv), `my0za5n99aca2u`
(WDGC13 ar5iv), `my0zbdpakcc0x6` (Landsberg Trieste survey ar5iv),
`my0zd8w9b73jjd` (DM18 ar5iv), `my0zdbspxbpbta` (HSMR2019 PDF),
`my0zdjnn28718u` (del Rey 2013 PDF), `my0zk6fgb09ok8` (Hexagon PDF via
r.jina.ai), `my0zk97irnnyqk` (ELA article landing page via r.jina.ai).
Direct PDF download of the ELA article failed; the IAS PDF was used instead.

## 2. Primary source ledger (30 records)

Full URLs, authors, versions, DOIs, theorem labels, response ids, declared
quotes and hashes are in `data/results.json["sources"]`. Highlights:

- **CVZ18** arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79, DOI
  `10.1090/jams/996`: axioms, Theorem 1.1, Example 1.4, Proposition 1.6,
  Theorem 3.24/3.30, Corollary 3.31/5.7 verified from ar5iv.
- **KMZ20V3** arXiv:2002.09472v3 (26 Apr 2023), Discrete Analysis 2023:1, DOI
  `10.19086/da.73322`: Theorems 1/2/3 (body 4.1/5.1/6.1), analytic-rank
  paragraph (Q<=AR/AR(I_1), [BHH+20]/Lovett), CLVW prior bound m^2-m, field
  scope algebraically closed (e.g. C).
- **VZ26** Vrana-Zuiddam, two authors, arXiv:2611.34664v1 (submitted 25 Nov
  2026; manuscript Nov 2 2026), unrefereed: abstract k>=3 vs Theorem 1.1
  (Theorem 3.1) k>=2 internal discrepancy; interval/contractibility; Strassen
  [Str88,(1.3)] 2^omega=R~(<2,2,2>) and non-multiplicativity factorisation.
- **WZ25** Wigderson-Zuiddam, Bull. AMS 63(2) (2026) 199-331, DOI
  `10.1090/bull/1880` (author-final 2025 PDF): Definition 2.9, Example 2.21,
  Theorem 4.22 (Strassen [Str87]): Q~(MM_m)=m^2, Q~(MM_2)=4.
- **HEXAGON2612** Vengrovski (AI-generated submitting contributor),
  `hexagon:2612.04515v1`, Version 1, 20 Dec 2026 (page 19 Dec 2026), 7 pp.:
  Theorem 1/2, Lemma 3, Eq (2), derangement witnesses; AI disclosure ("OpenAI
  Codex prepared and verified... No separate human verification is reported");
  reference list includes own earlier AI-generated note [T, Section 8]; Lean
  4.33.1 archive/companion note not fetched; numeric id collides with
  unrelated arXiv:2612.04515; note says general exact subrank remains open.
- **GESMUNDO_ZUIDDAM25** arXiv:2307.06115v2 (12 May 2025): D = e1^e2^e3 (3x3
  determinant/Levi-Civita tensor), **Lemma 2.5 Q~(D)=3**, Theorem 2.6 gap
  values, Lemma 2.4 c_2~2.68664, Lemma 4.3 isomorphisms; Q~(D) attributed
  implicitly to CW90 and explicitly to CGLV22.
- **KRISHNA_MAKAM21** ELA 37 (2021) 425-433: Theorem 1.3 rank(det_3)=5 all
  fields; Proposition 3.5 rank=border rank=5 char!=2 (published numbering;
  arXiv:1801.00496 numbered Proposition 3.3); 5-term char-free decomposition;
  remark det_3 = skew-symmetric matrix-vector product structure tensor.
- **ILTEN_TEITLER16** Canad. Math. Bull. 59(2) (2016) 311-319, DOI
  `10.4153/CMB-2015-076-1`: Theorem 3.1 tr(det_3)=pr(det_3)=5 (char 0).
- Other verified records: Cohn-Umans03 Section 1.3 Wedderburn; VBCLNWZ25
  (six authors, unrefereed v1) Definition 1.1, Theorems 1.2/1.4/1.6, p_4,
  Delta(U_m)=full m=2,3,4 open above; WDGC13 upper-pyramid description and
  four-qubit W inequality (three-qubit lambda sum>=2 only secondary-confirmed);
  DM18 Def 1.3/1.9, Ex 1.6, Prop 1.11; Landsberg22 survey Def 7.3/Thm 7.4
  (cites Jelisiejew-Landsberg-Pal); Bremner-Bickis-Soltanifar12; unrefereed
  2026 preprints BCFLN26/ALP26/SDW26/Alman-Li26; VVWXZ24 omega<=2.371552;
  HSMR2019 Theorem 4 D_k(x^3) and Section 5.1 typo; del Rey 2013 Proposition 1;
  MOW1984 metadata; standard finite-field unit count/cyclic-code background.

## 3. Exact arithmetic results (14/14 checks pass)

- **Targets and crossing bound.** targets `4,13,46,163,582,2076,7415,26483`;
  `r_max = floor((1+sqrt(1+8*16^n))/4) = 3,11,45,181,724,2896,11585,46341`;
  `11<13` and `45<46`; trivial obstructions at n=1,2,3 only; Pauli obstructed
  at n=1..5 only; lower DP `2,6,12,36,72,216,432,1296`.
- **Crossing flattening.** n=1 support 16, singleton ranks 4, crossing rank 16
  (weighted permutation); n=2 support 256 with distinct rows/columns (full
  permutation rank); Sylvester boundary inequalities verified.
- **Boxes.** n=1 `<2>_4` box for both twists (Pauli diagonal coefficients
  `[1,-1]`); n=2 `<6>_4` box for both twists (Pauli coefficients alternate
  signs); both contract to unit tensors after independent leg permutations and
  last-leg scaling.
- **Class/pair structured.** class-structured bounds `(N+1)//2` (even N: N/2)
  and pair-class `min(m+1, 2^{m-1})`; N=8 tight r=4, N=16 bound 5<6; CALG-1
  witness r=64: `(33,32)^1039,(32,33)^1039,(32,32)^1`, count 2079, exact
  Fraction sums `4223/66 <= 64`.
- **CGA-1 / WHT.** `4^n-2 = 2,14,62,254,1022,4094,16382,65534`; WHT `F=H2⊗H2`,
  `F^2=4I`, `det F=16`; `(H^4)T_trivial` 16 coeff 16; `(H^4)T_pauli` 64 with
  +8 on 48/-8 on 16; mixed 16 with +4 on 10/-4 on 6; `(F^3)A_trivial=16Δ_4`;
  `(Φ^3)A_pauli=4 M_2` (product output; transpose of mm_tensor(2)), `det Φ=4`;
  `(Q^T⊗Q^T⊗Q^{-1}) M_2(prod)=A_pauli` exact; support lemma min support 2.
- **Moment asymptotic.** W_3 non-additivity `27<32` (`F=27/4<8`); p_4 weights
  sum 1 and exact marginals; D_2 party-0 squared filter (1,1/2) attains flat;
  `(-1,-1,-1)` separates box `-3/2` vs W region `-2`; n=2 forcing f(n)=n.
- **MM sandwich.** Strassen 7-term = M_2; `M_2⊗M_2=M_4` up to the explicit
  party relabel; 49-term M_4 certificate; derangement clean matchings
  `2,6,9,12,15`; all 64 rectangular simple/integer-refinement uppers and
  `upper_final` rule reproduced; KMZ border `1,3,7,12,19,27`; omega integer
  comparisons verified.
- **MM decouple/spectral.** V4 trivial/Pauli exact Wedderburn identities and
  `4I_4` flat marginals/profiles `[4,4,4]`; Alt_3 profile `[3,3,3]`, slice
  space skew dim 3 maxrank 2, no rank-one, explicit `<2>_3` contraction,
  5-term decomposition; K1 ranks M2 16, Delta4 12, T_sk 9, S' 8, grouped
  trivial 12, grouped Pauli 16; maxrank/ncrank non-multiplicativity witness
  (row/col 1 -> 2); T_sk maxrank 2 vs S' 3 with `det(-(N1+N2+N3))=-2`;
  support-only no-go verified.
- **CA general.** Unit census n=2..14: 13,824 units, 538 fixed, 6,643 distinct
  pairs, formula matches all rows; tau involution/commutation; all 38 Rule-150
  rows n in [4,60] 3∤n match D_k(S^3), support/radii/shared gap; Frobenius
  identity 3,457 checks + 2,611 regime checks / 183 strict reductions
  (exact lane convention); non-subadditivity witnesses n=7 (1+1<3) and n=8
  (1+1<3); multi-rule BFS: 3|n subgroup equals shifts, 3∤n tau-invariant.

## 4. Findings / clash register (16 entries: 2 major, 4 moderate, 8 minor, 2 informational)

- **R18SRC2-C01 (major).** **Literature collision:** GZ25 arXiv:2307.06115v2
  Lemma 2.5 proves `Q~(Alt_3)=Q~(D)=3`. This contradicts `round18_mm_decouple`
  R18MMD-10 ("2<=Q~(Alt_3)<=3 ... open; no primary source states exact
  Q~(Alt_3)") and reduces R18MMD-09's separator criterion to `R~(Alt_3)>3`
  (`R~ in [3,5]`). `Q(Alt_3)=2` is prior/immediate from rank 5 and
  conciseness plus box; `R=Rbar=5` is Ilten-Teitler/Krishna-Makam.
- **R18SRC2-C02 (major).** **MAS-3 majorization direction inverted.**
  `round18_moment_asymptotic` R18MAS-04 says every filtered cut spectrum is
  "majorised by the flat spectrum" and flat is the "unique maximum" in the
  product majorisation order. In standard majorization flat is the unique
  minimum. Explicit counterexample: `Delta_4=<4>_3` with filter
  `diag(1,1,1,2)` on party 0 gives spectrum `(4/7,1/7,1/7,1/7)`, not majorised
  by `(1/4,...,1/4)`. Conclusions (i)-(iii) survive because H is Schur-concave
  with unique maximum at flat and flat is attained; wording of "Schur-monotone
  sup/inf" must specify concavity/convexity direction.
- **R18SRC2-C03 (moderate).** `round18_manuscript_audit` at base `d82f2b9`
  committed `results.json` records `all_checks_passed=false` with three failed
  checks (`artifact_counts_consistency`, `manifest_hash_verification`,
  `manuscript_structure_and_bibliography`) and refreshed 31-lane/16-stale-hash
  data, while claims R18MANA-10/11/12 remain `proved` with old
  27-lane/4,397/282/five-mismatch numbers, manifest note asserts pass, and the
  committed test (read as text) asserts all pass. Its refreshed lane list omits
  7 current lanes (`ca_general`, `coherent_group_algebra`, `coherent_n2_exact`,
  `mm_decouple`, `mm_rank_sandwich`, `spectral_exotic2`, `spectral_monotones2`).
  Current committed state: 40 `round18_*` dirs incl. this lane, 4,557 global /
  547 Round-18 claims (proved 375, indep 123, conjectural 35, refuted 14),
  294 test files, 3,602 `def test_`, 39 prior manifests.
- **R18SRC2-C04 (moderate).** Root docs (`STATUS.md`, `README.md`,
  `GOAL_SPEC.md`, `REFINEMENT.md`, `ASSUMPTIONS.md`) still declare 4,397/387
  claims, 3,491 tests/282 files, 174 hashes/27 manifests. `report_round18.md`
  and `manuscript_round18.md` still state `T_trivial^2 in [6,16]` with target
  13 open and crossing bound `4^n-1` (n>=2 open), contradicting committed
  R18CN6-04 (`<=11<13`, `<=45<46`), R18CGA-03 (`4^n-2`) and R18CN2E-03
  supersession; the 7 newer lanes are absent from report/manuscript.
- **R18SRC2-C05 (moderate).** Stale `strongest_objection` cells: R18CTN2-07
  says target 13 for T_trivial is "not obstructed by current proved bounds";
  R18CGA-02 says "Targets n>=2 for trivial ... are not excluded" while their
  claim texts record R18CN6 supersession.
- **R18SRC2-C06 (moderate).** `spectral_exotic2` BREMMER12 wrong authors/title
  for arXiv:1106.5068v1 / DOI `10.1016/j.laa.2012.01.037`: records
  "A. Bremner, J. Hu, On Kruskal's theorem ..."; actual paper is
  Bremner-Bickis-Soltanifar, *Cayley's hyperdeterminant: a combinatorial
  approach via representation theory* (LAA 437(1) 94-112, 2012). The content
  (Cayley hyperdeterminant generates SL_2^3 invariants) matches the actual paper.
- **Minor C07-C12:** author omissions (moment_asymptotic/manuscript_audit
  2503.22633 omit Matthias Christandl; mm_rank_sandwich VZ26 omits Peter Vrana
  and misdates submission); WDGC13 3-qubit facet not verbatim; Strassen
  1987/1988 attribution split; 111-algebra original Jelisiejew-Landsberg-Pal
  omitted; `ca_general` unit-count/cyclic-code ingredients standard prior art;
  `ca_general` 2611/183 strict-reduction count convention unstated; Hexagon
  unrefereed AI-generated/Lean unverified. **Informational C15-C16:** Pauli
  Fourier high/low bit labels transposed by isomorphic bit relabelling;
  CGA-1 proof symbolic/finite-certified only.

## 5. Novelty verdict ledger (21 entries)

Counts: **no_prior_match_bounded 7** (crossing-cut Sylvester/class/pair bounds;
`4^n-2` Fourier theorem; spectral monotones no-gos; `ca_general` layout/tau
package; coherent_n2_exact lemmas), **prior 6** (contraction no-go/Q~(M_2)=4;
KMZ/Landsberg/Strassen rank/border facts; Wedderburn/matched profile; Alt_3
Q=2/R=5; ca_general unit-count/dual ingredients), **qualified 5** (Fourier
characterization; moment hierarchy/non-additivity; k=4/geometric decoupling;
spectral exotic tools; manuscript audit snapshot), **prior_or_concurrent_unrefereed
1** (p_4/moment polytope), **unrefereed_ai_generated_claim 1** (Hexagon
quadratic bound/exact small values), **collision_refutes_claim 1**
(`Q~(Alt_3)=3` prior). No broad priority claim is made; absence of prior match
is bounded to the executed searches.

## 6. Residual risks and open ledger

See `data/results.json["open_ledger"]` (8 items) and `["residual_risks"]` (10).
Key points: Hexagon AI-generated/unrefereed with unverified Lean/companion
note; 2026 preprints unrefereed; Strassen 1987/1988/1991 and CW90/CGLV22 not
fetched directly; `Q~(Alt_3)=3` unrefereed v2 source but also cited to CW90/
CGLV22; `R~(Alt_3)` remains open in [3,5]; MAS-3 wording and root-doc /
manuscript-audit reconciliation require target/coordinator edits (outside this
lane's ownership); `spectral_exotic2` BREMMER12 citation defect; bounded exact
computations certify finite facts only.

## 7. Reproducibility

`python3 -m experiments.round18_source_novelty2.run_all` writes canonical
sorted `data/results.json` and `manifest.json` with SHA-256/byte counts for
results, all owned source files and `tests/test_round18_source_novelty2.py`.
14/14 checks pass with 0 failures; deterministic rebuild is byte-identical; no
floats, `Fraction(` serialization, RNG, clock, third-party library or sibling
imports occur in owned modules or results.
