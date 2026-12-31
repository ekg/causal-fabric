# Evidence Record — Spontaneous Organization Round 1 Synthesis

Date: 2026-12-31. Fresh synthesis worker. Additive record only; no lane file,
orientation, program brief, Stage-1 file, or frozen prior tree was edited.
No commit; no staged files (`git diff --cached --name-only` empty).

*Seventh-auditor sync note (later worker, 2026-12-31): **original agent read
compliance was not documented and is NOT relied upon**. The current synthesis
has been freshly revalidated by a worker who read `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, and `manuscript_necessary_fabric.md` in
full before reading any prior notes (this sync did so), then read the
corrected `programs/G_information_team1.md`, `programs/B_scheduling_team1.md`,
`programs/B_scheduling_team2.md`,
`hierarchy/{team1.md,team2.md,SYNTHESIS_AND_COUNTEREXAMPLES.md}`, the nine
permitted Round-1 notes files, and the G lane verifier/tests/run_all
read-only, with all retained claims rechecked against corrected
lane/hierarchy evidence. This sync corrected the scheduling probabilities,
the full-box TC criterion, the run-level GF vs event/site SF distinction, the
general binary-event KL bound wording, and G verification counts (verifier
PASS 29 tamper probes, pytest 15 passed, deterministic results SHA
`82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`, SVG SHA
`8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`). Only
the nine permitted notes files were edited (including `theorem_map.tsv`); no
lane code/data/notes, hierarchy note, program brief, orientation, Stage-1,
`next_cycle/*`, or frozen tree was edited. Prior records below are retained
as historical.*

*Prior correction-sync note (historical, later worker, 2026-12-31): this
record was then updated for the G uniform-TC identity/upper bound and L-shape
counterexample, path6 counts (L5 10/80; L6 35/160 goal, 125 fail, 160 terminal,
5 all-scaffold), and the finite fairness/bottom-SCC criterion (avoid-O path;
Model D). That prior sync edited eight permitted notes files; its G
re-verification is superseded by the current 29-probe/15-test run.*

## 1. Files written by this synthesis

*Hashes below are for the final seventh-auditor sync state; `evidence_record.md`
self-hash is omitted by construction.*

| path | lines | sha256 |
|---|---:|---|
| `notes/spontaneous_organization/SYNTHESIS_ROUND1.md` | 1314 | `97a39ceb0ef6ef4098bf004a03a2947052d6a91af80ddb9e9b164ff77e4cd55c` |
| `notes/spontaneous_organization/ADVERSARIAL_REVIEW_ROUND1.md` | 552 | `dbc08f81497a58ae63b547549fd2dcf8b406b5f4131a020a124195e9d1f08517` |
| `notes/spontaneous_organization/STATUS.md` | 176 | `17d303e59f27ad55e5f84db57a7471aa28ba1425616ad4e469e34b13451619a4` |
| `notes/spontaneous_organization/dispositions.md` | 93 | `09565b5900d0f0fc53a7a2e94bc2da0bec5dafb7c6f3e501f888c8e2fb3d7dfb` |
| `notes/spontaneous_organization/claims.tsv` | 45 | `98eec94bfae000663eff3b1bfd42ebd34e6a35aae5098fb0f589146e337644e9` |
| `notes/spontaneous_organization/discoveries.md` | 262 | `450d88b62d329546286053d09b5d62f093181963ccb90a653265ad1b58b5f2b6` |
| `notes/spontaneous_organization/VERIFICATION_ROUND1.md` | 125 | `1b1911e13c70b42d53cc12887f4b222635cef2176ee9cc68c1375aae08d058cd` |
| `notes/spontaneous_organization/evidence_record.md` | 450 | self-hash omitted by construction |
| `notes/spontaneous_organization/theorem_map.tsv` | 42 | `767796d99b7537973efa17d3079f2d8f0c5c56b5cd963388bf53732f94823266` |

Note: original synthesis wrote seven files; its hashes are superseded by the
seventh-auditor sync for the nine permitted notes files; see the §1 hash table
above for final line counts/hashes. `claims.tsv` has 9 fields on all 45 lines
(header + 44 claims); `theorem_map.tsv` has 9 fields on all 42 lines
(header + 41 rows).

## 2. Read-only inputs inspected

**Prior-round read record (historical only; original read compliance was not
documented and is NOT relied upon).** The original synthesis stated reading
the mandatory set in full or in relevant complete sections:
`AGENTS.md`; `DIRECTION.md` (full); `SPONTANEOUS_ORGANIZATION_PROGRAM.md`;
`notes/spontaneous_organization/orientation.md`, `protocol.md`,
`HISTORICAL_CORRECTION_NOISY_PROBE.md`, `VERIFICATION_ROUND1.md`;
`notes/spontaneous_organization/hierarchy/team1.md`, `team2.md`;
`notes/spontaneous_organization/programs/*.md` (A team1/team2, B team1/team2,
C team1/team2, D team1/team2, E team1/team2, F team1, G team1/team2,
H team1/team2); `notes/spontaneous_organization/literature/01`, `02`, `03`;
lane README/REPORT/FINDINGS/report/claims/dispositions/evidence/orientation/
LITERATURE files under `experiments/spontaneous_organization/lanes/`
(A README; B REPORT/claims/dispositions/evidence; C ORIENTATION/LITERATURE/
claims/dispositions/evidence; D README/FINDINGS/claims/dispositions/evidence;
E README/report/claims/dispositions; F README; G README); lane results JSON
inspected by Python (`a_homogeneous`, `f_statistical`, `g_information`);
`experiments/spontaneous_organization/lean/SpontaneousOrganization.lean`.
That record also says concurrent `ADVERSARIAL_REVIEW_ROUND1.md` was read;
`hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` was read in sections 1, 2 and 6;
and `next_cycle/scheduling_theorem_plan.md` (647 lines) and
`next_cycle/self_maintenance_plan.md` (626 lines) were skimmed at headings only.
It did not list `AUTONOMOUS_ORGANIZATION_AGENDA.md` or
`manuscript_necessary_fabric.md`.

**Prior correction sync's full reads (historical, later worker, before
editing).** That worker read in full: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`, and
`notes/spontaneous_organization/orientation.md`; also in full
`programs/G_information_team1.md`;
`hierarchy/{SYNTHESIS_AND_COUNTEREXAMPLES.md,team1.md,team2.md}`; the eight
Round-1 note files then present; both `next_cycle/*.md` plans; and
`g_information/{verifier.py,test_g_info.py,run_all.py}`. That prior sync did
not retroactively attribute reads to the original round. The prior
adversarial review flags B2 Definition 1.2/Lemma 1.1 global
trace-independence unsoundness (blocker), L7→L5 conflict, no operational
necessity test, A/E/F/G missing protocol artifacts, D1 lower-bound artifact,
and E2 unverified obstruction citations; its claim that F's program note is
absent is stale (`F_statistical_team1.md` exists and was read).

**Seventh-auditor sync full reads (this worker, before editing).** I read in
full `AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` first, before reading any prior notes; then
`SPONTANEOUS_ORGANIZATION_PROGRAM.md` and
`notes/spontaneous_organization/orientation.md`; then the corrected
`programs/G_information_team1.md`, `programs/B_scheduling_team1.md`,
`programs/B_scheduling_team2.md`,
`hierarchy/{team1.md,team2.md,SYNTHESIS_AND_COUNTEREXAMPLES.md}`; then all
nine permitted Round-1 notes files; and read-only
`g_information/{verifier.py,test_g_info.py,run_all.py}` plus G
`data/results.json`. I re-ran only G validation (verifier, pytest, two
deterministic `run_all.py` redirection runs); no other lane/Lean/test was
rerun. Original agent read compliance was not documented and is not relied
upon.

## 3. Commands run and exact observed results

All commands below were executed in `/home/erikg/causal-fabric` unless noted.
Outputs are quotes of exact observed lines/summaries; no tests were re-run by
this synthesis.

### 3.1 Directory/inventory and preservation

```
pwd; ls -la; ls -la notes/spontaneous_organization; ls -la notes/spontaneous_organization/programs; ls -la experiments/spontaneous_organization/lanes; ls -la literature; ls -la hierarchy
```
Result: repo root `/home/erikg/causal-fabric`; `notes/spontaneous_organization/`
initially had `hierarchy/`, `literature/`, `programs/`, `orientation.md`,
`protocol.md`, `HISTORICAL_CORRECTION_NOISY_PROBE.md`, `VERIFICATION_ROUND1.md`
(no synthesis files); `programs/` had A–H team notes (F team1 only); lanes
`a_homogeneous` … `g_information` present. Later `ls` showed
`ADVERSARIAL_REVIEW_ROUND1.md` (concurrent, 41597 bytes, 17:53).

```
git diff --cached --name-only | wc -l
```
Exact result: `0`.

```
git status --porcelain=v1 --untracked-files=all | head -50
```
Observed: pre-existing AO Stage-1 modifications (`experiments/autonomous_organization/...`,
`notes/autonomous_organization/...`, `.pi/.../discoveries/stage-1.md`) and
untracked successor files (`SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`experiments/spontaneous_organization/...`, `notes/spontaneous_organization/...`).
No lane/frozen file was modified by synthesis.

```
find experiments/spontaneous_organization/lanes -maxdepth 3 -type f | sort
```
Listed all lane files; confirmed G has no `prereg.json`/`manifest.json`/
`claims.tsv`/`dispositions.md`/`evidence_record.md`; A same; F same;
E missing `prereg.json`; B/C/D complete; H has no lane directory.

### 3.2 Documents and counts

```
wc -l notes/spontaneous_organization/programs/*.md notes/spontaneous_organization/literature/*.md experiments/spontaneous_organization/lanes/*/README.md ... 
```
Exact counts included: A_team1 628, A_team2 853, B_team1 29, B_team2 910,
C_team1 13, C_team2 671, D_team1 9, D_team2 576, E_team1 34, E_team2 9,
F_team1 553, G_team1 266, G_team2 14, H_team1 211, H_team2 379; literature
01 640, 02 229, 03 1011; B REPORT 486; D FINDINGS 367; E report 335.

### 3.3 JSON/lane status summaries (Python 3)

```
python3 - <<'PY' ... (JSON key and missing-artifact inventory) ... PY
```
Exact observed lines included:
- `F meta: None`; `F deterministic keys: ['baseline_counts_n5_12', 'choice_laws', 'disturbance_path4_reduced_goal', 'grid2x3_counts', 'min_goal_events_n6', 'n6_disruption_free_termination', 'path6_L6_terminal', 'rule_resource_threshold_variants_path6', 'saturation', 'scaling_polynomials', 'star_longest_simple_path_vertices']`
- `F contact keys: ['complete_critical_c1_log_scaling', ...]` (present)
- `G keys: ['catalog', 'definitions', 'diagonal_premium_zero_witness', 'exact_arithmetic', 'exhaustive', 'lane', 'proposed_theorems', 'round32_round34_audit', 'schema', 'spontaneous_organization_implications', 'static_premium_trivialization']`
- missing-artifact lines:
  `a_homogeneous missing: ['prereg.json', 'manifest.json', 'claims.tsv', 'dispositions.md', 'evidence_record.md']`
  `b_scheduling missing: []`
  `c_self_maintenance missing: []`
  `d_geometry missing: []`
  `e_cumulative missing: ['prereg.json']`
  `f_statistical missing: ['prereg.json', 'manifest.json', 'claims.tsv', 'dispositions.md', 'evidence_record.md']`
  `g_information missing: ['prereg.json', 'manifest.json', 'claims.tsv', 'dispositions.md', 'evidence_record.md']`
- A profile counts: `cycle|static_from_all0: 36`, `complete|static_from_all0: 36`,
  `cycle|frozen_homogeneous: 12`, `cycle|frozen_heterogeneous_no_spatial_order: 1`,
  `cycle|frozen_spatial_order: 10`, `cycle|active_heterogeneous_no_spatial_order: 11`,
  `cycle|active_spatial_clustering: 14`, `cycle|active_spatial_order: 24`,
  `complete|frozen_homogeneous: 13`, `complete|frozen_heterogeneous_no_spatial_order: 4`,
  `complete|active_heterogeneous_no_spatial_order: 55`.
- F `path6_L6_terminal`: `{"all_scaffold": 5, "goal": 35, "nonterminal_without_disruption": 0, "structure_histogram": {"scaffold=1,role=5": 5, "scaffold=2,role=4": 25, "scaffold=3,role=3": 50, "scaffold=4,role=2": 50, "scaffold=5,role=1": 25, "scaffold=6,role=0": 5}, "terminal_without_disruption": 160, "total": 160}`
- G `round32_round34_audit.static_snapshot`: layer totals
  `{"operational_lossless": 9, "operational_replicated": 14,
  "operational_unrestricted": 6, "static_snapshot_SSR": 5}`; observable class
  count 5; SSR lower-bound argument `n0,n1>=2` and `n0*n1>=5`, (2,2) fails,
  (2,3) witness passes.
- G `budget_region_geometry`: 91 budget rows; unrestricted feasible 45,
  Pareto `[[3,3]]`; lossless feasible 36, Pareto `[[6,3],[3,6]]`; 9-budget
  hole; nonconvex midpoint `(9/2,9/2)` excluded; premium peak/total 3 states.
- G `support_matroid_check`: exchange violations 40, independent sets 17,
  faces `[[0,3,4],[2,5],[1,5,6]]`, non-uniform.

### 3.3b Concurrent hierarchy/next-cycle artifacts

After the original mandatory reads, `ls -la hierarchy next_cycle` showed:
`hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` 63762 bytes / 833 lines (17:57);
`next_cycle/scheduling_theorem_plan.md` 44436 bytes / 647 lines (18:00);
`next_cycle/self_maintenance_plan.md` 56818 bytes / 626 lines (17:57).
Headings inspected with `grep -nE '^#{1,3} '`; hierarchy sections 1, 2, 6 read
with `sed -n`. The hierarchy note proposes C-L1 `Prep(I)`, C-L2, C-L3 a.s.,
C-L4 `FR_{γ,S}`, C-L5 strong SM, C-L5_loc M, C-L6 SE, C-L6_gw S, C-L7
behavioural Cap, C-L7_M nested M/ρ, C-L7_+ bridge; it flags Team 2 model E as
under-specified. These concurrent artifacts are recorded for parent
reconciliation, not treated as mandatory Round-1 inputs.

### 3.4 Lean inspection (read-only)

```
grep -nE '^(theorem|lemma|def|structure|inductive|abbrev) ' experiments/spontaneous_organization/lean/SpontaneousOrganization.lean
sed -n '960,1120p' ...
```
Observed key names/lines: `LocalEvent` 75, `LocalState` 82, `applyEvent` 91,
`runLocal` 99, `first_writer_necessity` 185, `accumulation_lower_bound` 202,
`repair_lower_bound` 234, `Independent` 246, `TraceEq` 358,
`runLocal_traceEq` 406, `LocalWorld` 420, `PlannerAchievable` 442,
`LegallyReachable` 446, `RobustReachable` 451, `SelfMaintaining` 458,
`SelfEnabling` 466, `no_total_hierarchy` 988, and `#print axioms` for
first_writer_necessity, accumulation_lower_bound, repair_lower_bound,
runLocal_indep_commutes, runLocal_traceEq,
W_indep_two_linearizations_one_causal_class, no_total_hierarchy. The last
section proves the non-total hierarchy conjunction
(`LegallyReachable ∧ ¬RobustReachable`; `PlannerAchievable ∧ ¬LegallyReachable`;
`RobustReachable ∧ ¬SelfMaintaining`; `SelfMaintaining ∧ ¬RobustReachable`;
`SelfEnabling ∧ ¬SelfMaintaining`; `SelfMaintaining ∧ ¬SelfEnabling`;
`RobustReachable ∧ SelfMaintaining`). `VERIFICATION_ROUND1.md` reports rc 0 and
standard axioms only; this synthesis did not rerun Lean.

