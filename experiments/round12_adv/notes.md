# Round-12 lane C1 — `closure-adv` (independent replication and attack)

Owner: `round12-closure-adv`. Round: `12`.
Owned paths: `experiments/round12_adv/`, `tests/test_round12_adv.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round12_adv.run_all     # ~26 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round12_adv.py
```

All arithmetic is exact Boolean / integer / rational (`fractions.Fraction`) /
GF(p) (prime 1,000,000,007) plus SHA-256 over deterministic ASCII
serialisations. **No floating point, no random sampling, no wall-clock
dependence.** Every target Round-12 lane's `data/results.json` and the
committed Round-11 / Round-13 inputs are parsed as **data only**, with SHA-256
recorded in `results.json:target_provenance`. `ast_import_audit` verifies that
no target lane module is imported by this lane (`forbidden_count = 0`).

---

## 1. What was independently replicated / attacked

| target | verdict | independent evidence |
|---|---|---|
| A1 `closure_model` canonicalisation + Round-11 reconciliation + real-data `Phi` | **replicated** | 380 checks, 0 mismatches; 17 Round-11 collision records partition into 17 own canonical classes exactly matching A1's 17 collision classes; all 23 mapping rows field-consistent (115 field checks); registry/ID format checked; S01=S05 and q4/q30 absences reproduced; 544-table counts 96/238/210; 334 resolved count rows rank 7 / nullity 3; committed basis 1002/0 row checks; Rule-110 reflection rejected, Rule-54 mirror pair merged only when reflection is declared |
| A2 `rule110_closure` ether, closure rounds, status, witnesses | **replicated** | own p≤14 pure-shift census 32766 words / 32476 primitive / 36 hits / 5 orbits; selected `00010011011111` (p=14, L=7, s=10, signed −4) and 7-row phase formula; 30 species records structural checks 240/0; per-round count identities, conservation rank+nullity, status precedence and domain-escape witness recomputed; foreign width-59 escape witness and growing unresolved witness replayed directly; **all 544 committed Round-11 entries re-evaluated from scratch: 544/544 onset, 544/544 residual cells & span, 544/544 outcome class (including q,e,width of every rigid emergent), 210/210 unresolved last-window vectors — 0 mismatches** |
| A3 `panel_closure` + A6 `bench` classification | **replicated with cap-relative qualification** | 145 checks, 0 mismatches; A3 verdict precedence recomputed for all 13 rules; affine split `{0,60,90,102,170,204,255}` with nonlinear witness triples; Rule-184 exhaustive particle number 510 ring states / signed charge 336 checks, 0 failures; Rule-90 span sequence `2t+1`; Rule-54 reflection quotient 5→3 classes; A3 and bench verdicts differ exactly on Rules 22, 45, 54 (see D3) |
| B1 `sustained` Rule-110 seven-domain interface | **replicated** | piecewise ether row reconstructed from declared phases/cut positions; own initial-row hash matches (header `sustained`); period-4 displacement −2 recurrence 1997 checks / 0 failures; 4/4 deep spot hashes (t=3000, 10000, 50000, 100000) reproduced by direct evolution to T=100000; negative-control flip 575 gives 2 mismatch cells at t=1; 20 extended-sample entries replayed (40 checks/0 failures); cost arithmetic exact |
| B1 `sustained` Rule-54 regenerative collision + interacting long horizon | **replicated** | own bounded scan rediscovers 8 stationary w=12 q=4 d=0 species; filtering by declared alignments `[(1,1),(3,3)]` leaves 4; the recorded initial-row hash uniquely selects S12; direct evolution to T=10000: prefix 213/213 rows outside collision window match, first divergence t=32, all 9700 post-settle rows match prediction, 3/3 spot hashes match, final particles `L@14032, R@33941, R@33949` match, negative controls and cost arithmetic exact |
| B2 `conservation_bridge` | **replicated, one qualified audit** | 183 checks + 176 raw-spin field checks + 54 local-additive records + 27 open-block + 15 Sausedo checks, 0 mismatches; GF(2) n=3..12 and GF(3)/Q n=3..8 nullities match; exact de Bruijn local additive Q dims for targets k=1..8 and controls k=1..6, incl. four k=7,8 modular maximum-rank certificates; staggered n=8 trivial-only for all 8 rules; Rule-184 ring 8190 states + superposition 9548 checks 0 failures; Rule-110/54 table count & count+velocity nullities recomputed; Sausedo 76 zero / 4 extra inconsistent / 3 special α relations and ranks 15,16,17,16 plus 79+α generator reproduced. Sausedo velocity-moment audit (69/74) **not** reproducible from committed data (D6) |
| B3 `cybernetic` criterion | **replicated** | 83 checks, 0 mismatches; 64-model truth table, 110 implications, 15 valid / 95 refuted, exact verdict-count table (vacuous 64, strong 1, non-close 32, hierarchy 16, weak 2, undetermined 13); panel predicates/verdicts consistent for all 10 rules; suffcheck totals 396/34(1)/2259 reproduced; Rule-0/255 exhaustive 256 states, Rule-90 span 2t+1, Rule-204 identity+generator, C(14,3)=364, Rule-204 reflection merge, Rule-184 touching shock 82 cells at delta=1 vs 2 cells at delta=3 |
| B4 `hierarchy-growth` | **replicated with data limits** | 58 checks, 0 mismatches; 5 stored-edge DAGs recomputed node/edge/acyclic/depth exactly (Rule-110 53/87 depth 2; wider 55/75 depth 2; Rule-54 minimized 80/138 depth 4), unminimized DAG depth recomputed from parent sets; Rule-54 widths `[7,8,26,19]`, depths `[1,2,3,4]`; Rule-110 round-2 domain 544+2948=3492 and outcome sums; 4/4 B4 witness replays reproduce anchors, onset and rigid cycle; H-ALIAS-01 confirmed by static source inspection + algebraic witness |

