# Round-14 lane C1 (`org-adv`) — fresh non-importing replication and attack

Owner: `round14-org-adv`. Round: `14`. Owned paths:
`experiments/round14_adv/`, `tests/test_round14_adv.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round14_adv.run_all   # ~35-40 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round14_adv.py
```

**Evidence type:** exact finite Boolean / integer enumeration, fresh independent
ECA simulation (bitwise ANF form validated against naive tuple steps), and
SHA-256 over deterministic ASCII. No floating point, no RNG, no wall-clock or
unordered-iteration dependence, and **no target-lane module imports** (verified
by static AST audit in `targets.ast_audit`). Target `data/results.json`,
`claims.tsv` and `manifest.json` are parsed as data only with recorded SHA-256;
prior committed Round-12/13 JSON files used as data are hashed as well. Every
check is bounded by declared finite caps and target artifact values; bounded
scans never prove asymptotic or unbounded claims. No biological-agency,
actual-life, physical-constant, completed-theory, quantum or relativity claim
is made.

## 1. Conventions (fresh implementation)

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring/line cell `i` is bit `i`, cell 0 leftmost; ring neighbours `i-1,i+1 mod n`;
  open line uses declared boundary bits at `-1` and `n`.
- Shift `shift_s(w)[i] = w[(i-s) mod n]` (pattern moves right for `s>0`).
- Pure-shift background: minimal spatial period `p` with `F_R(w)=shift_s(w)`;
  temporal period `L=p/gcd(p,s)`; phase row `B_t[i]=w[(i-s*t-phi) mod p]`.
  Raw `s in 0..p-1` and signed representative `s if s<=p/2 else s-p` are
  reported separately.
- Defect `D_t = X_t XOR B_t`; Rule-54 interface detector is the declared
  window-10 detector (unique left/right phase on cyclic windows; charge
  `(phi_R-phi_L) mod p`; gap-`<=W` same-pair clusters collapsed).
- Verdict labels: `replicated`, `replicated_with_qualification`, `refuted`,
  `underdetermined`.

## 2. Fresh-core validation

`core.py` implements bitwise ANF ring/line steppers and independent naive
implementations; 1,890 ring/line checks over the panel rules and widths 1..6
agree exactly. Pure-shift census (minimum period words p<=14) reproduces the
benchmark source counts (32,476 words per rule; per-rule orbit counts
0:1, 110:5, 54:6, 184:353, 30:5, 45:5, 22:7, 90:14, 255:1, 8:1, 170:2538,
204:2538, 60:4, 102:4) and sum-of-periods phase-check counts (69,513 over the
12-rule bench panel).

## 3. Verdict ledger (field-level crosschecks)

`data/results.json["field_checks"]` contains one record per crosscheck
(`id`, `lane`, `target_path`, `reported`, `computed`, `match`, `verdict`,
`qualification`). Final ledger summary:

- `1086` field checks total, `1083` matched, `3` mismatched.
- Verdicts: `1065 replicated`, `19 replicated_with_qualification`,
  `0 refuted`, `2 underdetermined`.
- The two `underdetermined` records are A1 trajectory-hash payloads
  (`A1.R90.TRAJECTORY_SHA`, `A1.R184.TRAJECTORY_SHA`): row sequences and
  per-row SHA-256 hashes match exactly, but the lane-private canonical JSON
  payload used for the combined trajectory hash is not fully specified in the
  notes, so our independent reconstruction differs.
- The third mismatch is `PROVENANCE.MANIFEST_SCHEMA` (qualified): all manifest
  hashes match actual committed files, but two target manifests omit optional
  metadata keys (`competitive_org` manifest has no `test_command`;
  `org_discovery` manifest has no `owner`).
- AST audit: 0 import violations; every import is stdlib or
  `experiments.round14_adv`.

Per-lane check counts (matched):