### 3.5 TSV validation

```
awk -F'\t' '{print NR": "NF}' claims.tsv | sort | uniq -c
awk -F'\t' '{print NR": "NF}' theorem_map.tsv | sort | uniq -c
```
At the original synthesis: all lines `9` fields; `wc -l` claims 44,
theorem_map 42. Seventh-auditor recheck: `awk -F'\t' '{print NF}'
notes/spontaneous_organization/claims.tsv | sort | uniq -c` → `45 9`;
`wc -l` → 45 (header + 44 claims); `awk -F'\t' '{print NF}'
notes/spontaneous_organization/theorem_map.tsv | sort | uniq -c` → `42 9`;
`wc -l` → 42 (header + 41 rows).

### 3.6 Hashes

```
sha256sum notes/spontaneous_organization/SYNTHESIS_ROUND1.md STATUS.md dispositions.md claims.tsv discoveries.md theorem_map.tsv
```
Result: hashes in §1 (original synthesis; superseded for the eight edited files
by the sync hash table below; `theorem_map.tsv` unchanged). Lane data hashes
observed:
`b_scheduling/data/results.json d0d01482e1b367ecd380f232d517a9f66ef7ddf7c08551d06031062b7797fdd2`;
`c_self_maintenance/data/results.json 33d9f8a587fc7c2c84960de1646f9c5d59c43d7ebc5da8348827ddbd5b718def`;
`d_geometry/data/results.json f0bce4c1bca0f17a4e5564947b2ad7ff2735841012e8d4a02383d81511c2ef63`;
`d_geometry/data/verification.json af60302daed5770fd608175670138e87d84a76e7490a9e60ba9244da41aaf276`.

