# Evidence Record — Spontaneous Organization Round 1 Synthesis

Date: 2026-12-31. Fresh synthesis worker. Additive record only; no lane file,
orientation, program brief, Stage-1 file, or frozen prior tree was edited.
No commit; no staged files (`git diff --cached --name-only` empty).

## 1. Files written by this synthesis

| path | lines | sha256 |
|---|---:|---|
| `notes/spontaneous_organization/SYNTHESIS_ROUND1.md` | 1143 | `208d7011d4f9f0b92ed2640dacf1d822f495b57676cb69eb082f4ea94e84c3f6` |
| `notes/spontaneous_organization/STATUS.md` | 96 | `8afd264753f81404e702fb8c628850f06e5c179b64c948892a470008e3bff19f` |
| `notes/spontaneous_organization/dispositions.md` | 80 | `efd4562e9a696e24cc1b267086a62ad19e45e5ed9af38d8fd031136de58f5bcc` |
| `notes/spontaneous_organization/claims.tsv` | 44 | `12afd5dcabb84786745b413f2588962e15a0430e7463ade8a5262ba40376c912` |
| `notes/spontaneous_organization/discoveries.md` | 217 | `243ae263872002d72f08f927c10188f45f0b5e50ab7c6cfb361def8de0cda5cb` |
| `notes/spontaneous_organization/theorem_map.tsv` | 42 | `8bfebf9d95501e4abbc7ae11562b2967638e23e882d386abbd322af95b10ad88` |
| `notes/spontaneous_organization/evidence_record.md` | 329 | self-hash omitted by construction (final observed hash before this line update `293b3cae5d6b3ce694fd03cfedb1b30c930b7dae67a1c2ad2e9a7b4b9778b54e`) |

Note: `SYNTHESIS_ROUND1.md`, `STATUS.md` and `evidence_record.md` were edited
to incorporate the concurrent `ADVERSARIAL_REVIEW_ROUND1.md` and
`hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md`; hashes above are the final
observed values at this record's creation (before only this hash-table update).
`claims.tsv` has 9 fields on all 44 lines (header + 43 claims);
`theorem_map.tsv` has 9 fields on all 42 lines (header + 41 rows).

## 2. Read-only inputs inspected

Mandatory set read in full or in relevant complete sections:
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

Concurrent extra files read: `notes/spontaneous_organization/ADVERSARIAL_REVIEW_ROUND1.md`
(created 17:53 by another worker; read-only, not edited by synthesis). Its
findings are incorporated in the seven synthesis files.
`hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` (created 17:57, 833 lines) was
read in sections 1, 2 and 6 for consistency with the team1/team2 map and
proposes provisional canonical readings C-L1..C-L7_+; it is not in the original
mandatory input list and was not edited. `next_cycle/scheduling_theorem_plan.md`
(647 lines) and `next_cycle/self_maintenance_plan.md` (626 lines) were skimmed
at headings only (created 17:57–18:00).

`ADVERSARIAL_REVIEW_ROUND1.md` was written concurrently by another worker; it
states no experiments were re-run and no other file edited. It flags: B2
Definition 1.2/Lemma 1.1 global trace-independence unsoundness (blocker);
L7→L5 team1/team2 conflict; no operational necessity/self-necessitation test;
A/E/F/G missing protocol artifacts; D1 lower-bound artifact; E2 unverified
obstruction citations. Its claim that F's program note is absent is stale:
`notes/spontaneous_organization/programs/F_statistical_team1.md` exists
(17:49) and was read.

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
After edits: all lines `9` fields; `wc -l` claims 44, theorem_map 42.
The edit-tool initially rejected a malformed JSON call; retry succeeded; no
lane file touched.

### 3.6 Hashes

