# Round-11 lane C3 `spec-adv` — adversarial specification / axiom audit

Owner: `round11-spec-adv` (`experiments/round11_spec_adv/`,
`tests/test_round11_spec_adv.py`). Labels used: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.

This lane audits the nine merged Round-11 experimental lanes
(`vacuum_discovery`, `object_discovery`, `rule110_catalog`, `collisions`,
`intrinsic_boundaries`, `bench`, `conserved`, `simulator`, `rule110_long`)
plus the source-audit artifacts (`sources/round11_*`) and the Lean core
(`proofs/lean/Round11.lean`, `proofs/lean/round11/claims.tsv`). It is
**read-only** with respect to every other lane: no other lane's files are
modified, and no audited quantity is obtained by calling an audited lane's
code. Every re-derivation below uses this module's own exact integer /
Boolean / rational (`Fraction`) / GF(p) implementations and SHA-256.

Arithmetic: exact integers, Booleans, `fractions.Fraction`, GF(2) and GF(p)
for `p in {2,3,5,7}`; row-series hashes are SHA-256 over the declared ASCII
serializations. No floating point, SVD, tolerance or random sampling appears
in this lane. All brute-force scans carry explicit finite caps.

## 1. Scope, reproduction, artifacts

```bash
python3 -m experiments.round11_spec_adv.run_all     # writes data/results.json + manifest.json (~29 s)
python3 -m pytest -q tests/test_round11_spec_adv.py
```

Artifacts: `core.py` (audit and independent re-derivation code), `run_all.py`
(deterministic driver), `data/results.json`, `manifest.json`, `notes.md`,
`claims.tsv`, `tests/test_round11_spec_adv.py`.

Verdict vocabulary used in the ledger and reconciliation:
`consistent` (agrees after declared identifications), `needs_qualification`
(internally correct or consistent only after a stated correction/scope), and
`counterexample_found` (an audited statement is false as written with an exact
witness). No `counterexample_found` entries occur.

## 2. Schema / path compliance and integrity (read-only report)

`core.audit_schema()` runs **252 contract checks** over the nine lanes
(manifest parse and required keys; `results_file == "data/results.json"`;
`results_sha256` match; every `source_sha256` entry exists and matches; the
source map covers `run_all.py`, `notes.md`, `claims.tsv`, the test file and
all lane Python files; exact 9-column `claims.tsv` header; 9 fields per row;
non-empty fields; allowed status labels; unique unprefixed ids; owner format;
`round == "11"`; notes and test files exist; `command == python3 -m
experiments.<dir>.run_all`) plus **17 additional checks** on the source-audit
and Lean artifacts (claims schema/owner/round, `Round11.lean` exists, 35
public theorems, no `sorry`/`admit` tokens outside comments, test exists).

**Result: 0 contract violations, 0 additional violations, 11 hygiene
deviations.** All 118 Round-11 experimental claim rows have non-empty
required fields; statuses are 100 `proved`, 7 `independently reproduced`, 6
`refuted`, 4 `conjectural`, 1 `numerically supported`.

Hygiene deviations (not contract violations):

1. **Manifest `lane` spelling vs `claims.owner`** in 6 lanes: `bench`,
   `collisions`, `conserved`, `intrinsic_boundaries`, `simulator`,
   `vacuum_discovery` keep the directory underscore form while owners use
   hyphens.
2. **Owner not equal to the board lane name** in 2 lanes: `collisions`
   (`round11-collisions` vs board `collision-catalog`), `simulator`
   (`round11-simulator` vs board `emergent-simulator`).
3. **Cross-lane duplicate claim ids:** 15 claim-id strings (bare `01`..`16`)
   are shared across lanes; ids are unique within each lane and machine-parseable
   as lane-local, but not globally unique as bare strings.
4. **Collision accounting field type:** `accounting.outgoing_species_counts`
   is a `dict` for annihilation/non-colliding/unresolved entries but a `list`
   of species ids for `emergent_resolved` entries (238/544 Rule-110 entries,
   8/10 Rule-54 entries); consumers must handle both.
5. **Stale Stage-B note:** `round11_rule110_long` still records
   `missing_stage_b_artifacts_note` saying the worktree lacks
   `round11_conserved`/`round11_simulator`, although both are merged.