| lane | checks | matched | notes |
|---|---:|---:|---|
| A1 org-formalism | 42 | 40 | 2 trajectory-hash payloads underdetermined |
| A2 org-discovery | 86 | 86 | background, species, networks, cores, reconciliation |
| A3 panel-org | 238 | 238 | census, backgrounds, grammar, 28 species replay, structural lemmas |
| A4 bench | 180 | 180 | census, 81 molecule replays, interfaces, constructs, aggregates |
| B1 perturbation | 48 | 48 | glider/car baselines, Rule-54 scan, recruitment, controls |
| B2 reproduction | 89 | 89 | templates, mutation edges, all-256, conservation, construct, aliases |
| B3 sustained/competitive | 200 | 200 | sustained protocol + A_n catalog + A5 witness |
| B4 cybernetic | 163 | 163 | truth table, O1–O7, gauges, 14-rule panel |
| C1 attacks | 25 | 25 | alternative conventions/encodings |
| C1 claims/provenance | 14 | 13 | 1 manifest metadata qualification |

## 4. Replicated central results (highlights)

### A1 org-formalism
- Predicate truth table: 128 models, 72 ordered implications, 8 valid
  (`MAINTAIN=>PERSIST/ALG/REAL/PERTURB_RECOVER/REPAIR/ORG_UNIT`,
  `ORG_UNIT=>ALG/REAL`) and 64 non-implications; headline ledger 25 entries,
  19 invalid all covered by concrete case vectors.
- Synthetic closure modalities reproduced: `strong_closure` (final {a,b,c},
  2 rounds), `weak_closure_unresolved`, `cap_escape_non_closure`,
  `foreign_non_closure`, `hierarchy_bounded` (orbit `{s1}->{s1,s2}->{s1,s2,s3}`),
  `vacuous`, and realize-hook separation.
- Concrete witnesses: Rule-90 line width 9 `000010000 -> 000101000` with exact
  initial/final SHA-256; Rule-0 annihilation; Rule-184 car ring-16 sequence;
  Rule-232 single-hole heal and pair-hole persistence; translation/background
  phase/readout/window/decomposition gauges all reproduced.

### A2 org-discovery
- Background census/selection reproduced for Rules 110 (5 classes),
  54 (4 classes, p<=8), 184 (33 classes p<=8, declared `01`), 0/255/30/90
  (1/1/3/6 classes p<=8) with exact words, `p`, raw/signed `s`, `L`.
- Independent algebraic organization analysis from the reported fresh-code
  reaction relations reproduces:
  - own elementary 19-species network: 70 reactions, descending sizes
    `[19,11,10,9,7]`, greatest fixed point 7, 32 closed sets, 1 organization
    (size 7), internal class counts `{annihilation:2, emergent_known:9,
    pass_through:1, unresolved:6}` and 6 internal unresolved pairs;
  - read-species 44-species network: 491 reactions, `[44,36,29,22,20,19]`,
    G=19, 358 closed sets, 1 organization (size 19), 25 internal unresolved;
  - committed Round-13 Rule-110 table (recomputed from prior JSON as data):
    1258 resolved reactive rows / 256 distinct masks, `[44,38,32,24,23,22,21]`,
    G=21, 1879 closed sets, 4 organizations (sizes 9,17,18,21), minimal cores
    sizes 9 and 17 with internal unresolved 0 and 54.

### A3 panel-org
- 13-rule census: 5,481 orbit total, 425,958 enumerated words (32,766 per
  rule), 0 failures; per-rule orbit counts exact.
- Algebraic concatenation grammar: 4 active elementary words and final 17
  words with 265 width-cap escape products for all 10 nontrivial rules;
  0 for Rules 0/255; reconstructed `canonical_words` equal the temporal orbit
  rows.
- Species replay: all 28 reported spatial species (110:2, 54:4, 184:6,
  170:8, 204:8) verified by exact own ring evolution from their declared shapes
  and alignments for 31 steps.