```
sha256sum notes/spontaneous_organization/SYNTHESIS_ROUND1.md STATUS.md dispositions.md claims.tsv discoveries.md theorem_map.tsv
```
Result: hashes in §1. Lane data hashes observed:
`b_scheduling/data/results.json d0d01482e1b367ecd380f232d517a9f66ef7ddf7c08551d06031062b7797fdd2`;
`c_self_maintenance/data/results.json 33d9f8a587fc7c2c84960de1646f9c5d59c43d7ebc5da8348827ddbd5b718def`;
`d_geometry/data/results.json f0bce4c1bca0f17a4e5564947b2ad7ff2735841012e8d4a02383d81511c2ef63`;
`d_geometry/data/verification.json af60302daed5770fd608175670138e87d84a76e7490a9e60ba9244da41aaf276`.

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
| B | path6 L5 10/80=1/8, L6 35/160=7/32; cycle6 L5 26/256=13/128, L6 212/624=11/32 (P_UE), 53/156 (P_UH), 63/184 (P_UC); path6 L5 32 classes (16×1,16×4; 4 goal), L6 32 classes (all×5; 7 goal); cycle6 L6 184 classes vs 32 endpoints; P_E L5 class mass 15/256 vs 1/256; TV(UE,UH)=7/20; b_min·p=14 path/176 cycle; T1(k) P_W→1/e, P_T=1/2^k, P_E=1/(k+1); full-action n=5 path P_UH=5/10471, P_UE=433/2240000, P_US=5/629856; fairness lasso + SCC 706/690; intervention 3/5 | `lanes/b_scheduling/{REPORT.md,data/results.json,data/fairness_walks.json}`; B TEAM2 T1–T8, Thm7.1 |
| C | K4 S4 24 perms 9,517,824 checks 0; C4 D4 order 8, 248,832 checks 0; P4 order 2, 16,416 checks 0; K4 single seeds 11,664 reachable/716 closed/min 2; ring restore 8/8, tree 7/7; k=4 1/70, k=8 1/1 unrecoverable; potential repair K4 3, C4 5, P4/2K2 None; all-actions all 3; K4 damage {0:2550,1:2760,3:54,unrec:288} vs all-actions {0:2550,1:3048,3:54}; n=3 K3 hit 0,1/6,1/6,29/126; all-inactive 1/3,1/3,5/9,5/9 | `lanes/c_self_maintenance/{claims.tsv,data/results.json,ORIENTATION.md,LITERATURE.md}`; C TEAM2 T1/T2 |
| D | 13 worlds formation 5, single 1, double 2, ablated 1/2, removal 7, triple-scaffold unreachable; single raw inert all 13; goal states n=8 path 3→complete 560; producer_sum star {6:210}→complete {14:560}; Q4≅torus Gray code; circulant16 balls (5,9,13) vs (5,11,15), m=8 boundary (4,6) vs (6,8); expander16 m=8 edge 6 vs grid 4/torus 8; n=64 cube_Q6 (15,16) vs torus8x8 (8,8), balls 7,22,42 vs 5,13,25; slopes 1.45/1.76/1.71 | `lanes/d_geometry/{FINDINGS.md,claims.tsv,data/results.json,data/verification.json}`; D TEAM2 Geo_O |
| E | chain(3) vs copies(3) cost 3: target4 cost 1 vs 3 (raw 4), novel {4} vs {2}, frontier +3 vs +1, bundle 4 vs 2; replication 64 states/max distinct 1; differentiation 46,656 states/novel 0; Mealy residual 4/296 traces L=10; retention breadth 1,3,6,10,15 vs 1..5, recovery up to k vs 1; rewire coverage (K−2)!/K^{K−1} (2/64,6/625,24/7776); random top 299/9000 and 1/300; fixed K=5 saturates; open family d=1..6 gain d | `lanes/e_cumulative/{claims.tsv,report.md,data/results.json}`; E TEAM2 |
| F | path6 L5 80/10, L6 160/35, 5 all-scaffold; termination ≤n; star goal 0 all n, totals 384·C(n−1,4), 3840·C(n−1,5); complete goal fractions→43/136 (L5), 45/88 (L6); cycle6 L6 53/156 vs 11/32; grid2x3 L5 43/260, 2123/12960, 107/648; h(1)=6139/23860, d*∈(1/4,1/2); complete E1 n=6=(120λ^5+144λ^4+90λ^3+40λ^2+15λ+6)/6; c=1/2 n=6 1705/486; scaling limits; star Jo exponent; stationary π(k≥3)=984503/38784503; thresholds drift 0.560881→0.624503 | `lanes/f_statistical/{results.json,README.md}`; `F_statistical_team1.md` R1–R11 |
| G | L1 non-increase; r≥2 quotient violations 240/4096; L2 0→1; duplication 675 increases/0 decreases; merging 28/96/132; static premium 0 (R=7→6); SSR 5, operational 6, lossless 9, replicated 14; fiber L1=1; parity L1=2^{k−1}, TC=1 bit; diagonal L1=m²−m, TC=log2 m; matroid exchange 40 violations; budget 45 vs 36 feasible, Pareto (3,3) vs (6,3),(3,6), premium 3 | `lanes/g_information/{README.md,data/results.json,data/sources.json}`; G TEAM1 G1–G6; G TEAM2 counterexamples |
| H | W0 47 reachable/27 bottom SCC; SF {a,b,c} vs WF {a,b}; COT orgs ∅,{c},{a,b,c}; repair 15/15,25/25,18/18 from 6 balanced buffers; all 27: 60/62, 84/89, 65/81; fatal 5c; W1 118/80, chain to {a,b,c,d}; W_loop unreachable {a,b}; H2 M0+ P 1−2^{-t}/1−3^{-t}, C1+ consensus, C2 index fail, C4 T not weak-fair | `H_foundations_team1.md` Props1–5; `H_foundations_team2.md` §§2–4 |
| Historical | No a.s.-terminating zero-error policy; α=0⇒β=1; sup=1 not attained for p≠1/2; p=1/2 max 1/2; Stage-4 p=1/4 values 1/2,1/2,3/4,3/4,27/32; Stage-5 majority n=15 131895783/134217728 | `HISTORICAL_CORRECTION_NOISY_PROBE.md`; `VERIFICATION_ROUND1.md`; Polyanskiy–Wu Thm7.7(a) p.95 (recorded), Bell–Rodgers Thm2.3 p.3/Cor2.10 p.9 (read) |