## 3. Convention declaration table and conflict witnesses

`core.audit_conventions()` records 11 fields for each of 9 lanes (99 cells:
ECA rule; bit order/ring; shift sign; ether phase/signed shift; lab velocity;
ether velocity/residue; moving window; causal interface; object certificate;
caps; arithmetic field) with a machine-checked evidence anchor in each lane's
notes/claims/manifest/source/results text. 12 cells are marked not applicable
(background-only or analysis-only lanes); 3 applicable cells have no
machine-found anchor (gap G01 below).

### 3.1 Conflict / consistency witnesses (16)

| id | issue | verdict | exact witness / qualification |
|---|---|---|---|
| W01 | ECA rule convention | consistent | all nine lanes declare `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`; spot truth-table bits checked |
| W02 | bit order and ring update | consistent | 2240/980/1120/168 ring rows use cell `i` = bit `i`, cell 0 leftmost; Rule-110 fast path equals truth-table slow path on rings n=3,4,5 (all states) |
| W03 | shift sign, raw vs signed `s` | consistent | ether `00010011011111`: p=14, s_raw=10, s_signed=-4, L=7; all 5 reporting lanes agree |
| W04 | ether phase / time origin | consistent | all 8 long-horizon initial particle anchors satisfy `anchor mod 14 == collisions alignment_residue`; catalog S05 shape cycle matches collisions R110-S06 up to phase rotation (catalog canonical_t rotations) |
| W05 | lab vs ether-frame velocity, representative of `s` | **needs_qualification** | object_discovery reports `ether_velocity_raw = -28/3` and `ether_velocity_signed = +14/3` for the same `(q,d)=(3,2)` Rule-110 glider (difference 14 = p cells/step); long/bench raw convention `(e-s*q)/q = -28/3`; residue `(e-s*q) mod 14 = 0` is the only representative-independent quantity |
| W06 | species identifier namespace | **needs_qualification** | `R110-S01` in collisions is `(q=4,e=-2,width=27)`; `S01` in rule110_catalog is `(q=3,d=2,width=7)`; collisions R110-S06 maps to catalog S05 (`cat_ref` recorded only in long-horizon); long `R110-S01` catalogue_cross_reference is `null` |
| W07 | background census scopes | **needs_qualification** | Rule 110: vacuum p<=16 total 26 (1 fixed, 4 shift, 21 general); bench p<=14 pure-shift 5 (incl. fixed); catalog p<=16 nontrivial pure-shift 4 (excl. fixed 0); collisions p<=14,L<=14 12 cycles; intrinsic p<=14 12 orbits / 5 shift orbits |
| W08 | moving-window widths/schedules | **needs_qualification** | catalog S01 widths (periodic 7, balanced 7, block-time 4); S08 (14, 15, 8); catalog S01 balanced increments `[1,0,1]` rotate to object_discovery floor schedule `[0,1,1]`; at least three distinct "minimal window" notions |
| W09 | object certificate rigidity | **needs_qualification** | bench requires both `D_{t+q}=shift_d D_t` and `X_{t+q}=shift_d X_t`; brief/collisions/object_discovery require `D`-rigidity. For a minimal-period-p pure-shift background, X-rigidity holds with D-rigidity iff `d == s*q (mod p)`; all discovered Rule-110 species are phase-locked (residue 0), so current data agree, but a non-phase-locked rigid defect would be rejected only by bench |
| W10 | causal interface offsets | consistent | S01 q=3,d=2,w=7: per-step interface `n_L=max(0,1-Delta)`, `n_R=max(0,1+Delta)` sums to (left 1, right 5, total 6) = block external offsets `d-q..-1` (1 cell) and `w..d+w+q-1` (5 cells) = 2q |
| W11 | temporal period formula and Rule-54/184 classes | consistent | `L=q*p/gcd(p,d)`; Rule-110 7; Rule-54 `0001` shift return (q=2,d=2), L=4, cycle `0001->1011->0100->1110`; Rule-184 `01` p=2,s=1,L=2 |
| W12 | ether residue vs ether-frame velocity | **needs_qualification** | `(e-s*q) = q*(ether-frame velocity) = -28` for S01; conserved/collisions/catalog report residue mod p (0), long/bench/object report velocities; residue sum mod p is vacuous (all species residue 0) |
| W13 | species count differences | **needs_qualification** | catalog 12 species vs collisions 8 discovered vs 7 table species: collisions R110-S01 (width 27) and R110-S02 (width 31) exceed catalog span/window cap 16; R110-S02 (width 31) exceeds collision table width cap 30 |
| W14 | exact arithmetic field | consistent | all nine lanes declare exact integer/Boolean/rational + SHA-256; source scan finds no `float(`, numpy, scipy, `math.sqrt` |
| W15 | Rule-54 `0001` classification | consistent | vacuum `general_temporal_cycle` shift return (2,2); bench block-shift q=2,d=2, `pure_shift_at_q1=false`; collisions cycle words match; object `pure_shift=false` |
| W16 | Rule-184 backgrounds/species | consistent | vacuum `01` p=2,s=1,L=2; collisions alternating words `["01","10"]`; species `R184-S01(e=-1)`, `R184-S02(e=+1)`; conserved alternating basis `[1,-1]` |

