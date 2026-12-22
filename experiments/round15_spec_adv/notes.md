# Round-15 Stage-C lane C2 `spec-adv` — adversarial specification, axiom, reconciliation and schema audit

Owner: `round15-spec-adv`. Round: `15`. Lane directory:
`experiments/round15_spec_adv/`. Owned test file:
`tests/test_round15_spec_adv.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_spec_adv.run_all              # ~5 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_spec_adv.py
```

**Evidence type:** exact integer / Boolean / finite-set arithmetic, independent
re-derivations (stdlib only, no sibling-lane code imports), read-only parsing
of merged lane JSON/TSV/notes as data, and SHA-256 over deterministic ASCII.
No floating point, RNG, wall clock or unordered-iteration dependence is used.
Every bounded scan keeps the audited lane's declared caps; no audit verdict
extends a bounded scan to an asymptotic/unbounded claim.

**Scope / non-claims.** This is a read-only adversarial audit of the merged
Round-15 Stage-A/B lanes (`experiments/round15_*`, `sources/round15_*`,
`proofs/lean/Round15.lean`). It does not edit target lanes and makes no
biological-agency, actual-life, physical-thermostat/hardware, physical-constant,
completed-theory-of-regulation or absolute "first thermostat in the universe"
claim. "Organization", "homeostasis", "repair", "uptake", "regulation" and
"thermostat" are operational terms under the declared finite definitions and
caps. "Consistent", "consistent_with_declared_scope", "needs_qualification"
and "conflict" are audit verdicts about declared finite data, not claims about
unbounded behaviour.

## 0. What was audited

Nine experimental lane artifacts (A1 `round15_homeo_formalism`, A2
`round15_rule54_thermostat`, A3 `round15_panel_homeostasis`, A4
`round15_minimal_conditions`, A5 `round15_bench`, A6
`round15_competitive_thermostat`, B1 `round15_regulatory_mechanisms`, B2
`round15_sustained_homeostasis`, B3 `round15_cybernetic`), the source ledger
(`sources/round15_claims.tsv`, `round15_sources.md`, `round15_findings.md`) and
the Lean lane (`proofs/lean/Round15.lean`, `proofs/lean/round15/`,
`tests/test_round15_lean.py`). Owned files of this lane:
`__init__.py`, `core.py`, `run_all.py`, `notes.md`, `claims.tsv`,
`data/results.json` (generated), `manifest.json` (generated) and the test file.

## 1. Convention / definition declaration table (17 rows)

`data/results.json["conventions_declaration_table"]` records a per-concept
declaration table with exact per-lane values/paths and a verdict. Summary
histogram: **7 consistent, 9 consistent_with_declared_scope, 1
needs_qualification, 0 conflict**.

| concept | shared result |
|---|---|
| ECA rule | all 9 lanes: `f_R(l,c,h)=(R>>(4*l+2*c+h))&1` (consistent) |
| ring/bit order | all 9: cell `i` bit `i`, cell 0 leftmost, neighbours `i-1,i+1 mod N` (consistent) |
| Rule-54 background | `B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111`, `p=4,L=4`, not pure-shift, raw/signed `s=null`; all declaring lanes agree; A5 convention text typo repaired at integration (consistent, CW-01) |
| defect readout | applicable CA lanes: `D_t = X_t XOR B_t`, maximal cyclic defect runs; A4 finite-plant schema not applicable (consistent) |
| gauge/equivalence | CA lanes: spatial translation + temporal origin/cycle phase; reflection not quotiented; A4 sensor-label partition gauge separate (consistent_with_declared_scope) |
| organization/target | lane-local target classes; shared `construct4_r3` target = one cyclic S-run length 3 with zero resources (consistent_with_declared_scope) |
| resource tokens | A2/A6/B1/B2/B3 restate exact `M_t(m)=((1-t+4m),(2-t+4m))`, `P_t(m)=((2+t+4m),(3+t+4m))`, safe margin 8; A1/A3/A4/A5 inherit/use M/P by reference without restating the formula string; no conflicting formula found (consistent_with_declared_scope) |
| predicates | A1 and B3 share names (`ENDOGENOUS`, `MAINTAIN`, `HOMEOSTATIC_REGULATION`, `PERSIST_ONLY`) with different formulas; A4 uses separate names (needs_qualification, witness CW-03) |
| `do()` intervention semantics | all 9 declare internal `do()`, external resource injection, readout/window, background/gauge and external forcing/actuator separately (consistent) |
| finite caps | all 9 results have non-empty `caps` and bounded-scope statements (consistent) |
| species/IDs/cross-lane hashes | shared A4 hash `ae0636d7...`/`c9f37e71...` and construct SHA `3b78b8f7...` join exactly; no collision or disagreement (consistent) |
| internal state/readout, uptake/refusal, restoration, overgrowth resistance, fluctuation schedule, sensor/actuator/memory/control table/feedback graph | declared per lane; model-class differences recorded explicitly (consistent_with_declared_scope) |