Field-by-field cross-check totals are in `data/results.json:file_field_crosscheck_counts`;
`total_mismatches = 0`.

---

## 2. Discrepancies and qualifications (exact witnesses)

* **D1 — canonical species IDs are lane-local.** Seven exact kinematic-signature
  witnesses have different canonical IDs in different lanes:
  e.g. Rule-110 `(q=3,d=2,w=7)` is `R110-d0db176d2662` in A1/A2/A3 but
  `R110-5ae936beac9d` in bench/B3; Rule-54 `(q=1,d=−1,w=2)` is
  `R54-17802c6b1eaa` (A1/A2/A3) vs `R54-06ffd50da866` (B1) vs no match in bench;
  Rule-54 `(q=1,d=1,w=2)` is `R54-8f61ae9554d1` vs `R54-7b91305eb490` vs
  `R54-ce5410bab8b4`; Rule-54 `(q=4,d=0,w=7)` is `R54-2bc507f9e5c7` (panel/B4)
  vs `R54-7cd349a2ff77` (B1); Rule-184 `(q=1,d=1,w=1)` is `R184-d92e18594a01`
  vs `R184-52a8e2e4209f`. **Bare IDs must not be joined across lanes.**
* **D2 — A1 mapping omits Round-11 Rule-54 emergent `R54-N01`.** Round-11
  collisions contains `R54-N01` (q=4,d=0,w=7); A1's
  `collision_to_canonical` has no `R54-N01` entry (17 collision records mapped).
  Panel/B4 canonicalise it as `R54-2bc507f9e5c7`.
* **D3 — bounded verdict differences A3 vs bench/B3.** Rules 22 and 45 are
  `strong_closure` (empty interaction domain) in A3 versus `vacuous` in
  bench/B3; Rule 54 is `weak_closure` (p=4 temporal-cycle ether) in A3 versus
  `strong_closure` (p=8 pure-shift ether) in bench/B3. Each is exact within its
  declared caps/background family.
* **D4 — cross-round provenance in B1.** B1's Rule-110 certificate compares
  against committed Round-13 `domain_sim` row hashes. Our independent
  reconstruction from declared parameters reproduces the same hashes, so the
  certificate stands, but provenance is cross-round.
* **D5 — sustained schedule obstruction confirmed.** Neither B1 construction
  gives ≥2 collisions per recurrence block: Rule-110 interface has 0 events and
  is collision-free periodic; Rule-54 has exactly 1 prelude regenerative
  collision (`S12+L→L+R+R`, onset 32, settle 120) followed by collision-free
  separation through T=10000 (9700/9700 tail rows match prediction).
* **D6 — Sausedo velocity-moment audit qualified.** The printed Table 2/3/4 and
  Eq. (3) arithmetic is independently reproduced, but the 69/74 velocity-moment
  violations depend on Martínez et al. 2007 Table 2 speeds absent from
  committed data.
* **D7 — H-ALIAS-01 source-level.** Static inspection of A1
  `language.decomposable_species` shows no rule/background guard; algebraic
  witness: Rule-54 `R54-S01` `(q1,d−1,steps[-1],width2,{0,1})` equals shifted
  union of two Rule-184 `R184-S01` particles `(q1,d−1,width1,{0})` at offsets
  0,1. A1's function was not executed (fresh-code rule).
* **D8 — B4 unminimized DAG stores no edge list.** Only node/edge counts are
  declared (20/36); depth sequence and roots were recomputed from
  `parents_first_discovery` (max depth 2, 3 roots).

---

## 3. Declared caps / finite scope of this lane

* Own pure-shift census `p ≤ 14` (Rule 110); own stationary w=12 Rule-54 scan
  over all supports of span ≤ 12 at 4 anchor residues on a 160-ring.
* Direct collision replay: all 544 committed Round-11 Rule-110 entries on
  N=980, T=220, residual window 90, `q_max=30`, `span_max=80`, `min_checks=15`.
* A2 round-2 (15,798 keys) and B4 round-2 (2,948 new keys) are checked by
  arithmetic, status recomputation and direct external-witness replay only; not
  all pair keys were re-evaluated.
* B2 local additive Q: exact constraints via de Bruijn cycle basis over
  GF(1,000,000,007); targets k=1..8, controls k=1..6; staggered direct ring n=8
  k=1..4; open-block n=4,6,8 k=1..3.
* B1 Rule-110 direct evolution to T=100000 (N=1120); B1 Rule-54 direct
  evolution to T=10000 (N=48000).
* Bounded finite certificates never establish asymptotic/unbounded claims.

---

## 4. What is *not* established (open risks)

* No unbounded-hierarchy / universal non-closure theorem is proved or refuted;
  only the finite-cap results of the target lanes were replicated.
* A2/B4 round-2 collision tables were not exhaustively re-simulated; a targeted
  adversarial sample of witnesses and all 544 base rows were.
* B2's Rule-110/54 species-template alignment-independent density image-rank
  claims were not re-solved from scratch; only the microscopic searches and
  table linear algebra were independently recomputed.
* Sausedo–Solorio PDF transcription was not re-read; only the embedded data
  arithmetic was recomputed.
* Lane-local canonical IDs remain incompatible (D1); integration must map by
  exact kinematics/canonical shape cycle.

---

## 5. Next step

Use this lane's kinematic-signature mapping (D1) as the integration join key;
retain the D2/D3 qualifications in `report_round12.md`; re-run the velocity-
moment and species-charge-map audits only if the external Martínez Table 2
speeds / alignment-resolved species data are committed; otherwise keep them
labelled qualified.