- Structural lemmas: Rule-0/255 exhaustive collapse (510 states each);
  affine set `{0,60,90,102,170,204,255}`; superposition 28,672 checks 0
  failures; identities F_170=shift_-1, F_204=id, F_90=shift_-1 XOR shift_+1,
  F_184 particle conservation (510 checks each); Rule-184 signed background
  charge 336 checks.
- Panel categories reproduced: `vacuous {0,255}`,
  `algebraic_only {30,45,22,90,60,102}`,
  `dynamically_closed_no_maintenance {54,184,170,204}`,
  `unresolved_non_closure {110}`, no self-maintaining candidate; maintenance
  trial sums 22/10/40 and 5 duplicate copies.

### A4 bench
- Census: 12 rules x 32,476 tested words = 389,712; 69,513 phase checks;
  5,474 candidate orbits (required 9-rule panel 397); all 12 selected
  backgrounds exact; held-out bitwise-vs-neighbour checks 744 ring + 1,344 line
  with 0 failures.
- All 81 reported molecule species replayed by exact CA evolution from their
  witness seeds (Rule 110:4, 54:5, 184:24, 170:24, 204:24, 0 failures);
  interface residue `d_lab = s*q (mod p)` holds on 26/26 interface species.
- Concrete constructs: Rule-110 glider ring-602 closed form 31 block times /
  18,662 cell comparisons, perturbation scan 7 spreading / 1 annihilates;
  shifted-ether ring-1120 diff counts `[11,67,123,179,235,291]`;
  Rule-184 car 61 steps / 9,760 comparisons and flips 6 bounded / 1
  annihilates; alternating wall particle count 40 for 46 steps, transient 35,
  period 2; Rule-90 duplicating rules list 16 and Lucas 33 steps / 2,970 cells;
  Rule-30 spans `2t+1`, final 61.
- Aggregate sums reproduced (81 molecules + 26 interfaces = 107 species;
  925 reaction probes; 3,441 molecule + 192 interface seeds = 3,633 attempts;
  702 maintenance checks; all proxy outcome totals). All 5 external provenance
  file SHA-256/bytes match.
- Cap sensitivity: q_max 2/3/8 counts `0/3/4` reproduced by filtering the four
  Rule-110 molecule q values; alternative backgrounds verified pure-shift.

### B1 perturbation
- Rule-110 glider line baseline (cells 150..157, width 600, horizon 60):
  `7 spreading / 1 annihilates / 0 identical`, per-cell details match exactly.
  Extended 142..168: 3 restored_exact / 3 annihilated / 21 spreading; full
  600-cell window: 204 restored_exact / 391 spreading / 5 annihilated with 7
  boundary-touched restorations, 197 unflagged, interior cone [60,539]
  160/315/5 (all exact).
- Rule-184 car line baseline `6 bounded_other / 1 annihilates`; car ring full
  160-cell scan `158 cap_no_cycle / 1 decayed_to_background / 1 other_cycle`;
  conservation 12,960 step-checks and ring widths 1..8.
- Rule-54 p=8 organization: initial SHA-256
  `8a09d02c...358c6` and x250 SHA-256 `9b6e6ef4...f751b` match; 751 exact
  recurrence checks `X_{t+250}=shift_238(X_t)`; window-10 inventory
  distribution `{5:186,4:16,3:48}` and 4 interaction episodes
  `[36,51],[81,96],[126,141],[157,172]`.
- Full 320-cell single-cell scan horizon 1000: `restored_exact 2 (cells 39,41),
  restored_class 1 (cell 43), other_cycle 16, cap_no_cycle 301` exact.
- Recruitment: only q=4 at pos 280 len 8 is absorbed (period 252, shift 240,
  7 interfaces); iterated q=4 at positions 100/20 both give period 254,
  shift 242, 9 interfaces; position/length scan 6/9 cycles and 3/9 strict;
  isolated q=4 resource cycle period 2/shift 2.
- Rule-232 controls: 16/16 single-hole repairs, 16 adjacent-pair stable,
  12 block holes stable, 3/3 non-adjacent two-hole samples recover.