## 2. Conflict witnesses (20 exact witnesses)

`data/results.json["conflict_witnesses"]` lists 20 exact witnesses with verdicts
**8 consistent, 9 consistent_with_declared_scope, 3 needs_qualification, 0
conflict** after integration repairs (initial audit: 4/9/7).

Key qualifications (exact witnesses in results):

- **CW-01** Initial audit flagged A5 `conventions.r54_general_background` string typo
  `B_t[i]=B_t[i mod 4]` (intended `B_{t mod 4}[i mod 4]`); repaired at
  integration with results/manifest refreshed; now consistent.
- **CW-02** Rule 170, N=8 background `01`: A1
  `gauge_witnesses.ca_ring_witness.background.shift = -1`; A3 background scan
  p=2 word `01` has `shift_s=1, signed_shift=1` (tie `2s<=p`). Shifts are equal
  mod p=2 and give identical rows `01010101 -> 10101010`; A1 calls -1 raw while
  its convention says raw `s` and `s mod p`.
- **CW-03** Shared predicate names differ in formula: A1
  `HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS`, `MAINTAIN = PERSIST and
  REG_INTERNAL and RESTORE and OVERGROWTH_RESIST and FLUCT_PERSIST`; B3
  `HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS and REQUISITE`,
  `MAINTAIN = PERSIST and SETPOINT and RESTORE and OVERGROWTH_RESIST and
  FLUCT_PERSIST`, `ENDOGENOUS = FEEDBACK and not EXT_CONTROL_PRESENT` with
  `FEEDBACK=INTERNAL&SENSOR&ACTUATOR`.
- **CW-04** A2 odd-order cycle representative/phase: `growth_reproduction`
  (Round-14 M-uptake catalog) phase-0 orders 2..11 safe anchors = 255; A2
  `uptake_safe_anchors_by_phase` (domain-seed extended catalog) gives 265;
  order 3 phase 0 per species 14+14 vs 15+15 with same raw key `002348d5...`,
  rows hash `63a5263e...` vs `a61f9705...`.
- **CW-05** Component-deletion subset orders 4,5,6 phases 0,2 (30 deletions, 6
  interior): domain-seed representative restores 6/6 interior (A2 table, B1,
  B2); Round-14 representative restores 5/6 (B3). Exact witness: order 5 phase
  2 component index 2 cells `[4]`, restored true vs false, same raw key
  `4274b58d...`.
- **CW-06** Uptake totals reconcile exactly: 255 (phase 0 orders 2..11
  Round-14 catalog), 1040 (extended orders 2..11 all phases), 1122 (Round-14
  orders 2..12 all phases), 770 (orders 2..8 all phases), 114 (A4 all phases),
  286 (orders 2..6 phases 0,2 Round-14 catalog; extended would give 290).
- **CW-07** B1 `notes.md` line 103 lists ANF coefficients
  `[0,1,1,1,1,0,0,0]`; B1 results
  `local_rule_derivations.rule54.anf_coefficients = [0,1,1,0,1,1,0,0]` and the
  notes formula `h XOR c XOR l XOR l*h` matches the JSON (coefficient m=5).