## 6. Verification scaffolding and residual evidence risks

- `VERIFICATION_ROUND1.md` reports (unblinded execution check): A 11 tests,
  B 16 tests + byte-identical prototype rerun, C 9 tests + SVG check,
  D 11 tests + 13 checks/8 tamper + SVG check, E 16 tests + verifier/figures,
  F 11 tests + 49 checks/15 tamper, G 11 tests + 16 tamper; total 85 pytest
  passed; Lean rc 0; preservation clean. This synthesis did **not** rerun these
  commands and does not treat the totals as a gate or conceptual audit. The
  note itself reports A/F/G missing protocol artifacts, F mutating during
  verification, and D manifest `.pytest_cache` entries; B scheduler_info ROOT
  depth caveat.
- `ADVERSARIAL_REVIEW_ROUND1.md` (concurrent, read-only) is a reviewer
  judgment, not an execution check; it explicitly did not rerun tests/compute
  numbers and accepts the corpus as calibration/boundary/synthesis with major
  revisions (B2 trace blocker, level crosswalk especially L7/L5, necessity
  test, missing artifacts, downgrade unblinded claims).
- **No staged files**; **no commit**; **no lane/frozen edits**.
- Residual risks: definitional ambiguity across team1/team2; unblinded lanes;
  supplied topology/potential/type ladders; finite-n extrapolation; missing
  trace-weighted probabilities; unverified E2 leads; read-status gaps in
  literature; no operational necessity/self-necessitation test; no justified
  endogenous law; no physical/quantum/gravity lift.