### 3.7 Seventh-auditor validation (G lane, read-only)

All commands executed in `/home/erikg/causal-fabric` with
`PYTHONDONTWRITEBYTECODE=1`; no lane/file was written. Commands run in this
sync:

```
PYTHONDONTWRITEBYTECODE=1 python3 experiments/spontaneous_organization/lanes/g_information/verifier.py
```
Exact result: `independent validation PASS (29 tamper probes, 29 caught, missed=[])`.

```
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/g_information/test_g_info.py
```
Exact result: `15 passed in 4.58s`.

```
# deterministic run_all in-process, redirected outputs (twice)
PYTHONPATH=/home/erikg/causal-fabric PYTHONDONTWRITEBYTECODE=1 python3 - <<PY
import pathlib
from experiments.spontaneous_organization.lanes.g_information import run_all as m
m.OUT=pathlib.Path('/tmp/g_check_N/results.json'); m.SVG=pathlib.Path('/tmp/g_check_N/lane_g_map.svg'); m.main()
PY
```
Both runs: results SHA-256
`82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`; SVG
SHA-256 `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`;
both byte-identical to committed files (`sha256sum` of committed
`data/results.json` and `visualizations/lane_g_map.svg` gave the same two
hashes). Prior G (11 tests/16 tamper probes) is historical and was not rerun;
the prior 85-test total and Lean rc0 were not rerun.

