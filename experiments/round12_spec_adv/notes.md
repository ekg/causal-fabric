# Round-12 lane C2 `spec-adv` — adversarial specification / axiom / cross-lane audit

Owner: `round12-spec-adv` (`experiments/round12_spec_adv/`,
`tests/test_round12_spec_adv.py`). Round: 12.

This lane is **read-only** with respect to every other Round-12 lane: it
parses committed lane artifacts as data (recording SHA-256), audits
definitions/conventions/caps/closure-modality claims and overclaims, and
independently re-derives selected shared quantities with its own exact
Boolean/integer/rational (`fractions.Fraction`) and modular GF(p)
implementations. No other lane's Python module is imported or called.
All arithmetic is exact; no floating point, numpy/scipy or random sampling is
used. Every finite scan carries an explicit cap.

Reproduce from the repository root:

```bash
python3 -m experiments.round12_spec_adv.run_all       # writes data/results.json + manifest.json (~13 s)
python3 -m pytest -q tests/test_round12_spec_adv.py
```

Artifacts: `core.py` (audit/rederivation implementation), `run_all.py`
(deterministic driver), `data/results.json`, `manifest.json`, `notes.md`,
`claims.tsv`, `tests/test_round12_spec_adv.py`.

Verdict vocabulary used in the ledger: `consistent`,
`consistent_with_declared_scope`, `consistent_with_qualification`,
`consistent_with_hygiene`, `needs_qualification`, `counterexample_found`,
`conflict`. Audit totals: **664 contract checks, 1 contract violation, 561
additional support checks, 0 additional violations, 6 hygiene deviations, 93
experimental lane claim rows, 132 integrated R12 claim rows, 12 convention
witnesses, 9 declaration gaps, 127 re-derivation checks (0 failures), 32
reconciliation checks (0 failures), 44 sustained checks (0 failures), 36
ledger entries, 0 adjudicated overclaims, 0 positive physical-contamination
hits**.

## 1. Schema / path / hash compliance and integrity (read-only)

Checked for all eight merged Round-12 experimental lanes (closure_model,
rule110_closure, panel_closure, bench, sustained, conserved_bridge,
cybernetic, hierarchy): manifest parse and required keys
(`results_file`, `results_sha256`, `source_sha256`, `command`, `lane`),
`results_file == "data/results.json"`, `results_sha256` and every
`source_sha256` entry rehashed from committed bytes, source map coverage of
`run_all.py`, `notes.md`, `claims.tsv`, the test file and every lane
`*.py`, exact 9-column `claims.tsv` header, 9 fields per row, non-empty
fields, allowed status labels, unique per-lane ids, owner format, `round ==
12`, `command == python3 -m experiments.<dir>.run_all`, and existence of
`notes.md`, `run_all.py`, `tests/test_round12_<dir>.py`, `__init__.py`.

**Contract result: 0 hash/path/key/header failures; exactly 1 contract
violation:** `round12_cybernetic` claim `CYB-05` has status
`refuted (naive claim); proved (one-generator exactness)`, which is not one
of the five allowed labels. The top-level integrated `claims.tsv`
normalizes `R12CYB-CYB-05` to `refuted`; the lane file itself remains
noncanonical and should be corrected by its owner/integration.

**Hygiene deviations (not contract violations; 6 entries):**

1. `manifest.lane` spelling vs claim owner: `round12_bench` (`round12_bench` vs
   owner `round12-bench`) and `round12_sustained` (`round12_sustained` vs
   owner `round12-sustained-long-horizon`).
2. Owner not equal to board lane name: `round12_cybernetic` (owner
   `round12-cybernetic`, board `cybernetic-criterion`) and
   `round12_hierarchy` (owner `round12-hierarchy`, board `hierarchy-growth`).
3. Cross-lane duplicate bare claim ids: 13 id strings `01`..`13` are shared
   among four lanes (`closure_model`, `conserved_bridge`, `panel_closure`,
   `rule110_closure`); ids are unique within each lane and become globally
   unique only after top-level prefixing.
