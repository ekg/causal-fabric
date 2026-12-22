# Round-13 lane C2 (`spec-adv`) — adversarial specification, axiom, reconciliation and schema audit

**Owner:** `round13-spec-adv`.  **Owned paths:** `experiments/round13_spec_adv/` and
`tests/test_round13_spec_adv.py`.  **Read-only on every other Round-13 lane** (A1–A9,
B1–B3, `sources/round13_*`, `proofs/lean/Round13.lean`, `tests/test_round13_lean.py`).

Status labels used: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact integer / Boolean /
rational (`fractions.Fraction`) / GF(p) arithmetic plus SHA-256 over declared
serialisations.  No floating point, no SVD, no random sampling, no wall-clock
dependence.  Audited lanes are parsed as JSON/TSV/text data only; no other lane's
Python code is imported.

Reproduce from the repo root:

```bash
python3 -m experiments.round13_spec_adv.run_all              # ~8 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round13_spec_adv.py
```

Outputs: `data/results.json` (`schema`, `conventions`, `axioms`, `rederivation`,
`verdict_ledger`, `totals`, `scope_limits`), `manifest.json` (results + repo-relative
source hashes incl. test), `notes.md`, `claims.tsv`.

## 1. Scope and canonical conventions

This lane audits the ten merged Round-13 lane deliverables (`round13_refdom_formalism`,
`refdom_discovery`, `closure_chemistry`, `closure_theory`, `topo_charges`,
`intrinsic_id`, `bench`, `domain_sim`, `cybernetics`, `unified`) plus the source-audit
artifacts (`sources/round13_*`) and Lean lane artifacts
(`proofs/lean/Round13.lean`, `proofs/lean/round13/claims.tsv`,
`tests/test_round13_lean.py`).

Own recomputation conventions (project canonical):

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; ring cell `i` = bit `i`, cell 0
  leftmost, neighbours `i-1, i+1 mod N`; `shift_s(w)[i] = w[(i-s) mod p]` (moves right
  for ``s>0``); raw `s in 0..p-1` and signed representative in `(-p/2, p/2]`.
- Both vacuum-phase coordinates used by the audited lanes are implemented explicitly:
  `phase_minus(phi)[i] = w[(i - s*t - phi) mod p]` and
  `phase_plus(phi)[i]  = w[(i - s*t + phi) mod p]`.
- Rule-110 ether: `w = 00010011011111`, `p = 14`, raw `s = 10`, signed `s = -4`,
  `L = 7`, verified by exhaustive enumeration `p <= 14` (5 pure-shift classes).
- Rule-110 ring-1120 witness: initial row = ether everywhere except interval
  `[281,302)` replaced by lookup offset `+6` (`phase_minus 8` = `phase_plus 6`),
  horizon `420`, sampled times `0,84,168,252,336,420`.

## 2. Method

Four audits, each returning explicit checks with exact witnesses (`witnesses` W01–W12,
rederivation sections RC01–RC08, axioms AX01–AX07 in the ledger):

1. **Schema/path/integrity** (`audit_schema`): for each of 10 lanes — manifest parse,
   required keys (`lane`, `results_file`, `results_sha256`, `source_sha256`,
   `command`), `results_file == "data/results.json"`, results existence/parse/SHA-256,
   source-map entries/hashes/coverage (`run_all.py`, `notes.md`, `claims.tsv`, test
   file, all lane `.py`), `run_all.py`/`notes.md`/test existence, claims 9-column exact
   header, field non-emptiness, allowed status set, unique/unprefixed IDs, owner format
   `^round13-[a-z0-9-]+$`, round `13`, command matches module; plus `sources/round13_*`
   and Lean artifacts.