### 3.8 Sync hashes

See the §1 hash table above (final observed line counts and hashes after all
nine permitted notes edits; `evidence_record.md` self-hash omitted by
construction).

## 4. Web search and primary-source evidence

Mandated external literature use was performed with `web_search` and
`fetch_content`; snippets were treated as leads, and primary texts were
fetched/read where available.

### 4.1 Searches

`web_search` queries (responseId `mybv6xulslp9qh`):
1. "Polyanskiy Wu Information Theory Theorem 7.7 total variation min error
   Bayes 1 - TV"
2. "Kakutani 1948 equivalence infinite product measures Bernoulli orthogonal"
3. "Gouda Theory of Weak Stabilization Theorem 8 strong fairness finite state"

Search results provided theorem statements as leads; the following primary
fetches were used for load-bearing checks.

### 4.2 Primary fetches/reads

- **Gouda (2001)** primary PDF fetched/extracted (10 pages):
  https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf
  PDF text saved `/tmp/pi-web-pdf/the20theory20of20weak20stabilization.md`.
  Read: definition of weak/stabilization pp.115–116; strong fairness p.120
  ("for every transition (p,q), if state p occurs infinitely many times ...
  then transition (p,q) occurs infinitely many times"); **Theorem 8 pp.120–121**
  (finite-state weak stabilization to P ⇒ stabilization under strong fairness,
  with P closed). Exact URL/theorem/page recorded in synthesis Appendix A.
- **Bell & Rodgers (2023)** Kakutani exposition fetched/extracted (12 pages):
  https://www.math.mcgill.ca/atserunyan/Research_notes/Undergrad.2023S%20-%20Kakutani%20measure%20equivalence.pdf
  PDF text saved `/tmp/pi-web-pdf/undergrad2023s20-20kakutani20measure20equivalence.md`.
  Read: **Theorem 2.3 p.3** (equivalence iff `∏ρ(μ_n,ν_n)>0` iff
  `∑−log ρ<∞` iff `∑d²<∞`); **Corollary 2.10 p.9** (equivalent or
  orthogonal); Proposition 3.2 p.11 (Bernoulli product equivalence governed
  by `∑(α_n−β_n)²`); cites Kakutani (1948), Ann. of Math. 49(1):214–224.
- **Mossel, Neeman & Tamuz (2014)** ar5iv HTML fetched:
  https://ar5iv.labs.arxiv.org/html/1207.0893. Read: definitions of social
  types/automorphisms; Theorem (majority) and **Theorem 2.1** (graphs with
  small social type can fail aggregation with probability bounded away from
  0); Theorem 3.1 (aggregation bound in terms of smallest social type);
  Theorem 2.3 (expanders → unanimity). Used as corroboration of team2 A/lit 02
  social-type statements, not as load-bearing synthesis theorem.
- **Polyanskiy & Wu** textbook export fetched:
  https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf.
  Extraction reported 730 pages but returned only front matter/first 100 pages
  (responseId `mybv76lv39vrg5`); Theorem 7.7 p.95/Remark 7.8 p.98/§16.3 p.267/
  Theorem 16.4 pp.267–268 were therefore **not** directly re-read in this
  synthesis. Those exact locators are transcribed from
  `HISTORICAL_CORRECTION_NOISY_PROBE.md` §5, whose primary-source check is the
  load-bearing evidence; the current fetch is a partial read only. The
  `web_search` result independently described Theorem 7.7's `1−TV(P,Q)` and
  the Bayes-error halving distinction, but is a lead, not primary text.

### 4.3 Exact historical correction evidence (local primary record)

`notes/spontaneous_organization/HISTORICAL_CORRECTION_NOISY_PROBE.md`
(`ERR-SO-NOISYPROBE-01`) is the authoritative local erratum record. It lists:
- Frozen erroneous locations: `infinite_horizon_pomdp.py:53` and copies in
  `data/raw.json:13`, `data/results.json:17`,
  `visualizations/metadata.json:108`; the false clause is "a sequential
  confidence-threshold stopping policy attains almost-sure correct
  classification".
- Corrected theorem: full-support finite cylinders ⇒ no a.s.-terminating
  zero-error policy; `α=0 ⇒ β=1`; nondegenerate a.s. tests have both errors
  >0; `sup=1` not attained for p≠1/2; p=1/2 max 1/2; p=0/1 finite separation;
  randomized policies do not help (condition on seed; Fubini).
- Tail-event clarification: product measures mutually singular by SLLN
  frequency 1/4 vs 3/4 / Kakutani, but separating event lies outside every
  finite `F_n`.
- Finite values unaffected: Stage-4 p=1/4 table 1/2,1/2,3/4,3/4,27/32; Stage-5
  majority values n=1 3/4, n=3 27/32, n=5 459/512, n=7 3807/4096, n=9
  124659/131072, n=11 1012581/1048576, n=15 131895783/134217728; `NB5-02`
  valid as supremum only.
- Primary-source ledger in §5: Polyanskiy–Wu Theorem 7.7(a) p.95 eq(7.17),
  Remark 7.8 p.98, §16.3 p.267, Theorem 16.4 pp.267–268; Kakutani 1948;
  Wald 1945/1947; Tserunyan exposition Theorem 2.3/Corollary 2.10; Mayer
  arXiv:2411.18555 Thm5.1 (optional).
- No frozen file modified; erratum is additive.

### 4.4 Literature prior-art status (from literature notes 01–03)

Primary-read/qualified as recorded in the notes: Varela–Maturana–Uribe 1974,
Maturana 1975, McMullin & Varela 1997/McMullin 2004, Langton 1984,
von Neumann/Burks 1969, Sayama 1999, Bedau 1998, Banzhaf et al. 2016,
Holloway & Marks 2018, Hordijk & Steel 2004/2018, Steel & Hordijk 2018,
Vasas et al. 2010, Mossio et al. 2009, Montévil & Mossio 2015, Letelier et al.
2006, Di Paolo 2005, Krakauer et al. 2014/2020 (abstract/full as noted);
contact process/IPS primary results; distributed symmetry breaking primary
results; causal sets/intrinsic simulation/AIT/reconstruction/observer notes.
Read-status qualifications (abstract-only, secondary quoting, inaccessible
PDFs, pending primary checks such as Angluin 1980, Norris 1995, Gács 2001,
some E2 citations) are preserved, and no global novelty claim is made.

## 5. Key exact numbers quick reference (source files)

| Lane | Key exact values | Source files |
|---|---|---|
| A | 36 rules × n=4,5,6; 12 static from all-0; C_n 24/108 active spatial order, 14 clustering, 10 frozen spatial order; K_n 55/108 active heterogeneous, spatial_order=0; XX-stay C4/C6/C8 absorption times 7.0/22.8077/53.3627; noise melting spatial_order .4000→0, H_Q 1.0→.86483; S4/S2 orbit sizes (C5 `2n` one-defect) | `lanes/a_homogeneous/data/{search,scaling,experiment}_results.json`; `A_homogeneous_team1.md` T1–T6; `A_homogeneous_team2.md` Prop2.1–2.4/M1–M11 |
| B | path6 L5 10/80=1/8, L6 35/160=7/32 (word/event/site coincide); cycle6 L5 26/256=13/128 (word/event/site coincide), L6 word-uniform 212/624=53/156 vs enabled-event/site 11/32 vs class-uniform 63/184 (P_UE is 11/32, P_UH is 53/156); path6 L5 32 classes (16×1,16×4; 4 goal), L6 32 classes (all×5; 7 goal); cycle6 L6 184 classes vs 32 endpoints; P_E L5 class mass 15/256 vs 1/256; TV(UE,UH)=7/20; b_min·p=14 path/176 cycle; T1(k) P_W→1/e, P_T=1/2^k, P_E=1/(k+1); full-action n=5 path P_UH=5/10471, P_UE=433/2240000, P_US=5/629856; fairness lasso + SCC 706/690; intervention 3/5 | `lanes/b_scheduling/{REPORT.md,data/results.json,data/fairness_walks.json}`; B TEAM2 T1–T8, Thm7.1 |
| C | K4 S4 24 perms 9,517,824 checks 0; C4 D4 order 8, 248,832 checks 0; P4 order 2, 16,416 checks 0; K4 single seeds 11,664 reachable/716 closed/min 2; ring restore 8/8, tree 7/7; k=4 1/70, k=8 1/1 unrecoverable; potential repair K4 3, C4 5, P4/2K2 None; all-actions all 3; K4 damage {0:2550,1:2760,3:54,unrec:288} vs all-actions {0:2550,1:3048,3:54}; n=3 K3 hit 0,1/6,1/6,29/126; all-inactive 1/3,1/3,5/9,5/9 | `lanes/c_self_maintenance/{claims.tsv,data/results.json,ORIENTATION.md,LITERATURE.md}`; C TEAM2 T1/T2 |
| D | 13 worlds formation 5, single 1, double 2, ablated 1/2, removal 7, triple-scaffold unreachable; single raw inert all 13; goal states n=8 path 3→complete 560; producer_sum star {6:210}→complete {14:560}; Q4≅torus Gray code; circulant16 balls (5,9,13) vs (5,11,15), m=8 boundary (4,6) vs (6,8); expander16 m=8 edge 6 vs grid 4/torus 8; n=64 cube_Q6 (15,16) vs torus8x8 (8,8), balls 7,22,42 vs 5,13,25; slopes 1.45/1.76/1.71 | `lanes/d_geometry/{FINDINGS.md,claims.tsv,data/results.json,data/verification.json}`; D TEAM2 Geo_O |
| E | chain(3) vs copies(3) cost 3: target4 cost 1 vs 3 (raw 4), novel {4} vs {2}, frontier +3 vs +1, bundle 4 vs 2; replication 64 states/max distinct 1; differentiation 46,656 states/novel 0; Mealy residual 4/296 traces L=10; retention breadth 1,3,6,10,15 vs 1..5, recovery up to k vs 1; rewire coverage (K−2)!/K^{K−1} (2/64,6/625,24/7776); random top 299/9000 and 1/300; fixed K=5 saturates; open family d=1..6 gain d | `lanes/e_cumulative/{claims.tsv,report.md,data/results.json}`; E TEAM2 |
| F | path6 L5 10/80, L6 35/160 (125 fail; 160 terminal; 5 all-scaffold); termination ≤n; star goal 0 all n, totals 384·C(n−1,4), 3840·C(n−1,5); complete goal fractions→43/136 (L5), 45/88 (L6); cycle6 L5 26/256=13/128, L6 word-uniform 53/156 (212/624) vs enabled-event/site 11/32; grid2x3 L5 word/event/site 43/260, 2123/12960, 107/648 (goal/total 172/1040); h(1)=6139/23860, d*∈(1/4,1/2); complete E1 n=6=(120λ^5+144λ^4+90λ^3+40λ^2+15λ+6)/6; c=1/2 n=6 1705/486; scaling limits; star Jo exponent; stationary π(k≥3)=984503/38784503; thresholds drift 0.560881→0.624503 | `lanes/f_statistical/{results.json,README.md}`; `F_statistical_team1.md` R1–R11 |
| G | L1 non-increase; r≥2 quotient violations 240/4096; L2 0→1; duplication 675 increases/0 decreases; merging 28/96/132; static premium 0 (R=7→6); SSR 5, operational 6, lossless 9, replicated 14; fiber L1=1; corrected uniform-on-support TC `TC(E)=Σ_i H(p_i)−log2|E|=log2(|box(E)|/|E|)−Σ_i D_KL(p_i||Uniform(π_i(E)))≤log2(1+L1/|E|)`, equality iff marginals uniform on projections, uniform-support TC=0 iff full box; L-shape L1=1, TC=log2(3)−4/3=0.251629... vs log2(4/3)=0.415037... (old log-box equality/exponential-box claim refuted); arbitrary full-box weights TC=0 iff factorizes as marginals (product [[1/3,1/3],[1/6,1/6]] TC=0; non-product [[2/5,1/10],[1/10,2/5]] TC=13/5−log2 5>0; non-full-box support forces TC>0); parity L1=2^{k−1}, TC=1 bit; diagonal L1=m²−m, TC=log2 m; matroid exchange 40 violations; budget 45 vs 36 feasible, Pareto (3,3) vs (6,3),(3,6), premium 3; verifier PASS 29 tamper probes, pytest 15 passed, deterministic run_all SHA 82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5/8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3 | `lanes/g_information/{README.md,data/results.json,data/sources.json}`; G TEAM1 G1–G6; G TEAM2 counterexamples; re-verify in `VERIFICATION_ROUND1.md` |
| H | W0 47 reachable/27 bottom SCC; SF {a,b,c} vs WF {a,b}; COT orgs ∅,{c},{a,b,c}; repair 15/15,25/25,18/18 from 6 balanced buffers; all 27: 60/62, 84/89, 65/81; fatal 5c; W1 118/80, chain to {a,b,c,d}; W_loop unreachable {a,b}; H2 M0+ P 1−2^{-t}/1−3^{-t}, C1+ consensus, C2 index fail, C4 T not weak-fair | `H_foundations_team1.md` Props1–5; `H_foundations_team2.md` §§2–4 |
| Historical | No a.s.-terminating zero-error policy; α=0⇒β=1; sup=1 not attained for p≠1/2; p=1/2 max 1/2; Stage-4 p=1/4 values 1/2,1/2,3/4,3/4,27/32; Stage-5 majority n=15 131895783/134217728 | `HISTORICAL_CORRECTION_NOISY_PROBE.md`; `VERIFICATION_ROUND1.md`; Polyanskiy–Wu Thm7.7(a) p.95 (recorded), Bell–Rodgers Thm2.3 p.3/Cor2.10 p.9 (read) |

## 6. Verification scaffolding and residual evidence risks

- `VERIFICATION_ROUND1.md` reports (unblinded execution check): A 11 tests,
  B 16 tests + byte-identical prototype rerun, C 9 tests + SVG check,
  D 11 tests + 13 checks/8 tamper + SVG check, E 16 tests + verifier/figures,
  F 11 tests + 49 checks/15 tamper, G 11 tests + 16 tamper; total 85 pytest
  passed; Lean rc 0; preservation clean. In the seventh-auditor sync only G
  was rerun: verifier `PASS (29 tamper probes, 29 caught, missed=[])`, G
  pytest `15 passed in 4.58s`, and two deterministic `run_all.py` redirection
  runs reproduced committed results SHA-256
  `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5` and SVG
  SHA-256 `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`.
  Prior G (11 tests/16 tamper probes) and the prior 85 lane tests and Lean
  rc 0 remain prior verification results and were not rerun; no new combined
  total is claimed. The note itself reports A/F/G missing
  protocol artifacts, F mutating during verification, and D manifest
  `.pytest_cache` entries; B scheduler_info ROOT depth caveat.
- `ADVERSARIAL_REVIEW_ROUND1.md` (prior concurrent read-only review; retained
  with a sync addendum) is a reviewer judgment, not an execution check; it
  explicitly did not rerun tests/compute numbers and accepts the corpus as
  calibration/boundary/synthesis with major revisions (B2 trace blocker, level
  crosswalk especially L7/L5, necessity test, missing artifacts, downgrade
  unblinded claims).
- **No staged files**; **no commit**. This seventh-auditor sync edited only
  the nine permitted notes files (including `theorem_map.tsv`); no lane
  code/data/notes, hierarchy note, program brief, orientation, Stage-1,
  `next_cycle/*`, or frozen prior tree was edited. Pre-existing working-tree
  modifications in Lane G and hierarchy/program notes were made by other
  workers and left untouched.
- Residual risks: definitional ambiguity across team1/team2; unblinded lanes;
  supplied topology/potential/type ladders; finite-n extrapolation; missing
  trace-weighted probabilities; unverified E2 leads; read-status gaps in
  literature; no operational necessity/self-necessitation test; no justified
  endogenous law; no physical/quantum/gravity lift. Prior theorem_map TM-04/
  TM-05 residual is resolved in this sync. Non-permitted stale-string grep
  hits reviewed and judged non-stale: `programs/G_information_team1.md`
  correction record (quotes refuted universal TC claim and corrects it);
  `programs/B_scheduling_team2.md` (refutation of event-SF forcing; `no
  transfer` sentence; all-terminal counts);
  `hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` (`no transfer` sentences;
  all-terminal counts); `programs/F_statistical_team1.md` (all-terminal
  totals; total/goal count table with correct goal fractions);
  `programs/H_foundations_team2.md` (all-terminal, 125 goal-failing);
  `next_cycle/scheduling_theorem_plan.md` (GF definition). No non-permitted file asserts a stale reversed fraction, an
  identification of the cycle6 word and enabled-event values, a universal
  full-box TC overclaim, an event-SF closure claim, a trace-transfer claim,
  or a general-KL a.s. equivalence.