### 3.2 Convention gap G01

Three lanes report the ether shift only as raw `s=10` and do not report the
signed representative `-4` in the declared `(-p/2, p/2]` interval:
`collisions` (`selected_cycle.shift_s=10`), `intrinsic_boundaries`
(`frame_velocities.background_shift_s=10`), `simulator`
(`background_reconciliation.rule110...s=10`). Five lanes do report it
(`vacuum -4`, `catalog -4`, `object_discovery -4`, `long -4`, `bench -4`).
Verdict: `needs_qualification` (read `s=10 ≡ -4 mod 14`).

## 4. Axiom / assumption discipline and overclaim scan

* **Claim discipline:** every lane's rows have non-empty assumptions, evidence
  and strongest-objection fields. Lane-level conventions/results declare ECA
  rule, boundary model, caps, initial/observation semantics and exact
  arithmetic. `rule110_catalog` has 15 claim rows, `intrinsic_boundaries` 16,
  `conserved` 16, `bench` 14, `object_discovery` 12, `vacuum_discovery` 12,
  `rule110_long` 12, `collisions` 11, `simulator` 10.
* **Overclaim phrase scan:** 13 pattern matches in claims/notes; 11 are
  explicitly negated; 2 non-negated candidates are technical uses of
  `intrinsic boundary` (declared criterion name; lane documents gauge and
  identifiability limits) and `all gliders` (sentence fragment in an explicit
  non-claim). **Adjudicated overclaims: 0.**
* **Universal-word / `proved` scan:** 4 candidate rows without cap qualifiers
  (`catalog 03`, `IB-15`, `BENCH-13`, `long 07`); all adjudicated non-overclaims
  (structural proof over all period-q schedules; finite exhaustive quotient
  over four presentation rules; manifest hash statement verified here;
  recurrence for one declared configuration plus determinism induction).
  **Adjudicated overclaims: 0.**
* **Round-10 separation:** scan for quantum / SR / field-theory terms over all
  Round-11 claims and notes: **0 hits** (only substrings of "relative").
* **Novelty honesty:** 0 positive novelty claims; 5 disclaimer hits (conserved
  cites prior `R11-S10` and states no novelty claim; intrinsic notes state no
  literature novelty claim). The source-audit lane has 33 claim rows; its 8
  candidate verdicts `C22`–`C29` are all "partially novel at most" or "prior".
  No dangling `R11-S*` reference in any lane's claims.
* **Qualification findings Q01–Q04:** (Q01) three lanes phrase open
  extrapolation hypotheses in affirmative present tense with status
  `conjectural` while collisions labels the analogous hypothesis `refuted`;
  their strongest-objection columns clarify finite caps cannot establish them;
  (Q02) long-horizon "no intervening spacetime" applies to the prediction path
  (`event_driven_lattice_updates=0`); offline certification (5,174,400
  cell-steps), species-cycle verification (35,000) and direct verification
  (1,120,000) are separate declared costs; (Q03) conserved charges are
  table-relative — Rule-110 count nullity 3 but count+velocity nullity 0,
  ether-residue sum vacuous, no microscopic additive/linear bridge for Rules
  54/110; (Q04) "intrinsic" criteria are declared objectives relative to a
  specified background/readout/weight and bounded caps, with explicit gauge and
  identifiability limits.