2. **Convention declaration table and conflict witnesses** (`audit_conventions`): 13
   fields × 10 lanes with text anchors:
   `eca_rule`, `bit_order_ring`, `shift_sign`, `vacuum_phase_coordinate`,
   `background_selection_gauge`, `domain_segmentation_boundary`,
   `morphism_charge_lift`, `velocity_representation`,
   `observation_readout_interface`, `canonical_ids`, `closure_operator_grammar`,
   `caps`, `arithmetic_field`.  Each declaration value is anchored to exact substrings
   of the lane's own `notes.md`/`claims.tsv`/`data/results.json`/`manifest.json`.
3. **Axiom/scope/overclaim audit** (`audit_axioms`): claim-family cataloguing
   (`reference_free`, `intrinsic`, `morphism`, `charge_conservation`, `finite_closure`,
   `combinatorial_chemistry`, `hierarchical_organization`, `breakdown`,
   `self_constructing_reproducing`, `exact_predictive_computation`,
   `domain_aware_simulator`); asymptotic/unbounded wording scan (46 hits, all
   qualified); prohibited-term scan (physics/agency/biology/quantum etc., 68 hits,
   all negated or source-audit meta-discussion or declared formal labels); reference-free
   gauge/background qualification and declared-choice inventory; static AST scan for
   hidden lattice updates in prediction paths; novelty-phrase scan vs
   `sources/round13_findings.md`.
4. **Independent re-derivation/reconciliation** (`audit_rederivation`): own exact
   code recomputing shared quantities from committed Round-13 JSON and committed
   Round-11 input data; target lanes are parsed as data only.

## 3. Schema / integrity audit results

- 295 contract checks across 10 lanes + source audit + Lean artifacts: **0 violations**.
- All 10 manifests parse; required keys present; results hashes, source-map entry
  hashes, and test-file mappings match committed files; all claims files have the exact
  9-column header, 9 fields per row, allowed statuses, single owner of the required
  form and round `13`.  All 10 test files and `run_all.py` exist.
- `sources/round13_claims.tsv` has 47 rows with the exact 9-column header,
  owner `round13-source-audit`, round `13`, allowed statuses.
- `proofs/lean/Round13.lean`, `proofs/lean/round13/claims.tsv` and
  `tests/test_round13_lean.py` exist and satisfy the schema checks.
- **27 non-blocking hygiene deviations** (no contract violation):
  - 9 lanes: `manifest.lane` uses the directory spelling (`round13_<name>`) while
    `claims.tsv` owner uses the board hyphen spelling (`round13-<name>`);
  - 1 manifest (`round13_domain_sim`) uses `round13-domain-simulator` instead of the
    directory name;
  - 6 manifests lack an `owner` key; 8 lack `test_command`; 2 lack `parameters`
    (metadata only; all required keys present);
  - cross-lane duplicate claim IDs: 6 lanes reuse bare numeric IDs `01..` (contract
    asks for unprefixed IDs, so this is expected, but reports must cite lane + ID).

## 4. Convention conflicts: verdict ledger W01–W12

All 130 convention anchors are found (0 missing).  Highlights:

| id | topic | verdict | exact witness |
|---|---|---|---|
| W01 | ECA rule, bit order, ring update | consistent | rule formula in all 10 lanes; fast vs slow ring update equal on 56 Rule-110 states and 384 generic checks; `F(w)=shift_10(w)` |
| W02 | shift sign raw vs signed | consistent | `p=14, s_raw=10, s_signed=-4, L=7`; same ether in formalism and closure_chemistry; every lane distinguishes raw/signed |
| W03 | vacuum-phase sign & charge order | **needs_qualification** | `w[(i-st-8)] == w[(i-st+6)]` for all i,t; phase_minus lanes report `(left 8, right 6)`, topo_charges `(left 6, right 8)`, intrinsic_id `Q=rho_L-rho_R` `(left 6, right 8)`; multiset `{6,8}` and sum `0 mod 14` invariant |
| W04 | segmentation / boundary convention | **needs_qualification** | row `[281,302)`: exactly 4 admissible intervals `(281,300),(281,301),(281,302),(281,303)`; phases 0/6 agree on 480/1120 cells; forced inside `[281,299]`, first forced-outside `303`, overlap `[300,302)` length 3 (matches intrinsic_id); chosen reps: domain_sim canonical `(281,300)`, refdom_formalism `[281,302)`, topo_charges `b=303`; radius-7 window cores: 8-cell phase-8 core, 1087-cell phase-0 core, 25-cell interface band (a different object from a cell cut) |
| W05 | raw vs reduced velocity / clocks | **needs_qualification** | reduced `-1/2`, `2/3` agree; left clock `(q,e)=(2,-1)` (topo boundary) vs `(4,-2)` (closure_chemistry/intrinsic/refdom segmentation); `refdom L_t=(562-t)//2` equals topo `a(t)=281-ceil(t/2)` for all `t=0..420`; both boundaries valid 421/421 rows |
| W06 | background selection policy | **needs_qualification** | own pure-shift census `p<=14`: Rule-110 `{2,3,5}` classes at `p<=4,8,14`, Rule-184 353 classes at `p<=14` (matches intrinsic_id `n_shift_orbits` 353 and refdom_discovery); closure_chemistry (max-p `p<=8`) vs bench (observation fit) agree on 5 rules, differ on 184/30/22/90, bench absent on 8/170/204; bench disagreement words are verified pure-shift |
| W07 | closure operator / rewrite grammar | **needs_qualification** | three operators: closure_chemistry `P_{n+1}=P_n ∪ Products_2 ∪ bounded P_3`; closure_theory binary `Φ_G`; bench track path composition.  Own transitive closure reproduces all 9 bench histories (`110:[14,36]`, `54:[24,69,105,121]`, `184:[91,246,256]`, `30:[8,20]`, `45:[35,118,169]`, `22:[38,49]`, `90:[12,33,49]`, `0:[0]`, `255:[0]`) and unified C4; Rule-110 bench fixed point in 1 growth round vs closure_chemistry `capped_open` after 3 truncated rounds — different universes, no contradiction |
| W08 | caps, horizons and stale note hash | **needs_qualification** | `p_max` 4/8/14; horizons 220..100000; rounds 1..3.  **Exact discrepancy:** `round13_domain_sim/notes.md` §6 quotes sustained row-series hash `b49344...`, committed `results.json` has `74c022407a...`; this audit independently reproduces `74c022407a...` (2001 rows, 0 mismatches) |
| W09 | canonical IDs & Round-11 reconciliation | consistent | closure_chemistry IDs `R110-[MI]-<sha12>`; exact descriptor match maps 7 molecules to Round-11 (`S03..S08` seed; `N03` composite `R110-M-b03e3ef3236c`), 4 unmapped composite molecules, 33 unpaired interfaces; other lanes have distinct namespaces (track nodes, placements, psi labels) |
| W10 | window / readout / causal interface | **needs_qualification** | R13 lanes do not share the R11 causal-interface (backward-cone input) object: window/track observation (formalism, discovery, bench, intrinsic), `row_at` domain queries (domain_sim), Mealy sensor/actuator ports (cybernetics), zero-padded finite lines (closure lanes) |
| W11 | exactness / determinism / hidden lattice | consistent | no unseeded randomness; closure_theory seeded `random.Random(seed 1304)`; one display float (`covered_fraction_decimal`, refdom_discovery); wall-clock print only (intrinsic_id).  Static AST: no lattice step (`step_row`, `line_step`, `step_patch_bits`, `align_certificate`, `certify_rewrite_entry`) inside domain_sim simulator prediction methods (`run`, `row_at`, `advance_configuration`, `_earliest_onset`, `validate_configuration`); `domains.py` never references a step function; cybernetics induction uses one `q`-step local transition per residue class plus bounded direct-CA cross-checks |
| W12 | upstream Round-11 data schema | **needs_qualification** | `accounting.outgoing_species_counts` is a list of IDs for `emergent_resolved` but a dict for annihilation/unresolved/controls (both Rule 110 and Rule 54); `outgoing_species_multiset`/`outgoing_emergent` are consistent; all cross-lane nullspace recomputations (and this audit's) use the consistent fields |

## 5. Axiom / scope / overclaim audit results

- Claim families catalogued across all 146 lane claim rows: reference_free 16,
  intrinsic 8, morphism 14, charge_conservation 59, finite_closure 28,
  combinatorial_chemistry 28, hierarchical_organization 10, breakdown 0,
  self_constructing_reproducing 10, exact_predictive_computation 24,
  domain_aware_simulator 15.  No family-matched claim asserts a bounded/simulation
  result without a cap/bounded/finite/declared scope marker (`flagged = 0`).
- **Breakdown coverage gap (AX07):** no `claims.tsv` row mentions "breakdown"; the
  category appears only as machine-readable flags
  (`closure_chemistry`: `breakdown_present_final_round = true`,
  `breakdown_dominant_final_round = false` for Rule 110) and notes definitions.
  Integration should add a claims row if breakdown remains a headline classification
  output.
- **Asymptotic wording:** 46 hits; 0 unqualified.  Qualified cases include rule-refuted
  statements (closure_chemistry claim 13 is `status = refuted`), analytic schema
  theorems (closure_theory unary concatenation `P_n = {1^k : 1≤k≤2^n}`), bounded ranges
  (`t=0..420`), conditional tail statements (domain_sim uniform vacuum after `t=917`),
  and objection warnings ("bounded counts misread as asymptotic facts").
- **Prohibited physics/agency/biology terms:** 68 hits; all are negated scope
  disclaimers, source-audit meta-discussion of literature terminology, or declared
  formal level labels.  Three benign formal labels are recorded for optional wording
  cleanup: `effective physics` (cybernetics three-level programme name),
  `(physical witness)` (domain_sim negative-control label), `physical composition`
  (topo_charges strongest-objection wording).  No quantum/SR/physics/agency/biology
  claim is made.
- **Reference-free qualification (AX04):** 16 reference-free claims, all naming a
  declared gauge/background/cap; every lane carries gauge/background-sensitivity
  evidence.  The qualification is explicit in the ledger: "reference-free" always
  means relative to a declared orbit library / background-selection policy /
  vocabulary / certified catalogue (e.g. refdom_formalism outer-hull phase-0 gauge,
  refdom_discovery top-score `vocab_cap` heuristic, closure_chemistry max-p selection
  with aliasing witnesses, intrinsic_id priority tie-break with W1 background flips,
  domain_sim certified catalogue with H1–H6 hypotheses).  No lane claims a
  parameter-free or intrinsic vacuum.
- **Hidden lattice (AX05):** verified absent from the domain_sim prediction path
  (static AST + source scan); cybernetics induction certificate is an exact single
  block-transition proof per relative-phase residue class with bounded direct-CA
  cross-checks; closure_chemistry lattice re-injection is a certification step, not a
  prediction path.
- **Novelty (AX06):** `sources/round13_findings.md` states "partially novel at most"
  and names the required priors (Crutchfield–Hanson, Hordijk et al., Pivato, Redeker,
  Cook/Martínez, Fontana, von Neumann, Nutaro).  No lane claim makes a strong novelty
  claim (the only `novel` token is closure_chemistry's object-level "novel composite
  R110-M-...").  `round13_topo_charges` claim 14's Sausedo-Solorio abstract-only status
  is consistent with source-audit `R13-S09`.

## 6. Independent re-derivation results (84 checks, 0 failures)

### 6.1 Rule-110 ring-1120 witness (RC01)

Own construction and 421-step exact evolution: differing-cell counts at
`t=0,84,168,252,336,420` are `11,67,123,179,235,291` (all lanes reporting counts
match).  Both piecewise formulas verified row-by-row: refdom_formalism
`[L_t,R_t)` with `L_t=floor(281-t/2)`, `R_t=floor(302+2t/3)` (0 failures) and
topo_charges `a(t)=281-ceil(t/2)`, `b(t)=303+2*floor(t/3)+offset[t mod 3]` with
`offset=[0,-1,1]` (0 failures).  Charges: phase_minus `(8,6)` lifts `(-6,+6)`; phase_plus
`(6,8)`; multiset `{6,8}`, sum `0 mod 14`, raw lift 14.  Reduced velocities `-1/2`,
`2/3` in every lane.  Row hash serializations differ: the same logical initial row
hashes to `08ac3fb9...` (refdom_formalism/closure_chemistry, plain word) and
`a343ca15...` (topo_charges hex-header serialization); hash equality is not a valid
cross-lane reconciliation criterion, and the independent word hash is also computed
(`own_word_sha256`).

### 6.2 Reclassification of Round-11 unresolved entries (RC02)

Round-11 Rule-110 table: 544 entries = 96 annihilation + 238 emergent_resolved + 210
unresolved; unresolved pairs exactly 5 × 42: `S05+S03, S06+S03, S07+S03, S08+S03,
S08+S04`; spans `29..111` (median 80); max table-species width 27 (S02 width 31 never
appears in the table).  refdom_formalism internal sums all check out: cause counts
`0/90/42/77/1` sum 210; explained 132 = 90+42; `W_min<=4` 77; `W_min<=8` 133 (132 + 1
no-core); interface bands total 597 = simple 208 + third-or-defect 362 + nonmonotone
27; winding distribution sums 210; all exact chains have charge sum `0 mod 14`.

### 6.3 Closure, species counts and unified classification (RC03)

closure_chemistry Rule-110 primary recomputed from its committed 1757 experiments:
44 species = 11 molecules + 33 interfaces; 19 elementary (`origin=seed`) + 25 composite;
distinct productive reaction rules 131 (resolved experiments with any composite
outgoing ID); generating grammar size 150 = 19+131; per-round new species `[13,11,1]`;
round max new widths `[20,27,18]`; 4 self-constructing witnesses.  Bench transitive
closure histories reproduced for all 9 rules and unified C4 endpoints match.  Unified
12-rule panel table matches closure_chemistry panel fields exactly (12/12); unified
class counts `vacuous 7, ballistic 3, weak_fixed_point 1, open_combinatorial 1`;
criteria comparison `divergence_count=12`, `agreement_count=16`.

### 6.4 Table nullspace dimensions (RC04)

Own `Fraction` RREF and GF(p) rank on committed Round-11 entries (resolved + controls):
Rule 110: 353 testable rows, count rank 7, nullity 3 (basis spans topo_charges'
3 vectors), mod-2/3/5/7 nullities all 3.  Rule 54: 16 testable rows, rank 3, nullity 1
(basis span matches topo's `[1,0,1,0]`), mod-2 nullity 2, mod-3/5/7 nullity 1, brute
force mod-4 solutions 8.

### 6.5 Identifiability witnesses (RC05)

Rule-110 ether phase identification length `k*=5`; length-4 ambiguous word `1111`
at offsets 9,10.  Single-bit row (B_0 with cell 300 flipped) has two exact two-domain
decompositions: phase_plus-2 `[300,302)` charges `(2,12)` and phase_plus-8 `[300,301)`
charges `(8,6)`, both loop sum `0 mod 14` (row hash uses a different serialization
from topo_charges; logical row and decompositions match).  Rule-184 initial `101` on
ring 8: both one width-3 composite template `101` and two width-1 cars at cells 0,2
reproduce every row (0 mismatches).  Reflection symmetry exact list includes
`54,90,204,0,255,51` and excludes `110,184,30,170`.

### 6.6 Long-horizon event/recurrence counts (RC06)

Sustained multi-interface experiment: initial row reconstructed from declared phases
`[0,8,2,10,4,12,6]` and cuts `[160,322,480,641,803,961,1109]`; 2001 direct rows match
the declared schedule with drift `-2` per 4 steps (0 mismatches); row-series hash
`74c022407a907dac2e208c58836620a1c9c8ae9265f35a197f4dc574d257a804` matches results;
recurrence `X_4 = shift_{-2} X_0` verified.  Collision experiment: initial row
`[281,330)` phase 8 hash `e474c4dd...`; direct simulation reproduces onset `t=905`
with enclosed phase-0 domain length exactly 14 (`[932,946)`), reaction at `t=917`
uniform phase 8, 12 skipped window rows, direct row-series hash `cd0cab52...`, tail
`t=2001` hash `eb80147c...`.  **Notes discrepancy:** domain_sim `notes.md` §6 quotes
`b49344b2...` for the sustained row series, which is stale; `results.json` hash is the
reproduced one.

### 6.7 Cybernetics and bench consistency (RC07, RC08)

Rule-110 glider induction closed form verified at all 31 block times `t=0,3,...,90`;
Rule-184 car closed form all 61 steps; Rule-90 duplication all-256 scan gives exactly
16 rules `{18,26,50,58,82,90,114,122,146,154,178,186,210,218,242,250}`; Rule-184
2-cell block regulation valid policy counts `word 32, parity 2, left_bit 2,
right_bit 2`; constant open-loop maintaining input exactly `u=1`; mass/multiplicity
obstruction over 14 multisets.  Bench aggregate counts, zero-failure summaries and
Rule-110 census (5 candidates) are internally consistent.

## 7. Verdict ledger summary

27 ledger entries: **17 consistent, 10 needs_qualification, 0 counterexample**.

- `consistent`: W01, W02, W09, W11, RC01–RC08, AX01, AX02, AX03, AX05, AX06.
- `needs_qualification`: W03 (phase sign/charge order), W04 (boundary/segmentation),
  W05 (clock representative), W06 (background selection), W07 (closure operator),
  W08 (caps + stale notes hash), W10 (observation model / causal interface), W12
  (upstream Round-11 accounting type), AX04 (reference-free is relative to declared
  choices), AX07 (breakdown claims-ledger coverage gap).
- `counterexample`: none.  Every audited quantity reported by a Round-13 lane was
  reproduced or reconciled; the only factual discrepancy found is the stale hash in
  `round13_domain_sim/notes.md` §6 (results.json and independent recomputation agree).

## 8. Limitations and residual risks

- Read-only audit: findings are reported, not fixed.  Target lanes were not edited.
- All evidence is exact and finite; no asymptotic claim is made by this lane.
- Convention conflicts (W03–W08, W10, W12) are not mathematical errors: each lane
  declares its convention, but cross-lane synthesis must carry the sign/order/clock/
  boundary/selection/caps conventions explicitly.  Only the mod-14 telescoping
  identity, charge multiset `{6,8}` and reduced velocities are gauge invariant.
- Upstream Round-11 data schema inconsistency (`accounting.outgoing_species_counts`
  type) is inherited, not introduced by Round 13; cross-lane consumers must use
  `outgoing_species_multiset`/`outgoing_emergent`.
- The novelty audit accepts the source-audit's search-based "partially novel at most"
  verdict; absence claims are not proofs.
- Hash-serialization differences mean exact hash equality across lanes is neither
  expected nor tested; this audit reproduces the canonical row content and its own
  hashes.
- The breakdown category is present only as machine-readable flags and notes
  definitions, not as a claims row (AX07).
- `round13_domain_sim/notes.md` contains a stale row-series hash (W08/RC06); the
  results file and independent recomputation agree.

## 9. Next step

Integration should: (i) reconcile the phase sign/charge-order/clock/boundary convention
in `report_round13.md`/`README` using W03–W05 (report phase_minus charges `(8,6)` with
the notation that phase_plus reports `(6,8)`), (ii) correct the stale domain_sim note
hash or reference `results.json` only, (iii) optionally add a breakdown claims row and
rename the three benign formal labels, and (iv) keep lane-qualified claim IDs in
cross-lane citations (duplicate bare numeric IDs).