4. Stale Stage-A note: `round12_conserved_bridge` still records
   `stage_a_crosscheck.missing_stage_a_directories =
   ["experiments/round12_rule110_closure","experiments/round12_panel_closure"]`,
   although both lanes are merged in this worktree.

**Support artifacts:** `sources/round12_claims.tsv` has 26 valid rows
(owner `round12-source-audit`, round 12); `proofs/lean/Round12.lean` exists
with **33 public theorems**, no `sorry`/`admit` tokens outside comments;
`proofs/lean/round12/claims.tsv` has 13 valid rows (owner
`round12-lean-closure`, round 12); `tests/test_round12_lean.py` exists.
Top-level `claims.tsv` contains **132 R12 rows** matching the lane counts
(closure 10, rule110 13, panel 13, bench 10, sustained 7, bridge 16,
cybernetic 12, hierarchy 12, source 26, Lean 13), all 9-column and with
legal statuses. Observation (not a lane violation): this worktree's
`proofs/lean/lakefile.toml` has no `Round12` target yet; the board assigns
that integration edit to the parent.

## 2. Convention declaration table and conflict witnesses

Declaration fields captured per lane in `data/results.json:
sections.conventions.table`: ECA rule; ring bit order; shift formula;
background/ether; species equivalence; canonical-ID namespace; composite
decomposition rule; closure-modality vocabulary; window/readout; causal
interface; conservation scope; finite caps; arithmetic field. Machine
findings:

| field | result |
|---|---|
| ECA rule | all 8 lanes declare `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; independent Rule-110 truth bits `[0,1,1,1,0,1,1,0]` |
| bit order / ring / shift | all declare cell `i`=bit `i`, cell 0 leftmost, `shift_s(w)[i]=w[(i-s) mod p]` (or `mod N`/`n`); Rule-110 ether 00010011011111 verified `F(w)=shift_10(w)=shift_-4(w)`, p=14, L=7 |
| background / phase | Rule-110 canonical word cycle 00010011011111→…→11110001001101 identical in closure_model, rule110_closure, panel, sustained; Rule-54 block cycle 0001/1011/0100/1110 verified; Rule-54 bench/cybernetic instead use pure-shift p=8 00010111 (F=shift_5, L=8); both are valid declared background families |
| raw vs signed shift | both reported by bench, panel, rule110_closure, sustained; **not reported** by closure_model, conserved_bridge, cybernetic, hierarchy (4 lanes; W03) |
| lab/ether velocity | bench and rule110_closure report lab `d/q`, raw ether `(d-s*q)/q` and residue `(d-s*q) mod p`; exact agreement verified (q=3,d=2: `2/3`, `-28/3`, residue 0; q=7,d=0: `0`, `-10`, residue 0; N01 q=30,d=-8: raw `-308`, residue 0). Panel/closure/hierarchy/sustained report lab only; cybernetic/bridge do not report frames (W05, 9 declaration gaps) |
| window / readout | A1/rule110/panel/hierarchy use minimal periodic window width = max phase span with declared readout in the canonical payload; bench uses defect span width and block-transducer `w`-bit state with `edge_bits` readout; sustained uses fixed `(q,e,shapes,steps)` templates; conserved_bridge uses leftmost-MSB local-density windows |
| causal interface | only bench builds a block transducer (q-step block, `n_L=max(0,q-d)`, `n_R=max(0,q+d)`, `input_bits=2q` exterior bits per q-block, state `2^w`, edge-bit readout, quotient states/entries); sustained uses a seven-domain interface schedule; cybernetic states event-driven sufficiency hypotheses H1-H6 without a transducer cost table; other lanes N/A. The bench `input_bits=6` for q=3 is per q-block (2 bits/step), not 6 bits/step |
| arithmetic | all lanes declare exact integer/Boolean/rational/GF + SHA-256; automated scan of all 8 lane source trees finds no `float(`, numpy/scipy imports, `math.sqrt` or random imports |

### 2.1 Conflict / consistency witnesses (12, exact in `sections.conventions.witnesses`)

| id | verdict | exact witness |
|---|---|---|
| W01 | consistent | identical ECA formula across 8 lanes; independent truth-table bits verified |
| W02 | consistent | `F_110(00010011011111)=00110111110001=shift_10=shift_-4`; 7-cycle matches closure_model canonical_words |
| W03 | needs_qualification | signed `s=-4` reported only by bench/panel/rule110_closure/sustained; raw-only/not reported in closure_model, conserved_bridge, cybernetic, hierarchy |
| W04 | consistent_with_declared_scope | Rule-54 block-shift p=4 cycle (panel/closure/sustained) vs pure-shift p=8 00010111 (bench/cybernetic), both verified; background choice changes verdicts |
| W05 | consistent | bench/rule110_closure velocity values agree exactly; ether residue reported only by them; panel/closure/hierarchy/sustained lab-only; cybernetic/bridge none |
| W06 | consistent_with_declared_scope | `reflected_rule(110)=124`, `reflected_rule(54)=54`; default no-reflection; panel reflection ablation merges R54-17802c6b1eaa + R54-8f61ae9554d1 → R54-866334033162 |
| W07 | needs_qualification | three ID namespaces: A1 canonical payload vs bench extended comoving-cycle key vs sustained lane payload; exact mismatching pairs in `witness` |
| W08 | needs_qualification | A1 23-row mapping omits retained R54-N01 and 8 decomposable-removed records; hierarchy/panel supply R54-2bc507f9e5c7 |
| W09 | needs_qualification | panel labels Rules 45,22,170,204 `strong_closure` with `interaction_domain_empty=true` (degenerate); bench/cybernetic call 45/22 vacuous on their backgrounds; vocabulary variants `*_bounded`/`*_cap_escape` |
| W10 | needs_qualification | hierarchy strict-width flag is max-new-width and cap-sensitive: primary 38→39 with min 20→16, secondary 38→37 false, relaxed cap ≥45 true, Rule-54 7,8,26,19 strict only rounds 1–3 |
| W11 | needs_qualification | all searches declare finite caps somewhere; sustained has no top-level `results.caps` (manifest.parameters + collision_certificate.caps); cybernetic manifest has no `parameters` key (caps in results.caps) |
| W12 | consistent | exact arithmetic declared by all lanes; zero float/numpy/scipy/random hits in lane sources |

## 3. Closure-modality / axiom / overclaim audit

- **Closure definitions** (`A1` `formalism.closure_modalities`): `strong_closure`
  = non-empty S, full declared-domain coverage, every outcome resolved in S,
  no unresolved/foreign/uncatalogued outcomes; `weak_closure/round_fixed_point`
  = `Phi(L)=L` with unresolved outcomes allowed; `hierarchy` = at least two
  consecutive growth rounds with strictly increasing measured defect width,
  bounded evidence only; `non_closure` = exact foreign/cap-escape or domain
  growth escape witness; `vacuous` = no persistent localized species in caps;
  precedence `vacuous > non_closure > hierarchy > strong_closure >
  weak_closure > undetermined_within_caps`.
- **Modality check results:** panel, rule110_closure and hierarchy follow A1
  definitions within caps; bench uses equivalent bounded names
  (`hierarchy_bounded`, `non_closure_bounded`); cybernetic uses six decidable
  predicates (FIN, FF, TOT, SEP, FIX, ESC) plus precedence; sustained is a
  collision-schedule certificate, not a closure operator. No lane states a
  bounded-round observation as an asymptotic/unbounded proof; the only
  unbounded-status statement is hierarchy's `conjectural / open`; rule110
  round-2 closure remains `non_closure`/cap escape bounded by `max_rounds=3`
  and `max_keys`.
- **Degenerate strong closure:** panel Rules 45,22,170,204 have empty
  approaching-pair domains and are explicitly flagged `degenerate strong
  closure`; they are not evidence of interacting closure. Bench/cybernetic
  label Rules 45/22 `vacuous` on their different primary backgrounds/caps;
  panel discovers bounded species on higher-period temporal-cycle
  backgrounds (R45 w5; R22 w5/11/4) and qualifies as cap/background-sensitive.
- **Hierarchy statistic:** rule110_closure primary reports `hierarchy=true`
  from max widths 38→39 while min width falls 20→16; secondary is 38→37
  (`hierarchy=false`); hierarchy relaxed width cap gives 38→45 true; Rule-54
  minimized widths 7,8,26,19 have a strict streak of 3 rounds before breaking
  at round 4. Thus the hierarchy flag is exact finite evidence only under its
  max-width operationalization and declared caps.
- **Overclaim scan:** 13 proved/asymptotic/unbounded/all-quantifier claims
  scanned; 3 unqualified pattern candidates were adjudicated
  `not_an_overclaim` (two manifest/hash statements independently verified by
  this lane's schema audit; one de Bruijn statement explicitly bound to
  supports k≤5 / k≤4). **Adjudicated overclaims: 0.** Convergence/finite-
  description phrase scan finds only bounded/disclaimer contexts in lanes.
- **Microscopic conservation scope:** 3 matching claims (panel Rule-184 bridge;
  conserved_bridge Rule-110 no-lift; cybernetic Theorem S ring-evolution
  sufficiency) all carry declared scope/qualifier; table-relative nullspaces
  in closure_model/rule110_closure/hierarchy/bench are explicitly labelled
  table-relative, never microscopic.
- **Intrinsic claims:** limited to Rules 0/255 vacuity (F_0=0, F_255=1 for all
  words; exhaustively checked on 256 width-8 configs each), Rule-90 no
  bounded-width rigid defect relative to uniform background (GF(2) additive
  proof A^(2^m)=S_{-2^m}+S_{+2^m}; bounded span sequence 2t+1 for t≤15),
  Rule-204 one-generator exactness (every k-cell word is XOR of k one-cell
  generators). Representation/cap/background/readout dependence is explicitly
  separated in cybernetic CYB-12; no unqualified intrinsic claim found.
- **Round-10 separation:** positive quantum/SR/physics contamination hits = 0
  (only the panel's explicit “No quantum/SR/physics” disclaimer line).
- **Novelty:** lanes make no positive novelty claim; the single raw “new
  invariant” phrase hit is the negated non-claim “not a new invariant”.
  Source findings (`sources/round12_findings.md`) assign “partially novel at
  most”/prior/refuted to every candidate, consistent with lanes' finite
  certificate positioning.

## 4. Independent exact re-derivation (own implementations)

`sections.rederivation` contains **127 checks, 0 failures**:

1. **ECA/backgrounds/census:** independent truth tables, Rule-110 ether shift
   and 7-cycle, Rule-54 4-cycle, Rule-184 alternating cycle; exhaustive
   pure-shift p≤14 census over nine panel rules: 32,476 primitive words per
   rule; Rule 110 = 36 hits / 5 orbits, Rule 54 = 43/6, Rule 184 = 4222/353,
   Rule 30 = 34/5, Rule 45 = 38/5, Rule 22 = 43/7, Rule 90 = 142/14, Rules
   0/255 = 1/1 (matches bench notes and rule110-closure ether census).
2. **Species certificates:** all **12** Round-11 Rule-110 catalogue species
   independently rebuilt from their `first_hit` seed words on an N=1120 ring
   and re-evolved: exact shape cycle, period-q anchor advance sum=d, minimal
   periodic width (0 failures). All **14** retained Round-11 collision species
   records independently verified from declared alignments (8 Rule-110, 3
   Rule-54, 2 Rule-184 alternating, 1 Rule-184 zero; 0 failures). R54-N01 is
   additionally verified by replaying its producing collision entry.
3. **Collision table census/replay:** 544 unique-tag Rule-110 entries;
   outcomes 96 annihilation / 238 emergent_resolved / 210 unresolved; 0
   resolved entries with >1 outgoing species; controls 19 Rule-110 / 6 Rule-54
   / 3 Rule-184-alt / 1 Rule-184-zero. Seven exact ring replays
   (`R110-00001` emergent N01, `R110-00113` annihilation, `R110-00137`
   unresolved, `R54-00001` emergent N01, `R54-00005` annihilation,
   `R184-00001/00002` annihilation) reproduce residual cell count and
   inclusive span exactly and match the outgoing emergent shape cycle.
4. **Rational nullspaces** (own `Fraction` RREF from committed Round-11
   tables): Rule-110 353 testable rows, 10 vars, rank 7, nullity 3; moment
   rank 10/nullity 0; Rule-54 16 rows, 4 vars, rank 3, nullity 1; moment
   rank 3/nullity 1; Rule-184 alternating 5 rows, 2 vars, rank 1, nullity 1;
   moment rank 2/nullity 0; Rule-184 zero 1 row rank 0/nullity 1. Committed
   conserved_bridge basis vectors satisfy all rows (1059/16/5 checks, 0
   failures). All match closure_model, rule110_closure, panel, hierarchy and
   conserved_bridge on their declared species sets.
5. **Local additive Q densities** (`Q_phi=sum_i phi(x_i..x_{i+k-1})`):
   de Bruijn transfer-graph cycle constraints built independently; modular
   rank at prime 1,000,000,007 combined with explicit trivial subspace
   (constant + coboundary, rank 2^(k-1)) and, for Rule 184, the independent
   particle-density null vector gives exact Q certificates: Rule 184
   nontrivial dimension 1 for k=1..8; Rules 54 and 110 nontrivial 0 for
   k=1..8; controls 90/102/0/255 nontrivial 0 for k=1..6; Rule 170 nontrivial
   2^(k-1) (zero constraints — all local additive densities conserved by the
   shift). **54/54 k-values certified exact.**
6. **Rule-184/170 bridges and raw-spin invariants:** Rule-184 local identity
   `f-c = l(1-c)-c(1-h)` on 8 triples; ring particle number conserved on all
   8,190 states n=1..12; open-block loss `P(F)=P-x_{N-1}` on 8,190 states;
   Rule-170 continuity `x_i'-x_i=h-c` on 8 triples and open-block loss
   `P(F)=P-x_0` on 8,190 states. Exact raw-spin linear invariant nullities
   over GF(2),GF(3),GF(5),GF(7),Q for 8 rules n=3..12 (65,472 state
   enumerations) match claim-03 values with 0 mismatches.

## 5. Cross-lane reconciliation (field-by-field)

### 5.1 Species IDs and Round-11/12 reconciliation

- A1 (`closure_model`), `rule110_closure` and `hierarchy` agree on the 23-row
  mapping set, all q/d/width payloads and SHA-256 prefixes
  (`id == R{rule}-sha256[:12]` on 41 checked IDs; no duplicate SHA; 0
  mismatches).
- Exact mismatch resolutions confirmed from committed data: catalogue `S01`
  = collision `R110-S05` -> `R110-d0db176d2662`; collision `R110-S01`
  (`q=4,e=-2,w=27`) absent from catalogue -> `R110-792fdc74cbde`; collision
  `R110-S02` (`q=30,e=-8,w=31`) absent -> `R110-3b48b3036369`; mapping
  breakdown 6 matched pairs, 6 catalogue-only, 5 Rule-110 collision-only
  (including N01–N03), 6 Rule-54/184 collision-only.
- **Qualification (RC02/W08):** the committed collision data contain 24
  retained species records; A1's 23-row table omits retained Rule-54
  emergent `R54-N01` (`q=4,e=0,w=7`); hierarchy reports canonical
  `R54-2bc507f9e5c7` and panel includes it. Eight further committed
  `decomposable_species_removed` records (Rule 54: 2; Rule 184 alternating:
  4; Rule 184 zero: 2) are also outside the 23-row table.
- **Canonical-ID namespace fragmentation (W07/RC08):** bench/cybernetic use
  `R110-5ae936beac9d`/`R110-b172d9ca65a4` for the same q/d/width species as
  A1 `R110-d0db176d2662`/`R110-36c51d6909ef`; sustained uses
  `R54-06ffd50da866`/`R54-7b91305eb490`/`R54-6732647fe14d`/`R54-7cd349a2ff77`
  for Round-11 aliases `R54-S01/S03/S02/N01` instead of A1
  `R54-17802c6b1eaa`/`R54-8f61ae9554d1`/`R54-ae7824a19380` and
  `R54-2bc507f9e5c7`. A1 `decomposable_species` also lacks a
  rule/background guard and produces exact cross-rule false positives on the
  23-set (e.g. Rule-54 mover `R54-17802c6b1eaa` reported as union of two
  Rule-184 `R184-d92e18594a01` width-1 particles); independent data check
  confirms the shapes `[0,1] = [0]∪(1+[0])`, and hierarchy H10 already flags
  this. Per-rule closure runs are unaffected.

### 5.2 Closure round accounting and verdicts

- **Rule-110 exact reconciliation (RC03):** secondary round-1 = 550 keys
  (544 committed pairs + 6 arity-3), 7→10 species, 96 annihilation / 238
  emergent_new / 216 unresolved; round-2 = 3498 keys (3492 pairs + 6
  arity-3), 10→21 species, 11 accepted new IDs equal to hierarchy's accepted
  set; 758 accepted-new keys + 116 foreign = 874 persistent emergents;
  resolved_known 268 = 238 reclassified round-1 emergents + 30 new;
  annihilation 252 = 96+156; unresolved 2104 = 1888 new pairs + 210 committed
  + 6 arity-3. Hierarchy combined declared totals 252/996/116/30/2098 and
  round-2 conservation nullity 0 agree. Primary rule110_closure run is
  internal: 8→15→30 species, 2350/15798 keys, non_closure primary status.
- **Panel/bench/cybernetic/hierarchy verdicts (RC04):**
  - Rule 110: weak_closure in panel/bench/cybernetic (2 species; 21 vs 1
    unresolved by caps), bounded non_closure in rule110_closure/hierarchy
    with larger caps/seeds.
  - Rule 184: strong_closure everywhere; 6 raw species = 2 primitives + 4
    decomposable width-3 composites; hierarchy minimized roots 2, no growth.
  - Rule 54: panel weak (block-shift p=4, minimize=False, max_rounds 3: 7 raw
    species, 4 unresolved); bench/cybernetic strong (pure-shift p=8
    00010111: 4 species widths 2/6/10/14, of which width 6/10/14 are
    composite clusters — bench has no minimization); hierarchy minimized
    hierarchy_bounded through 4 rounds to 10 species. All differences
    explained by declared background/caps/composite quotient.
  - Rules 45/22: panel degenerate strong on higher-period cycles (R45 one w5;
    R22 three w5/11/4); bench/cybernetic vacuous on their different primary
    backgrounds; Rules 0/30/90/255/60/102 vacuous everywhere; Rules 170/204
    panel degenerate strong 8 species (Rule-204 one-generator exact in
    cybernetic).
- **Sustained audit (RC06, 44/44 checks):**
  - Rule 54 `N=48000`, `T=10000`, `t_verify=300`; `N*T=480,000,000`,
    `N*t_verify=14,400,000`, direct horizon spot-check cost 480,000,000
    disclosed; `event_count=1`, prelude `S12+L->L+R+R` at settle anchors
    `L=23912`, `R=24061/24069` (`t_settle=120`); predicted final anchors
    `L=14032`, `R=33941/33949` equal exact velocity extrapolation (L −1, R
    +1 over 9880 steps), so no later collision; `collision_recurrent=false`,
    `period=null`, `collisions_per_period=0`. Collision certificate 36 entries
    with kind counts summing to 36.
  - Rule 110 `N=1120`, `T=100000`, `t_verify=2000`; exact recurrence
    `X_{t+4}=shift_-2 X_t` (5 checks, 0 failures); `events=0`,
    `collisions_per_period=0`, `sustained=true`, `collision_recurrent=false`;
    direct rows 2001 with 0 mismatches, four spot hashes match Round-13
    source; source SHA-256 matches committed Round-13 domain-sim; cut
    positions/phases/alignments/domain lengths match; cost 112,000,000 /
    2,240,000 / 700,000 / base steps 3. Both lanes report the explicit
    obstruction that no ≥2-collision periodic schedule was achieved.

### 5.3 Cross-lane conflict: Sausedo-Solorio 2010 (RC05)

`sources/round12_claims.tsv` `C05`/`C19` state the paper remains
**abstract/metadata only** and `C23` says no claim of agreement/disagreement
with its exact values/equation is supported. In direct contradiction,
`round12_conserved_bridge` claims 12–14 report a fetched 12-page UAEH
repository PDF (URL, 551,524 bytes, SHA-256 `91da2a83...`), transcribe
Tables 2–4/Eqs. (1)–(3), and refute the printed relation system
(76/83 zero-residual; nullity 0 after alpha relations). This audit records
the exact textual conflict; the external PDF is not committed and cannot be
independently verified offline. Resolution requires coordinator/owner
reconciliation (update source-audit records or independently re-verify the
PDF transcription).

## 6. Verdict ledger summary (`sections.ledger`)

36 entries: `consistent` 20, `consistent_with_declared_scope` 2,
`consistent_with_qualification` 1, `consistent_with_hygiene` 1,
`needs_qualification` 11, `conflict` 1, `counterexample_found` 0 (A1
decomposable cross-rule false positives are recorded under `consistent`
reconciliation RC07 with hierarchy's H10 refutation, because they do not
change per-rule closure verdicts).

Key entries: S01/S02 (schema clean except CYB-05 status); S03 (6 hygiene
deviations); CV_W03/W07/W08/W09/W10/W11 (convention qualifications);
AX05 (hierarchy max-width sensitivity); RD01–RD06 (all independent
rederivations consistent); RC01 (ID reconciliations consistent); RC02
(R54-N01/decomposable omission); RC03 (Rule-110 accounting reconciles);
RC04 (panel/bench/cyber/hierarchy verdicts reconcile after qualifiers);
RC05 (Sausedo access conflict); RC06 (sustained certificates consistent);
RC07 (A1 decomposer false positives confirmed); RC08 (sustained ID namespace
differs). Full machine-readable entries/witnesses are in
`data/results.json:sections.ledger`.

## 7. Limitations and open risks

- This lane does not modify other lanes; the CYB-05 status label, stale
  conserved_bridge Stage-A note, duplicate bare claim ids, manifest/owner
  spelling mismatches and the Sausedo access conflict require owner or
  coordinator action.
- Direct collision re-evaluation is a 7-entry sample across outcome classes
  and rules; the remaining 537 entries are audited via data integrity/counts
  and committed lane re-derivations rather than re-evolved here.
- Raw-spin linear invariants are checked only for n=3..12 and local additive
  densities only for declared supports (k≤8 target, k≤6 controls); larger
  supports, quasilocal/nonlinear invariants and asymptotic claims are out of
  scope.
- The Sausedo-Solorio external PDF could not be re-fetched/verified offline;
  the conflict is recorded, not adjudicated in favour of either lane.
- Hierarchy max-width flag, Rule-54 background choice, composite quotient and
  empty-domain strong closure are all convention-dependent; any downstream
  ranking or aggregation must carry the declared caps/background/equivalence
  labels.

## 8. Next step

Parent integration should (1) normalize CYB-05 status and remove the stale
conserved_bridge Stage-A absence note, (2) reconcile the Sausedo-Solorio
access conflict and update either `sources/round12_claims.tsv` C05/C19/C23 or
conserved_bridge claims 12–14, (3) decide whether to canonicalize R54-N01 and
decomposable-removed records into the shared A1 registry (or explicitly scope
the registry to retained/non-composite species), (4) add the Round12 Lake
target in integration, and (5) publish one cross-lane convention/verdict table
carrying caps, background family, composite quotient and ID namespace.