## 5. Independent re-derivations (exact evidence)

All checks below are recomputed from the audited lanes' committed JSON data
with this lane's own code. Summary: **3,416 checks, 0 failures**.

| section | checks | failures | key exact evidence |
|---|---:|---:|---|
| Rule-110 ether | 7 | 0 | `00010011011111`: minimal period 14, `F=shift_10`, signed -4, L=7, 98/98 phase-formula cells; cycle words identical across vacuum/collisions/catalog/object/long/simulator |
| background census | 25 | 0 | own functional-graph census p<=16 matches vacuum for all 12 rules: 110:26(1/4/21), 54:53(1/7/45), 184:803(2/801/0), 30:31(2/4/25), 45:72(1/4/67), 22:24(2/5/17), 90:163(2/14/147), 0:1, 255:1, 8:1, 170:8800(2/8798), 204:8800; primitive binary necklaces p<=16 = 8800; bench p<=14 pure-shift counts match 5,6,353,5,5,7,14,1,1 (sum 397); Rule-110 reflected rule is 124 |
| Rule-110 ring-14 basin | 1 | 0 | ether shift-closure basin = 8442/16384 states (matches catalog/intrinsic) |
| catalog species | 180 | 0 | all 12 species reproduced from `first_hit` seeds on ring 1120 (initial hash, canonical shape rotation, sizes/spans, D- and X-rigidity, periodic/balanced minimal widths, lexicographic balanced increment, offsets, anchor, window words, residue); e.g. S01 q=3,d=2 widths 7/7/4, S08 q=7,d=0 widths 14/15/8 |
| collision tables | 2925 | 0 | all 585 entries/controls (544+19 Rule-110; 10+6 Rule-54; 2+3 Rule-184 alt; 0+1 Rule-184 zero): 4 hashes each + onset each; outcomes Rule-110 96 annihilation / 238 emergent_resolved / 210 unresolved, 19 controls non-colliding |
| conserved | 68 | 0 | Rule-110 count system 353 equations rank 7 nullity 3, basis span equal, GF(2/3/5/7) nullities 3, count+velocity 706 equations rank 10 nullity 0; Rule-54 rank 3 nullity 1 (count+velocity nullity 1); Rule-184 alt rank 1 nullity 1, count+velocity 0; Rule-184 zero rank 0 nullity 1; particle-number violations 334/10/2; local residue vacuous; GF(2) raw-spin nullities for 6 rules n=3..12 all match; local additive Q dims (N=10,k<=4) 1,2,4,8 (54/110) and 2,3,5,9 (184); Rule-184 ring and open conservation 8190 states each, 0 failures |
| simulator | 46 | 0 | totals 556 = 544+10+2, resolved 346 = 334+10+2, unresolved 210; all 10 declared config direct traces bit-exact (initial/final row, spacetime, defect-spacetime hashes); 2 free-flow configs and 5 single-event configs verified (annihilation defect empty at t_react; emergent defect equals outgoing template) |
| long-horizon | 27 | 0 | own direct CA on 2240-ring through t=100000: row-series hash at 0..500 = `5331fad9...`; predicted row hashes at 500/1000/10000/50000/100000 all match; defect masks equal XOR of predicted particle templates at all 5 query times; tail `X_{t+3}=shift_2 X_t` 153/153 for t=345..497; event completions 129/238/345 equal free XOR of surviving particles and differ at completion-1; 24 scattering entries match committed collision hashes/onsets; `N*T=224000000` |
| object discovery | 30 | 0 | Rule-110 seed `0111` at abs 96 on ring 168: defect cycle/shape spans [4,5,7], q=3,d=2, floor-schedule window cycle `1110111,1011101,1101110`, residue 0; Rule-54 (q=1,d=1,w=2), Rule-184 (q=1,d=1,w=1), Rule-106 (q=1,d=-1,w=1) certificates reproduced |
| intrinsic boundaries | 79 | 0 | C1 hull widths [4,5,7] on the Rule-110 glider; C2 causal-defect counts equal k-dilation counts for k=0,1,2 (0 mismatches) and match stored counts for t=0..30-k; C3 objective minimizers recomputed exactly for 3 presentations × 12 (beta,gamma) points = 36/36; static partition profile arithmetic and beta>=1/2 collapse to [5] for 4 rules |
| bench | 28 | 0 | internal sums (397 candidates / 61166 census checks; 232 block checks; 3248 collision checks; 56 probes / 8 detected; 204 certificates); Rule-90 spans 1,3,...,31, first > cap 14 at t=7; ring-16 vs padded-line first difference (t=8, cell 0), 56 causal-interior checks 0 failures; Rule-54 block shift; minimal-period alias; Rule-110/Rule-184 external fixtures |

