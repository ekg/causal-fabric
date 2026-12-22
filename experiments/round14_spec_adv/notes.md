# Round-14 lane C2 (`spec-adv`) — adversarial specification, axiom, reconciliation and schema audit

**Owner:** `round14-spec-adv`.  **Round:** `14`.  **Lane directory:** `experiments/round14_spec_adv/`.
**Owned paths:** `experiments/round14_spec_adv/` and `tests/test_round14_spec_adv.py`.
**Read-only targets:** all merged Round-14 lanes (`experiments/round14_*`), the Round-14
source ledger (`sources/round14_*`) and the Round-14 Lean artifacts
(`proofs/lean/Round14.lean`, `proofs/lean/round14/*`, `tests/test_round14_lean.py`).
No target lane is edited and no target lane's Python code is imported.

**Evidence type:** exact integer / Boolean / finite-set arithmetic plus SHA-256 over
deterministic ASCII serialisations.  No floating point, RNG, random sampling or
wall-clock dependence.  Every search/recomputation is bounded by declared caps.
Target lanes are parsed as committed JSON/TSV/text data only.

**Status labels:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  No biological-agency, actual-life, physical-constant,
completed-theory, quantum or relativistic claim is made; organizational terms are
operational under declared finite definitions and caps.

Reproduce from the repository root:

```bash
python3 -m experiments.round14_spec_adv.run_all
python3 -m pytest -q tests/test_round14_spec_adv.py
```

Outputs: `data/results.json` (schema, conventions, axioms, rederivation,
verdict_ledger, totals, scope_limits), `manifest.json`, `notes.md`, `claims.tsv`.
All results and manifest source hashes are computed from the final committed bytes.

## 1. Scope and own conventions

Audited lanes (10): A1 `round14_org_formalism`, A2 `round14_org_discovery`,
A3 `round14_panel_org`, A4 `round14_bench`, A5 `round14_competitive_org`,
B1 `round14_perturbation`, B2 `round14_reproduction`, B3 `round14_sustained_org`,
B4 `round14_cybernetic`, B6 `round14_competitive_hunt`; plus B5 Lean artifacts
(`proofs/lean/Round14.lean`, `proofs/lean/round14/claims.tsv`,
`proofs/lean/round14/notes.md`, `tests/test_round14_lean.py`) and the source-audit
ledger (`sources/round14_claims.tsv`, `sources/round14_findings.md`,
`sources/round14_sources.md`).

Own recomputation conventions (project canonical):

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- Ring: cell `i` is bit `i`, cell 0 leftmost, neighbours `i-1,i+1 mod N`; line:
  cells `0..n-1` with declared zero or background padding.
- Shift `shift_s(w)[i] = w[(i-s) mod p/N]` (pattern moves right for `s > 0`);
  signed representative in `(-p/2, p/2]` (ties positive).
- Phase equivalence checked explicitly: `phase_r[i] = w[(i-r) mod p]` with
  `r = phi + s*t` equals `w[(i - s*t - phi) mod p]`.
- Background families: pure-shift `F_R(w)=shift_s(w)`, `L=p/gcd(p,s)`; general
  temporal cycles are recognised as declared extensions outside that family.
- Defect/interface convention: `D_t = X_t XOR B_t` relative to the declared
  background phase; interface charge `Q = phase_right - phase_left mod p` under
  the declared `phase_r`/right-minus-left convention.

The audit has four layers: (1) schema/path/integrity, (2) convention/definition
declaration table + conflict witnesses, (3) axiom/overclaim/modality audit, and
(4) independent re-derivation/reconciliation of shared quantities.  Each produces
a verdict ledger entry using exactly one of `consistent`,
`consistent_with_declared_scope`, `needs_qualification`, `conflict`.

## 2. Schema / path / integrity audit results

**373 checks, 0 contract violations, 16 non-blocking hygiene deviations.**

- All 10 manifests parse; all core required keys (`lane`, `results_file`,
  `results_sha256`, `results_bytes`, `source_sha256`, `command`, `parameters`) are
  present; `results_file == "data/results.json"`; results parse as dicts; all
  `results_sha256` and `results_bytes` match committed files; all source-map entries
  exist and match their committed hashes; every lane maps `run_all.py`, all lane
  `.py` files, `__init__.py`, `notes.md`, `claims.tsv` and its test file; every
  `command` equals `python3 -m experiments.<lane>.run_all`; all `run_all.py`, notes
  and test files exist; reported internal checks have no failures; all results report
  `round = 14` and the matching lane field.