- **CW-08** A3 panel primary-background policy maximises
  `(velocity_class_count, species_count, -p, canonical word)` (Rule 170 p=1
  word `0`; Rule 184 p=2 word `01`); A5/Round-14 bench maximises p then L then
  lexicographic (Rule 170/184 p=8 word `00000001`). Both pure-shift valid;
  categories differ accordingly.
- **CW-09** Distinct panel taxonomies: A3 `{non_regulating:9,
  persistent_only:5, unresolved/non_closure:1}`; B3 stage-A matches A3 15/15,
  B3 cybernetic `{conditional_response_not_homeostatic:10, persistence_only:2,
  non_regulating:3}`; A5 `{vacuous_collapse:3, unresolved_cap:3, spreading:2,
  localized_cycle:4}`.
- **CW-10** A1 and B3 truth tables are different predicate algebras
  (256/142/21/135 vs 4096/1020/36/270), both independently reproduced.
- **CW-13** B2 sustained T=100000 period-50 schedule vs A6 T=240 combined
  schedule vs A2 horizon 320: different declared schedules on the same
  construct rule table.
- **CW-14** A2 autonomous component deletion 108/308 (interior only) vs
  A4/S-safe-resource repair 118/118 phase 0 and 352/466 all phases: different
  experiments, both independently reproduced.
- **CW-17** Lean lane has no manifest/results.json/run_all.py; B4 board contract
  owns only `Round15.lean`, `proofs/lean/round15/` and
  `tests/test_round15_lean.py`; `lakefile.toml` contains an integrated Round15
  target; test passed 3/3 (hygiene deviation, consistent_with_declared_scope).
- **CW-18** Initial audit flagged 8 noncanonical status suffixes in B1
  `claims.tsv`; repaired at integration to canonical statuses (7 proved,
  1 independently reproduced) with manifest refreshed; now consistent, 0
  contract violations.
- **CW-19** Initial audit flagged A4 claim 17 wording "microscopic first
  thermostat (bounded)"; repaired at integration to "bounded derived
  endogenous thermostat"; now consistent with source audit C05/C25/§4.
- **CW-20** All positive endogenous/homeostat witnesses are declared non-ECA
  models/constructs; no lane claims an ECA/Rule-54 endogenous thermostat.

## 3. Axiom / overclaim / modality audit

`data/results.json["overclaim_modality_audit"]`:

- **Prohibited phrase scan** across 11 claims files + lane notes + source
  findings: 125 occurrences of patterns (`first thermostat`, `first in the
  universe`, `actual life/agency`, `physical/hardware/constant`, `completed
  theory`, `universal thermostat`, first-priority phrases); **all 125 in
  explicit negation/prohibition/disclaimer contexts**, **0 unresolved** after
  integration repair of A4 `minimal_conditions/claims.tsv` id 17 wording to
  `bounded derived endogenous thermostat`. Verdict `consistent`; no literal
  priority claim found.
- **Modality**: 144 `proved` claims checked for `asymptotic|unbounded|for all
  CA|all cellular|universal impossibility|any CA`; 0 unqualified violations
  (all matches occur with bounded/declared/exact/negated context). All 9 lane
  notes declare bounded scope and limitations.
- **Endogenous/exogenous label audit**: A1 `M_ENDO_POS` synthetic
  `finite_control`; A4 `minimal_thermostat` 3-state toy; A5 `fsm_homeostat`
  declared non-CA FSM control; A6/B1/B2 `construct4_r3_thermostat` declared
  non-ECA 4-state radius-3 construct. Main construct rows have 0 post-initial
  external writes; external alias/actuator rows pay explicit writes/clock and
  are labelled exogenous; no hidden lattice stepping. Construct resource
  arrival/damage scheduling is a declared external periodic environment; the
  endogenous claim is limited to the local response law. Rule-54 A_n is
  consistently reported as not an endogenous thermostat within caps.