## 6. Cross-lane reconciliation

14 quantities are reconciled field-by-field (13 `consistent`, 1
`needs_qualification`):

* **R01** Rule-110 ether identity (6 lanes) — consistent.
* **R02** Background census counts — consistent under declared caps (W07).
* **R03** Rule-54/184 background classes — consistent.
* **R04** Rule-110 catalogue/collision species mapping — **needs
  qualification**: collisions→catalog canonical shape map
  `S03→S09, S04→S08, S05→S01, S06→S05, S07→S03, S08→S10`; collisions
  `S01` (w=27) and `S02` (w=31) are unmatched because they exceed catalog span
  cap 16; species ids collide across lanes (W06, W13).
* **R05** Rule-110 collision table (544 entries, hashes + onsets) — consistent.
* **R06** Rule-54/184 tables/controls — consistent.
* **R07** Conserved charges and microscopic invariants — consistent.
* **R08** Simulator reaction counts and 10 config traces — consistent.
* **R09** Long-horizon prediction verified by own direct CA to T=100000 —
  consistent; direct row-series hash and all 5 predicted query row hashes
  match; event completions and recurrence verified.
* **R10** Object-discovery certificates and Round-9 window cycle — consistent
  (`q=3,d=2,lab 2/3`, window cycle `1110111,1011101,1101110`, temporal period
  3, displacement 2).
* **R11** Intrinsic C1/C2/C3 re-derivation — consistent.
* **R12** Bench counts and failure controls — consistent.
* **R13** Novelty verdicts vs source audit — consistent (0 positive novelty
  claims; all 8 candidate verdicts "partially novel at most" or "prior").
* **R14** Round-10 quantum/SR/field-theory separation — consistent (0 hits).

## 7. Verdict ledger and totals

36 ledger entries: **12 consistent, 24 needs_qualification, 0
counterexample_found** (11 schema hygiene, 16 convention witnesses, 1
convention gap, 6 axiom/scope findings, 1 cross-lane qualification, 1 scope
entry). No audited lane's central finite theorem, certificate or obstruction
was refuted. Bounded scans are preserved as bounded, not asymptotic.

## 8. Limitations and residual risks

* The audit is a snapshot of the merged tree at this worktree's base commit;
  later edits are not tracked.
* The overclaim and novelty scans are keyword/window heuristics with manual
  adjudication; a claim phrased outside the patterns would be missed.
* The convention table is this lane's reading of each lane's notes/results;
  fields marked not applicable are judgement calls (e.g. collision catalog has
  no causal-interface definition).
* The long-horizon `t_event` (first-contact scheduling coordinate) was not
  independently re-derived from the scattering formula; what was independently
  verified are the committed collision onsets/hashes, the direct trajectory
  through T_verify=500, the predicted row hashes at 500/1000/10000/50000/
  100000, the event completion instants 129/238/345, and the tail recurrence.
* Bounded enumerations (p<=16, n<=12, support<=6, statement caps) never
  establish asymptotic claims; the audit only checks consistency with the
  lanes' declared finite scope.
* Source-audit reading statuses (Direct/Abstract/Reported) were not re-fetched;
  the novelty reconciliation trusts `sources/round11_*` as committed.

## 9. Next step

For integration: (i) normalise manifest `lane`/owner spellings and globally
unique claim ids in the root merge; (ii) decide whether to standardise the
signed shift representation and the species-id namespace across lanes; (iii)
keep the concept-level caveats (Q01–Q04) in `report_round11.md` so bounded
certificates are not read as asymptotic or physical claims.