- All 10 claim files have the exact 9-column header, 9 non-empty fields per row,
  allowed statuses only, unique IDs within the lane, owner matching the board lane
  (`round14-<lane>`), and round `14`.  Claim row counts: bench 12, competitive_hunt
  15, competitive_org 14, cybernetic 15, org_discovery 15, org_formalism 15,
  panel_org 15, perturbation 15, reproduction 15, sustained_org 13 (**144 rows**;
  statuses: proved 117, independently reproduced 13, conjectural 3, refuted 11).
  No ID is prefixed with the lane directory or `round14-`.
- Source audit: `sources/round14_claims.tsv` exists with exact header, 30 rows, all
  fields non-empty, allowed statuses, owner `round14-source-audit`, round `14`,
  unique IDs; `sources/round14_findings.md` and `sources/round14_sources.md` exist;
  `sources/round14_sources.md` has exactly 54 entries `R14-S01..R14-S54`;
  `sources/round14_findings.md` has 8 candidate verdict rows all `Partially novel at
  most` and the safe-claim sentence.
- Lean: `proofs/lean/Round14.lean` has **40 public theorems** and **27 private
  helper theorems**; comment-stripped source contains **0** occurrences of
  `sorry`, `admit`, `axiom`, `unsafe`, `implemented_by`; its public names equal the
  40 names required by `tests/test_round14_lean.py`; `EXPECTED_THEOREM_COUNT = 40`;
  `proofs/lean/round14/claims.tsv` has 15 rows with exact header/statuses/owner
  `round14-lean-org`/round `14`; `proofs/lean/round14/notes.md` and the test exist.
  (The parent integration added a `Round14` lake target in `proofs/lean/lakefile.toml`;
  this is outside the lane's ownership and is not a deviation.)

**Hygiene deviations (non-blocking, no contract violation):**

- 10 lanes: `manifest.lane` uses the directory spelling (`round14_<name>`) while
  `claims.tsv` owner uses the board spelling (`round14-<name>`).
- 1 manifest lacks `owner` (`round14_org_discovery`); 2 lack `round`
  (`round14_org_discovery`, `round14_sustained_org`); 1 lacks `test_command`
  (`round14_competitive_org`).
- 1 lane (`round14_bench`) uses alpha-prefixed claim IDs `BENCH-01..BENCH-12`.
- 15 bare claim IDs are shared across 9 lanes (`01..15`); since the contract asks
  for unprefixed IDs this is expected, but cross-lane citations must include the
  lane name (e.g. `round14_panel_org:11`).

## 3. Convention / definition declaration table and conflict witnesses

The table covers 10 lanes x 13 fields = 130 cells, all either anchored in lane
text/results or explicitly `not_applicable`, plus 12 witness-verdict checks
(**142 convention checks, 0 failures**).  Fields: ECA rule, bit order/ring-line,
shift sign, background family, phase coordinate, defect/window/velocity,
organization definition, closure-kind labels, predicate truth table, caps,
equivalence/gauge, canonical species IDs, arithmetic/determinism.

| id | topic | verdict | exact witness |
|---|---|---|---|
| W01 | ECA rule, bit order, ring/line | consistent | Formula and bit-order declarations found in 10/10 lanes; own ring identities below. |
| W02 | raw vs signed shift; census | consistent | Own exhaustive census: Rule 110 5 classes p<=14 (ether `00010011011111` p14 s10 signed-4 L7), Rule 54 4/6 classes p<=8/14 (`00010111` p8 s5 signed-3 L8), Rule 184 33/353 classes p<=8/14; all lane raw/signed records agree. |
| W03 | background family pure-shift vs general temporal cycle | **needs_qualification** | Rule 54 pure-shift `00010111` coexists with general 4-cycles `0001->1011->0100->1110` (F^4=0001, F^2=shift_2, no q=1 pure shift) and `1000->1101->0010->0111` (F(1000)=1101 not a rotation; `pure_shift_applicable=false`). Declared extensions, but "the Rule-54 organization" is ambiguous without background family. |
| W04 | phase coordinate sign / charge order | consistent | `phase_r` equals `w[(i-s*t-phi)]` in 3256/3256 checks; reconstructed Rule-54 initial row SHA-256 `8a09d02c...` matches A5/B3/B1/Round-12; charges [4,1,1,1,1] sum 8=0 mod 8; bench and B3 I1/I4 kinematics (q, d, velocity) match. |
| W05 | species IDs / vocabulary | **needs_qualification** | A2 19/19 IDs match Round-13 elementary seed species; A2/A3/bench Rule-110 ID sets are pairwise disjoint yet same kinematic classes `(q,d,width)={(3,2,7),(7,0,14)}` under three canonical payloads. |
| W06 | organization definition (pass-through vs elastic; existence vs robust) | **needs_qualification** | A2 excludes pass_through `(I4,I1)->[I1,I4]` -> 0 reactions/0 organizations; A5 counts elastic `I4+I1->I1+I4` -> 4 episodes/block and `organizational_maintenance=true` (repair count 3, recruitment true); A3/B4 report 0 panel self-maintaining; A1 MAINTAIN witness is off-panel homogeneous Rule-232. |
| W07 | closure-kind labels / panel categories | **needs_qualification** | A2 classes, A3 5 categories, B4 derived predicates/categories and A4 status labels differ; A3/B4 category agreement 11/13 (differences 110, 54, declared class/cap differences) and algebraic counts 13/13; all agree 0 panel organizations self-maintaining. |
| W08 | predicate truth tables (A1 vs B4) | consistent_with_declared_scope | A1 7 base +2 derived, 128 assignments, 8/72 valid; B4 12 base +9 derived, 4096->1728, 21 atoms, 420 ordered implications, 54 valid/366 countermodels; shared ORG_UNIT/MAINTAIN formulas identical and shared 9-atom implication set identical. |
| W09 | panel sets and caps | consistent_with_declared_scope | A3=13 rules; B4=A3+`8`; A4=12 (omits 60/102, adds 8/170/204 controls); B1/B2=A3 panel; B6=11-rule screen; horizons 14..100000. All declared; compare only on common panel/model. |
| W10 | restoration / gauge categories | **needs_qualification** | Single-cell: exact 2, gauge 1, initial gauge 0 (A5/B1/B3 agree). Region 18-scan: dynamic 2 (1 exact+1 gauge) plus initial gauge 1; A5/B3 report restored 3/18, B1 records initial_class_member separately and reports 2 strict (1 exact+1 restored_class of 44 ops). Same categories, different counting rule. |
| W11 | species/org/core counts (7 vs 19 vs 9,17,18,21 etc.) | **needs_qualification** | Round-13 44=19 seed+25 composite, 1757 experiments; A2 org sizes 7 (own), 19 (read), 9/17/18/21 (committed; cores 9/17); A3 28 species; A4 81 molecules+26 interfaces=107. Universe-dependent exact counts, not one object. |
| W12 | hidden lattice stepping in prediction paths | consistent | AST closure of B3 prediction functions (16 local functions) contains no `ring_step`/`line_step`; monkeypatch test exists; predictor_lattice_steps=0; independent X0/X250 and Y0/Y250 hashes plus 751 recurrence checks reproduce exactly. |

## 4. Axiom / overclaim / modality audit results

**15/15 checks pass.**

- **AX01 (consistent_with_declared_scope):** A3 candidate rules `[]`, B4
  organizational_self_maintaining count 0, A2 full_organization_realization_found
  false, A4 proxy_duplication/amplification 0.  Negative panel classifications are
  consistent with positive witnesses only after scope: A1 MAINTAIN uses off-panel
  Rule-232 all-ones ring-16 (232 absent from every panel); A5
  organizational_maintenance=true is an existence-based declared composite predicate
  for the 5-wall (3/320 slack restorations + q=4 recruitment) and recruited 7-wall
  (recruitment only) rows; B3 repeated maintenance true only
  for its declared 4-module alignment-slack schedule while the robust
  arbitrary-damage claim is refuted; B6 A4 is a resource-repaired phase-0 protocol
  with no reproduction-with-heritable-variation; B2's self-construction construct is
  explicitly non-ECA (ECA scan is copying-class only).
- **AX02 (consistent):** 144 lane claim rows, all allowed statuses; 39
  asymptotic/unbounded/universality/arbitrary keyword hits, 0 unqualified; 11
  `refuted` claims preserved (including Rule-110 universal-restoration refutation,
  Rule-54 robust-maintenance refutation, A2 asymptotic overclaim refutation).
- **AX03 (consistent):** 21 claim-field and 54 notes-field prohibited-term hits; all
  are negated scope disclaimers, declared formal labels (e.g. perturbation-universality
  obstruction), or source-audit meta-discussion; 0 unqualified biological-agency /
  actual-life / physical-constant / completed-theory / quantum / relativistic claims.
- **AX04 (consistent):** `sources/round14_findings.md` has 8/8 candidate verdict rows
  `Partially novel at most` and the safe-claim sentence; C14–C21 all carry
  "partially novel at most"; C22–C25 broad concept/structure novelty rows are
  `refuted`; no unqualified strong-novelty phrase in lane claims or notes.
- **AX05 (consistent):** hidden-lattice audit as W12; other lanes' `predict*`
  helpers (`sustained_org` only) contain no lattice stepping.
- **AX06 (needs_qualification):** no lane claims automatic bounded discovery of a
  full panel organizationally self-maintaining ECA organization; positive witnesses
  must be reported with their declared predicate/off-panel/protocol/non-ECA scope.
  The organizational/repair/recruitment/reproduction/closure claim family (105 rows)
  all carry declared scope markers in their assumptions/objections (0 missing).
- **AX07 (needs_qualification):** B4's classification precedence leaves **144 of
  1728** constrained truth-table models unclassified (`NONEMPTY=false, ALG=false,
  REAL=true, PERSIST=false`); all 14 panel records are classified, so the panel
  claim is unaffected but the precedence is not a total partition of the Boolean
  space.
- **AX08 (consistent):** Round-13 Rule-110 glider (7 spreading/1 annihilated) and
  Rule-184 car (6 bounded_other/1 annihilated) baselines match; Rule-54 robust
  maintenance and reproduction obstructions preserved; negative results retained.

## 5. Independent re-derivation results

**79/79 checks pass** (see `results.json["rederivation"]` for every value).

- **RC01:** own pure-shift census matches recorded counts (110 5; 54 4/6; 184
  33/353); bench arithmetic: 12 rules x 32,476 words = 389,712, 69,513 phase checks,
  5,474 candidates; A3 13-rule arithmetic: 5,481 orbits, 425,958 states = 13 x
  32,766.
- **RC02:** A1 and B4 truth tables recomputed exactly (128/72/8/64; 4096->1728/21/
  420/54/366); A1 25-row headline ledger (6 valid, 19 invalid all covered by concrete
  case vectors); B4 49 consistency rows all true.
- **RC03:** own all-256 single-cell line scan (n=32, anchor 16, H=14) reproduces the
  committed one-step set (16 rules), ever set (56), multi-wave set (46) and every
  per-rule event list for all 56 rules; ring conservation for Rules 170/184/204 over
  2046 states each (6138 checks, 0 violations); construct counts 3 births/6
  materials/3 generations and negative controls match.
- **RC04:** A3 category/species/trial counts recompute from records; B4 category
  counts recompute; A3/B4 agreement 11/13 category, 13/13 algebraic; bench 81
  molecules + 26 interfaces.
- **RC05:** Round-13 44 species = 19 seed + 25 composite; 1757 experiments; 19 seed
  IDs == A2 own IDs; A2 organization sizes 7/19 and committed 9/17/18/21 with cores
  9/17; closed sets 32/358/1879; core00 internal 46 (0 unresolved), core01 54
  unresolved; A2 minimal-grain filter counts match.
- **RC06:** perturbation outcome-entry counts 2220 and baseline 15; exact outcome
  sums for r110 line (600/480), glider ring (602), car ring (160), Rule-54 single
  (320), region (44), timed (16), pairs (66), triples (20), region (36), timed
  (10+10), Rule-232 controls, 40 panel probes, 112 damage-repair ops, 42 recruitment
  cases.
- **RC07:** Rule-54 X0/X250 hashes and 751 recurrence checks (0 failures); 80,000
  distinct shifted cycle rows; perturbed Y0/Y250 hashes and Y250=shift_238(Y0);
  schedule 1600 events / 1601 inclusive / 400 recurrence shifts / 8000 lookup rows;
  80,000 phase-cell scan sums; 18-region scan sums.
- **RC08:** Lean 40 public + 27 private theorems, 0 forbidden tokens, test expects
  40 names matching source, 15 claim rows.
- **RC09:** 90 recorded path+sha256 pairs exist and match; 10/10 manifest results
  hashes match; shared constants `8a09..`, `9b6e..`, `08ac..`, `9b9f..` agree across
  lanes and prior Round-12/Round-13 sources.
- **RC10:** independent ring identities for Rules 0/255/170/204/184/90 over ring
  widths 1..8: 6 x 510 = 3060 state checks, 0 failures.

## 6. Verdict ledger summary

30 entries: **17 consistent, 5 consistent_with_declared_scope, 8
needs_qualification, 0 conflict**.

- `consistent`: W01, W02, W04, W12; AX02, AX03, AX04, AX05, AX08; RC01, RC02,
  RC03, RC06, RC07, RC08, RC09, RC10.
- `consistent_with_declared_scope`: W08, W09; AX01; RC04, RC05.
- `needs_qualification`: W03 (background family), W05 (species IDs), W06
  (organization definition / pass-through vs elastic), W07 (closure-kind labels),
  W10 (initial-gauge restoration counting), W11 (universe-dependent counts), AX06
  ("discover self-maintaining organization" vs negative panel classifications),
  AX07 (B4 precedence coverage gap).
- `conflict`: none found.  Every audited lane quantity reproduced or reconciled to
  a declared definition/scope; the only exact gaps are qualifiable scope issues
  (AX07 truth-table precedence, W10 restored counting, W06/W07 label crosswalks).

## 7. Key discrepancies / qualifications for integration

1. **"Organizational self-maintaining" is definition-dependent.** A3/B4 report 0
   panel candidates; A5's Rule-54 5-wall row is `organizational_maintenance=true`
   under an existence-based composite predicate; B3's positive repeated maintenance
   is alignment-slack defect erasure/restoration under a declared 4-module schedule
   and its robust arbitrary-damage claim is refuted; A1's MAINTAIN witness is the
   off-panel homogeneous Rule-232.  Never report A5/B3/A1 positives as automatic
   discovery of a panel organizationally self-maintaining ECA organization (AX01,
   AX06, W06).
2. **Rule-54 background family.** Pure-shift `00010111` p8 and general cycles
   `0001`/`1000` family are different declared backgrounds; state the family with
   every Rule-54 organization/species count (W03).
3. **Species/organization counts are universe-dependent.** 7 (A2 own elementary),
   19 (A2 read 44-species), 9/17/18/21 (A2 committed table, cores 9/17), 28 (A3
   panel total), 107 (A4 81+26) are exact for their vocabularies/caps; do not
   merge them (W11, RC05).
4. **Species IDs are lane-local.** Same kinematic class has different canonical IDs
   across A2/A3/bench; cite lane-qualified ID plus `(q,d,width)` (W05).
5. **Initial gauge counted differently.** A5/B3 `restored_count=3/18` includes one
   `initial_gauge` t=0 row; B1 excludes `initial_class_member` from repair and
   reports 2 strict.  Report both or use B1's strict criterion (W10).
6. **Panel category labels.** A3/B4 agree 11/13 (Rules 110, 54 differ by declared
   class/cap); A4 uses a third 12-rule panel/status vocabulary.  Use a crosswalk
   (W07, RC04).
7. **B4 classification precedence gap.** 144/1728 constrained Boolean models are
   unclassified by the declared precedence; panel records are unaffected (AX07).
8. **Provenance/hashes clean.** All lane manifest hashes and recorded prior hashes
   match; shared Rule-54/Rule-110 witness hashes agree (RC09).

## 8. Limitations and residual risks

- Read-only audit: findings are reported with exact witnesses; target lanes were not
  edited.  Integration must decide whether to add owner/round/test_command manifest
  keys, rename bench claim IDs, or add a catch-all B4 category.
- Independent re-derivation covers shared quantities, truth tables, the all-256
  reproduction scan, Rule-54 recurrence/hashes and structural ring identities; it is
  not a full independent replay of every lane pipeline (C1 `org-adv` owns fresh-code
  replication/attack of A1–A4/B1–B4).
- Keyword overclaim/novelty scans are heuristic with explicit context windows; every
  hit and context is recorded in `results.json` so a reviewer can inspect borderline
  wording.  Search-based absence of prior art is not a proof.
- Claim IDs are bare/prefixed inconsistently across lanes; all cross-lane citations
  in the final report must be lane-qualified.
- All statements are finite-cap exact results; bounded scans never prove asymptotic
  or unbounded claims.

## 9. Next step

Integration should: (i) use the W06/W07/AX01/AX06 crosswalk whenever summarizing
"self-maintaining organization" results; (ii) carry the background family and
species vocabulary with every Rule-54/Rule-110 count; (iii) state the initial-gauge
exclusion rule in any restoration summary; (iv) optionally add the four missing
manifest metadata keys and a B4 catch-all classification; and (v) keep this lane's
verdict ledger as the Round-14 specification/consistency reference.