- Rule-110 two-interface ring-1120 initial SHA-256 and diff counts `[11,67,91]`
  match.

### B2 reproduction
- Copy-competent template sets per rule reproduced: 29/104 line pairs
  (Rule-90/60/102 all 8, Rule-54/22 `{1,111}`, Rule-30 `{11}`, others none).
- Rule-90 template-11 waves `(2,2),(6,4),(14,8)` and trimmed rows exact;
  14 offspring copies checked; mutation relation 24 edges with heritable
  counts `24/13/13` for rules 90/60/102 and 0 elsewhere.
- All-256 single-cell scan: one-step duplication list 16 (exact list), ever 56,
  multi-wave 46.
- Conservation: Rules 170/204/184 ring states widths 1..10 = 2,046 each,
  0 violations; local identities exact.
- Declared 11-state construct: base and program-1 row SHA-256
  `327192a6...b7d1` / `440e474f...f6a5` match, initial/final words and births
  (t=7,13,19 at anchors 6,11,16), material consumption 6, max concurrent fresh
  objects 3, and negative controls (`inherit_off`, `sterile_child`,
  `no_material`, `single_material`) match.
- Readout/aliasing: Rule-255 coarse popcount 16 vs 0 isolated; Rule-90
  `11` at t=1 3 overlapping vs 0 isolated; half-window copies 2 vs 1; span
  readout misses `101->111` while word/popcount detect it; Rule-90 ring16
  sequence `[2,2,4,2,4,4,8,0,...]` vs line sequence; Rule-22 ring16 zero at
  t=8.

### B3 sustained-org / competitive-hunt / competitive-org
- Sustained organization: initial hash and x250 hash match; class size 80,000
  and 250 canonical classes; 4 modules (P0/P50/P100/P190) with exact patch
  radius-1 transient offsets and exact baseline recovery; predicted base block
  250/250 matches direct; direct perturbed prefix 2,501/2,501 rows match the
  shift-covariant prediction, 41 events (40 fully recovered), 91 transient
  rows and 2,410 recovered rows; perturbed recurrence 2,251 checks; horizon
  arithmetic 1,600 events and 1,600 collisions (1,601 inclusive).
- Phase-0 single-cell scan horizon 2500: restored cells `[39,41,43]` with
  exact 2, gauge 1, non-restored 317, I1-adjacent restorations 0.
- Exhaustive phase x cell scan (80,000 perturbations, delay cap 8):
  `initial_gauge 16, exact_same_time 428, gauge 222, no_reentry 79,334`;
  exact delays `{2:107,3:107,4:107,5:107}`; 222 phases with exact restoration;
  28 missing phases exactly the collision-neighbourhood bands; outcome digest
  `dac3e226...c652` matches exactly.
- Region scan 18 cases horizon 1000: 2 dynamic (1 exact, 1 gauge), 1 initial
  gauge, 15 non-restored; out-of-basin controls first-mismatch counts
  `[2,3,2,2,2,1]` and no class re-entry through T=100,000.
- Competitive-hunt: Rule-54 general temporal-cycle background `F(1000)=1101`,
  not pure-shift; catalog `A_2..A_12`+M/P/BG all periods/components/defect
  counts and cycle hashes match (including A4 `cycle_rows_sha256
  ae0636d7...9d47`, `cycle_key_sha256 c9f37e71...c9b`); resource injection
  48 checks; odd-order anchor invariance 65 checks; growth `A_n -> A_{n+1}`
  255/255 with exact per-order M/P safe-anchor counts; A4 phase-0 component
  damage alone -> A3 and one-resource repair 118/118; negative controls.
- Competitive-org A5: witness initial hash/recurrence/episodes, single-cell
  horizon 2500 restored cells `[39,41,43]`, recruitment periods/shifts and
  predicate-separation triples reproduced. Bounded background/droplet search
  and reproduction obstruction counts were data-crosschecked with declared
  qualification (not fully re-enumerated).