- **Rule-54 overclaim cross-check**: 27 Rule-54-related claims, all
  negative/bounded; witnesses A2 1040/1040 unconditional uptake, A3
  `externally_controlled_only`, A5 `overgrowth_resistant=false`, A6 0 safe
  refusals, B2 bounded refutation, B3 `persistence_only` and
  `overgrowth_resisted=false`. No positive Rule-54 thermostat/overgrowth/full
  restoration claim found.
- **Novelty verdict alignment**: `sources/round15_findings.md` contains
  "Literal priority claim: refuted", "Every named ingredient", "partially novel
  at most"; source claim C05 status `refuted`, C30 `conjectural`; lane outputs
  do not contradict these verdicts (only A4 bounded phrasing flagged).

## 4. Independent re-derivation / reconciliation of shared quantities

`data/results.json["independent_rederivation"]`:

| quantity | independently recomputed | reported match |
|---|---|---|
| A1 truth table | 256 total, 142 admissible, 114 inadmissible, 21 valid, 135 non, 13 predicates | A1 results exact |
| B3 truth table | 4096 total, 1020 admissible, 3076 inadmissible, 36 valid, 270 non, 18 predicates | B3 results exact |
| requisite variety | 5050 tables, 2126 empty, 2924 regulator, 22964 policies, tau `{1:994,2:1792,3:138}`, min actions/cells=tau, disjoint iff tau=|D| 2924/2924, Helly 66, good partitions 25185, faithful 5773, good-not-faithful 19412, constant-regulator tables 994 | A4 & B3 exact |
| Rule-54 catalog | 11/11 A2 baseline and A6 catalog orders match (rows/key/period/start/components/defects); A4 rows `ae0636d7...`, key `c9f37e71...`; odd-order representative differences at orders 3,5,7,9,11 with shared raw keys | A2/A3/A5/A6/B1/B2/B3 shared hashes exact |
| Rule-54 uptake | 1040 / 1122 / 770 / 286 / 114 / 255 plus extended-subset 290; per-order totals match A2 and A6 | all reported totals exact |
| Rule-54 repair/deletion | A4 component+resource 352/466, phases 0/2 118/118, 1/3 58/115; subset orders 4,5,6 phases 0,2 interior 6/6 (domain-seed) vs 5/6 (Round-14/B3), witness order 5 phase 2 component `[4]` | A5/B1/A6/A3 exact; B3 exact under its representative |
| Rule-54 single-cell/A4 phase 0 | `A3:4, A4:33, A5:4, A6:30, A7:1, OTHER:8`; 0 target cells among 4 defect components | A5 exact |
| Rule-54 overgrowth prefix | 29/29 first-q safe anchors grow `A4 -> A_{4+q}`; k=1..4 same-species excess gives `A_{4+k}` for M/P | A2/A5/A6 exact |
| construct rule table | SHA `3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c`, bytes 180224, counts `{0:8015,1:4785,2:1792,3:1792}` | A6/B1/B2 exact |
| construct ablations | full 5, no_refusal 3, no_repair 4, no_hole_fill 4, no_shedding 4, radius2 2 | A6/B1 exact |
| sustained T=100000 | base SHA `006bb2c6...`, `X_50=X_0`, prefix 2501/2501, full 100001/100001 SHA `bf84c0d3...`, 99951 recurrence checks 0 failures, 14/14 spots, 33 active transient/17 target rows per block, 34000 target rows, 86000 intact rows, max S-run 4, no-resource control 2 target rows/final S count 1 | B2 exact |
| panel categories | A3 `{non_regulating:9, persistent_only:5, unresolved/non_closure:1}`; B3 stage-A 15/15 match; B3 cybernetic `{conditional_response_not_homeostatic:10, persistence_only:2, non_regulating:3}`; A5 kind counts `{vacuous_collapse:3, unresolved_cap:3, spreading:2, localized_cycle:4}` | A3 exact; cross-lane policy differences recorded |
| provenance / shared hashes | all recorded prior provenance records match committed files and bytes (0 mismatches); A2/B2 repeated supply hashes match `7fefd566...`, `20b3f4fb...`, `46ffbfe3...` | exact |
| Lean | 44 public theorems + 12 private theorems + 2 private defs, 0 sorry/admit, Contextual only, test `EXPECTED_THEOREM_COUNT=44`, 44 names match; `tests/test_round15_lean.py` 3 passed | exact |
| source ledger | 66 `R15-S` entries: 26 Direct, 14 Abstract, 26 Metadata, 0 Reported; C01 66 entries | exact |