### B4 cybernetic
- Truth table: 4,096 unconstrained assignments, 1,728 after axioms, 420
  ordered pairs, 54 valid / 366 non-implications; valid implication set
  reproduced. Headline ledger 50 entries, 36 invalid covered, 0 valid
  violations.
- Obstructions: O1 Rule-0 line step annihilation and ALG-without-REAL;
  O2 Rule-90 `X->2X` realization; O3 Rule-184 ring-12 defect count 1 list
  (17 entries), cycle period 12, 0/4 perturbation recovery, 0/2 repair, 0/4
  recruitment; O4 unary growth table 2^r, width-cap 2 FIX+ESC+FIN=false,
  species-cap 8 escape, uncapped 6 rounds 64; O5 exhaustive maps |S|<=4
  (288 maps, 4,042 map-A checks, 63,002 map-A-P checks, 0 mismatches) plus
  Rule-0/184/255 ring-8 cycles; O6 Rule-184 local identity, 4,606 ring states
  conservation, 4,084 non-weight-1 N=12 states, 36 single-particle states,
  16 duplicating rules, modular-charge table, monotone Rule 0/255;
  O7 probe partitions 16 classes of size 16 (weight<=1) and 128 of size 2
  (weight<=2), alias witnesses rules 0/8 and 0/128, Rule-184 horizon gap
  trace `1x8,0x5`, Rule-110 non-congruent weight map.
- Gauges: all 7 witnesses reproduced (background flip defect counts, phase
  relation 5/5, cap chain `s1->s2->s3`, decomposition atomic vs parts, objective
  threshold, readout fine/coarse traces, reflection mirror map + 3,840
  conjugacy checks 0 failures and oriented positions).
- Panel (14 rules, uniform single-defect class): categories reproduced
  `vacuous 2 (0,255)`, `algebraic_only 9`, `dynamically_closed_no_maintenance
  3 (184,170,204)`, `organizational_self_maintaining 0`; per-rule PERSIST,
  REAL, ALG and algebraic counts/escapes match.
- Sufficient-condition trace family counts (448 traces, 14 reproduce-true,
  0 violations) were crosschecked as data with qualification.

## 5. Adversarial convention attacks

All attacks are recorded as check records in `ATTACK.*`:

- **Shift direction / raw vs signed:** raw `s` and signed representative match
  all selected backgrounds `(110,54,184,170) = ((-4,10),(-3,5),(1,1),(-1,7))`;
  reversing the shift-sign convention leaves the Rule-54 p<=14 orbit count
  unchanged (6) while mapping `s -> (p-s) mod p`. Verdict
  `replicated_with_qualification`.
- **Background selection:** Rule-184 selected word differs by declared policy
  (`A4 00000001` max-p vs `A2/A3 01`), both verified pure-shift; Rule-54 `0001`
  general temporal cycle is not pure-shift; Rule-110 uniform-0 background keeps
  the same 17-word syntactic algebraic closure but 0 spatial species. Verdicts
  qualified, no contradiction.
- **Phase sign:** `B_t(phi=1)=shift_1(B_t(phi=0))` for the Rule-110 ether
  (7/7 checks); re-signing time origin is a spatial relabeling.
- **Readout/window/decomposition:** Rule-232 fine vs coarse readout traces,
  Rule-184 car full vs `[0,4)` window, atomic `X` vs parts `A,B`, Rule-255
  coarse popcount vs isolated copies all reproduced exactly.
- **Ring vs open block:** Rule-90 ring-16 copy counts wrap/cancel to all-zero at
  t=8 while the line keeps copies; Rule-22 ring-16 also reaches all-zero at
  t=8.
- **Caps:** unary concatenation max_rounds 3 vs 6 gives 8 vs 64 species;
  width-2 fixed point has FIX+ESC and FIN=false with untruncated next
  `{111,1111}`; species cap 8 gives FIX+ESC+FIN=false; Rule-110 q_max
  2/3/8 counts `0/3/4`.