## 5. Schema / path compliance and integrity audit

`data/results.json["schema_integrity_audit"]`:

- **Manifests (9/9 consistent)**: all present; `results_file="data/results.json"`,
  `results_sha256` and `results_bytes` match committed bytes; repo-relative
  `source_sha256` maps cover all owned source files (including every extra
  module) with 0 hash mismatches; lane/owner/round/command/test_command correct;
  all test files and `run_all.py` present.
- **Claims files (11 files, 179 rows)**: exact 9-column header everywhere, rows
  all 9 columns, owners correct, round `15`, ids unique. **0 contract
  violations** after integration repair of 8 initially noncanonical status
  suffixes in `experiments/round15_regulatory_mechanisms/claims.tsv` (ids
  04,05,08,10,11,12,13,15 normalized to canonical proved/independently
  reproduced; manifest refreshed). All claims files use only canonical 5 labels.
- **Hygiene deviations (8, separate from contract violations)**: optional
  `missing_source_files` key omitted in 5 manifests (A1/A2/A3/A6/B2); claim id
  formats heterogenous (A3 `1..14`; source `C01..C30`); Lean lane lacks
  manifest/results.json/run_all.py per its declared proof-lane scope.
- **Lean lane**: static inventory and `tests/test_round15_lean.py` pass; no
  manifest/results file (CW-17); `lakefile.toml` has integrated Round15 target.
- **Source ledger**: all three files present; counts match C01.
- **Provenance**: 0 mismatches; shared A4/construct/repeated-supply hashes
  agree cross-lane.

## 6. Verdict ledger

`data/results.json["verdict_ledger"]` has 38 entries: **24 consistent, 11
consistent_with_declared_scope, 3 needs_qualification, 0 conflict** after
integration repairs (initial audit: 17/11/10/0). Summary:
`contract_violation_count=0`, `hygiene_deviation_count=8`,
`prohibited_phrase_unresolved_count=0`, `provenance_mismatch_count=0`,
30/30 audit checks passed (`checks.failed=0`).

## 7. Limitations and strongest objections

1. All findings are bounded to the committed Stage-A/B artifacts and declared
   caps; independent re-derivations cover reported shared quantities (truth
   tables, requisite-variety/good-partition scans, Rule-54 catalog/uptake/
   repair/single-cell/prefix, construct table/ablations, sustained T=100000,
   Lean static inventory) and do not re-run every sibling lane scan.
2. The phrase/modality audit is a deterministic regex/window heuristic with
   recorded disclaimer contexts; it is not semantic proof of intent. All 125
   occurrences are listed in results for manual review.
3. Representative/phase choice for odd Rule-54 orders changes phase-resolved
   counts while preserving raw orbit keys; the audit records this as
   `needs_qualification`/`consistent_with_declared_scope`, not as a conflict.
4. B4 Lean lane's deliverable shape is a scope judgement (proof lane vs generic
   experiment checklist) recorded as a hygiene deviation.
5. No universal impossibility, actual-life, physical-thermostat or absolute
   first-thermostat claim is made or endorsed.

## 8. Recommended next step

Integration repairs applied: B1 canonical claim statuses, B1 notes
ANF-coefficient transcription typo, A5 convention typo (core/results/manifest
refreshed) and A4 "bounded derived endogenous thermostat" phrasing, with
target manifests/results refreshed; every cross-lane comparison of
phase-resolved Rule-54 counts should state whether the Round-14 M-uptake or
domain-seed cycle representative is used; optionally add a Lean-lane manifest if
the generic experiment checklist is enforced.