## 6. Cross-lane disagreements and reconciliation

Recorded in `lane_details.C1_claims_provenance` and A2 reconciliation:

1. **Panel membership differs by lane:** A2 discovery subset
   `{0,30,54,90,110,184,255}`; A3 13 rules; A4 12 rules (adds control 8,
   no 60/102); B4 14 rules (adds 8,170,204,102,60 and requires 9).
2. **Selected backgrounds differ as declared:** Rule 184 A4 max-p
   `00000001` (p=8) vs A2/A3 `01` (p=2); Rule 54 pure-shift `00010111` (p=8)
   vs general temporal cycle `0001` (p=4) in A3/B3/B1 recruitment.
3. **Species counts differ by vocabulary/caps:** Rule 110 A2 19 elementary
   species vs A4 7 (4 molecules + 3 interfaces) vs A3 2; Rule 54 A2 4
   minimal-grain atoms vs A4 7 vs A3 4; Rule 184 A2 4 atoms vs A4 31 vs A3 6.
   These are different declared objects (seed/span/q/t0 caps, minimal-grain
   decomposability filter, background), not contradictions.
4. **Panel categories A3 vs B4 agree 11/13** on common rules; differences:
   Rule 110 (`A3 unresolved_non_closure` vs `B4 algebraic_only`) and Rule 54
   (`A3 dynamically_closed_no_maintenance` vs `B4 algebraic_only`) are declared
   uniform single-defect ring-12/14/16 class vs multi-wall/spatial-species
   dynamic closure differences. B4 itself records 11/13 agreement.
5. **Schema/metadata gaps:** bench claims use `BENCH-01` prefixed ids while the
   brief requests unprefixed ids; `competitive_org` manifest omits
   `test_command`; `org_discovery` manifest omits `owner`. All manifest
   `results_sha256`/`results_bytes`/`source_sha256` values match actual files.
6. **Claim wording:** `org_discovery` claim 15 has status `refuted` while its
   statement is the refuted overclaim (asymptotic/unbounded theorem); no
   positive overclaim is asserted. `cybernetic` claim 14 has status `proved`
   for the statement that naive implications are refuted. All
   agency/physics/actual-life term occurrences are in explicit negated
   disclaimers (7 occurrences, 0 affirmative).

## 7. Limitations and open risks

- All checks are bounded by declared caps and target field values; a bounded
  scan never proves unbounded or asymptotic claims. Our replication does not
  replace the target lanes' own full search suites.
- A2 discovery/reaction generation, A4 proxy discovery, B3 competitive-hunt
  reproduction/bounded screen, and B4 sufficient-condition trace enumeration
  were crosschecked field-by-field as data (flagged
  `replicated_with_qualification`) instead of fully re-enumerated; the central
  exact certificates (census, species replay, networks/cores, perturbation
  protocols, catalog/growth/repair, panel) were independently recomputed.
- Two A1 combined trajectory hashes are `underdetermined` (lane-private
  canonical serialization); row contents and per-row hashes match.
- `proved` status in target claims is used for exact finite-cap
  enumeration/certificates; readers must preserve the declared finite caps.
- No biological-agency, actual-life, physical-constant, completed-theory,
  quantum or relativity claim is made; organization/maintenance/repair/
  recruitment/reproduction are operational terms under declared finite
  definitions.

## 8. Next step

Use this C1 ledger as the Stage-C acceptance matrix: (i) resolve the two
lane-private trajectory-hash serializations and the two manifest metadata gaps
at parent integration; (ii) run a targeted follow-up on A2 Rule-110 species
counts under a single harmonized vocabulary/background policy if the parent
wants cross-lane species-count comparability; (iii) extend the B3
competitive-hunt search (reproduction/fission, wider rings) and A4 proxy
discovery beyond the current data-crosscheck scope with matching finite caps.
