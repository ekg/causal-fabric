# Round-11 lane C2 (`sim-intrinsic-adv`) — fresh-code adversarial replication

**Owner:** `round11-sim-intrinsic-adv`. **Round:** 11.
**Status labels:** `proved` / `independently reproduced` / `numerically supported` /
`conjectural` / `refuted`. All evidence in this lane is exact integer / Boolean /
rational (`fractions.Fraction`) / finite-field arithmetic plus SHA-256 over
deterministic serializations. No floating point, random sampling or wall-clock
dependence is used. Bounded tables/replications never establish asymptotic claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_sim_intrinsic_adv.run_all
python3 -m pytest -q tests/test_round11_sim_intrinsic_adv.py
```

- `core.py` — fresh ECA rule/ring/open-block primitives, shift/period utilities,
  SHA-256 helpers and exact GF(2) / Q / GF(p) linear algebra.
- `sim_adv.py` — fresh reaction-automaton compiler, event-driven particle
  simulator, direct lattice CA (verification only), reaction-table and
  free-flow certificates, declared-config trace checks, cost accounting,
  failure witnesses, ordering/phase-shift variants and an adversarial
  valid-alignment grid.
- `conserved_adv.py` — fresh microscopic invariant checks (Rule-184 particle
  number, GF(2)-linear invariants, rational local additive charges), collision
  table linear systems, candidate invariant tests/witnesses, composition
  checks, micro-replays and particle-microscopic bridges.
- `intrinsic_adv.py` — fresh background enumeration/selection, C1/C2/C3
  criteria, transducer/leak/objective calculations, gauge checks, W1–W8
  identifiability witnesses and the 21 declared checks.
- `bench_adv.py` — fresh pure-shift/block-shift censuses, observation fit,
  external vectors, held-out independent tuple simulation, failure controls
  and cross-lane hash checks for the declared benchmark subset.
- `run_all.py` — deterministic driver writing `data/results.json` and
  `manifest.json`.
- `data/results.json`, `manifest.json`, `notes.md`, `claims.tsv`,
  `tests/test_round11_sim_intrinsic_adv.py`.

`run_all` takes roughly 50 s on the development machine. **Independence
firewall:** this lane imports only `experiments.round11_sim_intrinsic_adv`
modules; merged target lane `data/results.json` files are read as plain JSON
data (SHA-256 recorded in `provenance.target_results`), and no target lane
module is imported. `tests/test_round11_sim_intrinsic_adv.py` AST-checks this.

## 1. Target claims and exact verdicts

Verdict language: **replicated** = the stated target result was independently
recomputed and agrees exactly inside the declared caps/table; **qualified** =
substantively reproduced but with a stated scope/condition or documentation
qualification; **refuted** = an exact witness contradicts the stated claim.

### 1.1 `round11_simulator` — replicated (theorem conditional)

* **Reaction automaton (18 ordered pairs across 3 datasets).** Fresh compilation
  from `round11_collisions` data reproduces all 18 pairs exactly: outcome,
  unresolved/inconsistent flags, onset conditions, source counts, outgoing
  `(species, phase_at_t_react, frame_offset)` and the Rule-54 emergent
  `R54-N01` alignment derivation `{(1,1),(3,3)}` (own bounded exact check,
  horizon 32).
* **Reaction-table certificate.** All **556/556** onset times match
  (`544` Rule-110, `10` Rule-54, `2` Rule-184); **23,215/23,215** pre-onset
  free-XOR checks pass; all **346/346** resolved outcomes match direct frame
  evolution from `t_react` through `T`; measured maximum settling lags are
  exactly `80` (Rule 110), `1` (Rule 54), `0` (Rule 184); `210` unresolved
  Rule-110 entries preserved.
* **Free-flow one-step certificate.** **101** Rule-110, **24** Rule-54 (all 4
  background phases) and **2** Rule-184 checks with 0 failures and 0
  alignment-closure failures; alignment counts by species/background phase
  match exactly.
* **Declared configurations.** All **10/10** declared simulations reproduce
  direct CA bit-for-bit at every free integer time (checked free times
  1001, 321, 321, 441, 421, 421, 60, 80, 121, 81; skipped window times match
  reported 0/80/80/160/80/80/1/1/0/0). Event logs, collision windows, cost
  dictionaries, direct `N*T` costs, event-operation counts and all four
  SHA-256 trace hashes match the reported values exactly.
* **Cost scaling.** Horizons 250/500/1000/2000 on the free configuration
  reproduce `event_operation_count = 1` and direct cell updates
  `490000/980000/1960000/3920000`.
* **Failure witnesses.** All **9/9** declarative failure codes match the
  reported expected/observed codes; exact evidence reproduced (S10 present in
  the rule110 catalogue lane but absent from the compiled species;
  `R110-S02+R110-S01` absent from reactions while S02 is catalogued;
  unresolved `R110-S05+R110-S03` onset `t=100`; `R110-N01` phase-0/phase-1
  template popcounts `17/12` on `N=28` vs expected `17/13`; cap, boundary and
  initial-overlap witnesses).
* **No intermediary lattice stepping.** Static AST inspection of the target
  `experiments/round11_simulator/simulator.py` finds no import of
  `direct_ca` and no call to any ring/open stepping function; it imports only
  `core` (template/hash/period helpers) and `catalog`. The fresh simulator
  reproduces all 10 configs using particle-level closed-form kinematics only.
* **Stage-A provenance/reconciliation.** Recorded Stage-A hashes match the
  committed files; Rule-110 ether word `00010011011111`, `p=14`, `s=10`,
  `L=7` reconciles across collisions data, `round11_rule110_catalog` ether and
  `round11_vacuum_discovery` witness.
* **Alternative orderings, phase conventions and extra alignment grid.**
  Reversing and cyclically rotating the declared initial particle lists
  (20 variants) gives identical event logs/windows and exact full-row traces;
  shifting all initial lab anchors by `+p` and `+2p` (20 variants) preserves
  onsets/windows and exact traces. An extra grid of every valid alignment
  combination for every resolved approaching ordered pair gives **173/173**
  scheduled onsets and **0** scheduler failures; **42/42** traced adversarial
  configurations are bit-for-bit exact. No numerical counterexample to
  hypotheses H1–H6 was found; the reproduction theorem remains **conditional**
  on the finite compiled tables, caps and non-overlap hypotheses (verdict
  `qualified` only because it is a conditional theorem, not because of a
  refuting witness).

### 1.2 `round11_conserved` — replicated (one documentation discrepancy)

* **Microscopic invariants.** Rule-184 particle number: local identity 8/8,
  ring exhaustive `n=1..12` **8,190** states 0 failures, open exhaustive
  **8,190** states 0 loss-formula failures, witness `n=4 0001 -> 0000`
  losing one particle. GF(2)-linear invariant nullity-by-`n` (`n=3..12`)
  matches exactly for rules 90 (`2` iff `3|n`), 102 (`0`), 170 (`1`), 184
  (`1`), 54 (`2` only at `n=4`), 110 (`0`). Rational coboundary search
  `k=1..6` matches exactly (`184`: 1 nontrivial density each `k`; `170`:
  `2^(k-1)`; `54/110/90/102`: `0`); direct ring cross-check at `N=10`,
  `k<=4` agrees 12/12 (`0` failures).
* **Collision-table linear algebra.** Exact match of species orders,
  velocities, entry counts, ranks/nullities, primitive rational bases,
  verification counts and modular nullities for all four datasets:
  Rule-110 count nullity `3` (basis `[1,0,0,0,1,0,0,0,0,0]`,
  `[0,1,1,0,0,1,0,0,0,0]`, `[1,1,-1,1,0,0,-1,-1,-1,-1]`) and count+moment
  nullity `0`; Rule-54 Q nullity `1` plus GF(2) torsion-only charge
  `[1,1,0,1]` not lifting to Q; Rule-184 alternating nullity `1`
  (`[1,-1]`, count+moment `0`); Rule-184 zero nullity `1` (`[1]`).
* **Candidate naive invariants and exact witnesses.** Candidate set, tested
  counts, violation counts, violating tag lists, vacuity flags, first
  witness tags and the complete witness index match exactly (e.g. Rule-110
  particle number fails `334/334`; total defect cells `339`; lab velocity sum
  `278/334`; species multiset identity `334/334`; Rule-54 net mover and
  velocity sum fail `8/10`; Rule-184 alternating naive particle number fails
  `2/2` while signed count is conserved; ether residue sum is vacuous).
* **Replays, bridges and compositions.** All selected micro-replay hashes
  (initial/final/spacetime) and the Rule-184 adjacent-cluster replay hash
  match; recorded defect-cell accounting matches. Rule-184 alternating bridge
  charges `R184-S01 = +1`, `R184-S02 = -1` verified on 5/5 testable entries;
  Rule-184 zero charge `+1`; Rule-54/110 alignment number-change vectors match
  and no microscopic additive/GF(2) bridge is found in caps. Four of five
  composition experiments are testable and conserve all three count-only
  charges (`12/12` checks); the fifth emits an unregistered
  `EMERGENT(q=7,e=0,w=46)` token preserved as an obstruction.
* **Discrepancy (documentation count).** Conserved claim 16 and notes §5 say
  "three controls" among the selected micro-replays, but the actual selection
  contains **four** control replays (`control-same-species-R110-S01`,
  `control-R54-same-R54-S01`, `control-R184alt-same-R184-S01`,
  `control-R184zero-same-R184Z-S01`), i.e. **10** selected replays + 1 cluster
  replay. All 11 hashes match; only the documented count is wrong.

### 1.3 `round11_intrinsic_boundaries` — replicated (qualifications recorded)

* **Background families and selection.** Orbit counts and exact
  `orbits_sha256` match for Rules 110 (12 orbits, 5 shift), 54 (25, 6),
  184 (353, 353), 30 (7, 5); per-`p` counts match. For all five presentations
  the trajectory/defect/background-row hashes, defect sizes, selected
  `(p,L,s,ring_shift,temporal_phase,max_defect,n_phase_ties)`, admissible-orbit
  counts, top-5 ranking rows and basin sizes match (Rule-110 basin
  `8442/16384`, Rule-54 `8/16`, Rule-184 `1/2`, Rule-30 `2/2`).
* **C1.** Component decompositions, `t_range`, cell counts, hull-width
  sequences, tie times, rigid `(q,d,onset,checks)`, phase-aligned supports,
  widths/anchors/constant window widths, velocity frames and
  `sites_by_time_sha256` match for all five presentations: Rule-110 glider
  `(3,2)` widths `{4,5,7}` constant window 7; Rule-110 stationary `(7,0)`
  window 14; Rule-54 `(1,1)` window 2; Rule-184 `(1,1)` window 1; Rule-30
  spread (max hull width 49) has no localized rigid component.
* **C2.** Exact match of walls, domain counts, quotient fibres/witnesses,
  background-relative causal-state defects, residual walls, background plain
  walls, dilation mismatches (0 for all 5 presentations × depths 0,1,2) and
  residual-boundary mismatches (0 at `k=0`; failures at `k>=1` with counts
  `30/29, 30/29, 20/19, 12/11, 24/23` for gliderA/stationary/r54/r184/r30).
* **C3.** Exact match of candidate/machine counts, objective minimizers for
  every `(beta,gamma)` grid point, exact `gamma` breakpoints (108 for
  `r110_glider_a`), Pareto word-readout frontier, readout sweep and the
  static `N=5,T=3` partition profiles/hashes/minimizers. Key thresholds:
  Rule-54 `gamma=1` tie (`w=1` for `<1`, `w=2` for `>1`); Rule-184 unique
  `w=1` for all `gamma>=1/2`; Rule-110 unique leak-0 minimizer at `gamma=3`
  `(q=3,d=2,w=7,anchor=150)` (within the declared anchor grid); static
  `q_T(w)` `2,4,8,16,32` for Rules 110/54/30 and `2,4,8,15,27` for Rule 184;
  all 16 partitions tie at `beta=0`, unique `[5]` at `beta in {1/2,1}`.
* **Gauge and identifiability.** Translation, 7-fold background-phase,
  clock-granularity and reflection gauge rows match; W1–W8 witness rows match
  (as do W3/W4/W5/W6/W7/W8 values); all 21 declared checks recompute to true
  and match the reported check map.
* **Overclaim / representation-dependence qualifications (exact audit).**
  1. **W8 word serialization (documentation error).** Claim IB-15 / notes §7.2
     render integer past word `8` as `01000`; under the lane's declared
     cell-0-first convention `int_to_word(8,5) = "00010"` (a defect at
     offset `+1` from the window centre). The numeric witness (`past_word=8`,
     `future_readout=0`, fibre size `3`) is correct.
  2. **Anchors in "intrinsic" C1/C3 claims.** IB-03 and IB-08 present absolute
     anchors (e.g. Rule-110 constant-window anchors `152/151/150` and the
     `gamma=3` minimizer anchor `150`; Rule-54 anchor `1`) alongside intrinsic
     boundary descriptors, although IB-10 / notes §7.3 prove the absolute
     anchor is not identifiable under the translation gauge (and IB-08's
     uniqueness of anchor `150` is only inside the declared anchor grid
     `148..156`). Only widths, relative offsets and ether residues are gauge
     invariant.
  3. **C3 skip note for `r110_stationary`.** The recorded reason ("the declared
     machine-entry cap 262144 exceeds the candidate budget") is inaccurate:
     at `q=7`, `2^w * 2^(2q)` equals `32768, 65536, 131072, 262144` for
     `w=1..4`, all at or below the cap, so the cap does not force skipping the
     whole presentation; the skip is a declared budget choice (only
     `w!=5..8` exceed the cap).
  4. **W2 table completeness.** The W2 background-dependence table contains a
     third row not discussed in the notes: `r184_car` under the rule-derived
     alternating word `10` has `max_defect=11`, one component and best hull
     width `21` (still "no localized rigid object" under `width_cap=16`).
  5. **Phase-label caution.** The 7 minimal ether placements all yield the
     identical width sequence `(4,5,7,...)`, so the sequence itself is gauge
     invariant; the per-phase anchor values are not (related to item 2).

### 1.4 `round11_bench` — declared subset replicated; hash-bound results pass

Declared replicated subset (recorded in `bench.declared_subset`):

* Pure-shift census `p<=14` panel: **397** candidates, **61,166** checks,
  **0** failures; every per-rule candidate count, check total, word set and
  metadata field matches.
* Block-shift census `p<=4`: **232** checks, 0 failures; all candidate lists
  and kind counts match (including Rule-54 `0001` as `block_shift q=2,d=2`,
  cycle `0001,1011,0100,1110`, not a `q=1` pure shift).
* Observation-fit selection: selected backgrounds, exact rational scores,
  margins and weak-margin rules `{30,54,90}` match.
* External baseline vectors: 3/3 vectors and **138** checks match (Rule-110
  ether `p14,s10,signed_s=-4,L=7` including word hash; Rule-54 `0001` cycle;
  Rule-184 `10 p2,s1,L2`).
* Held-out independent tuple simulation: all **25/25** declared held-out
  species rows reproduce `checks`, `failures` and
  `independent_rows_sha256` (total **3,491** checks, 0 failures), from
  independently reconstructed initial rows.
* Failure controls: Rule-90 light cone (spans `1,3,...,31`, first exceed at
  `t=7`), Rule-90 ring-16 vs zero-padded-line seam (first difference `t=8`,
  cell 0; 56 interior checks), minimal-period alias (`1010` excluded),
  random-row census control (216 rows, 27 accepted, 459 checks, 0 failures),
  and window-padding threshold for the first 3 of 13 entries (sufficient
  padding reproduces the window; pad 1 differs).
* Hash-bound checks: for 8 lanes (`simulator`, `conserved`,
  `intrinsic_boundaries`, `bench`, `collisions`, `object_discovery`,
  `vacuum_discovery`, `rule110_catalog`) manifest `results_sha256` matches the
  committed `data/results.json` and every listed `source_sha256` matches its
  committed file; internal bench count totals match their row sums.
* **Not re-derived by design** (explicitly unreplicated, neither confirmed nor
  refuted): full 33-background defect scans, 204 species certificates/cost
  vectors, 147 block transducers/quotient checks, 56 collision probes and the
  remaining 10 window-padding entries. These remain target-lane evidence.

## 2. Key exact counts

| item | fresh result | target | verdict |
|---|---:|---:|---|
| simulator reaction entries / onset matches | 556 / 556 | 556 / 556 | replicated |
| pre-onset checks | 23,215 | 23,215 | replicated |
| resolved outcomes verified | 346 | 346 | replicated |
| free-flow checks (110/54/184) | 101 / 24 / 2 | 101 / 24 / 2 | replicated |
| declared configs exact full-row | 10 / 10 | 10 / 10 | replicated |
| failure witnesses reproduced | 9 / 9 | 9 / 9 | replicated |
| extra valid-alignment combos / traced exact | 173 / 42 of 42 | n/a (new attack) | no failure |
| Rule-184 ring/open exhaustive states | 8,190 / 8,190 | 8,190 / 8,190 | replicated |
| local additive charge ring cross-check | 12 / 12 | 12 / 12 | replicated |
| intrinsic orbit counts 110/54/184/30 | 12/25/353/7 | 12/25/353/7 | replicated |
| intrinsic 21 checks | 21 true, map match | 21 true | replicated |
| bench census candidates / checks | 397 / 61,166 | 397 / 61,166 | replicated |
| bench held-out species rows / checks | 25 / 3,491 | 25 / 3,491 | replicated |

## 3. Limitations and open risks

* Every replication is bounded by the target lanes' finite tables, rings,
  horizons and caps. Agreement is exact inside those bounds; it does not
  establish asymptotic or completeness claims.
* The simulator reproduction theorem is conditional on hypotheses H1–H6 and
  on the finite merged collision table; our extra alignment grid found no
  scheduling or trace counterexample, but the grid is finite and two-particle.
* Unresolved multi-velocity Rule-110 residuals, uncatalogued species and
  overlapping third-particle interactions remain outside the simulator
  theorem and are declined declaratively rather than simulated.
* The Rule-54 and Rule-110 particle-level charges remain table-relative; no
  microscopic additive/linear bridge was found within caps (support `<=6`,
  rings `n<=12`). Rule-110 count-only charges fail velocity moments.
* Intrinsic boundaries remain representation-dependent in the documented
  sense (declared background family/selection, readout, objective weights,
  causal depth, presentation anchor); no background-free/readout-free/
  weight-free criterion exists in the lane, and this replication does not
  settle that open problem.
* Benchmark coverage in this lane is a declared subset only; defect scans,
  species certificates, transducers and collision probes were not
  independently re-derived.
* All documentation discrepancies listed in §1.2–1.3 are non-numeric except
  the wording of the C3 skip note and the W8 string convention; the underlying
  numeric certificates match.

## 4. Next step

Integration should propagate the two documentation fixes (intrinsic W8
`int_to_word(8,5)="00010"`; conserved micro-replay control count `4`, total
selected replays `10`; qualifiers on anchor uniqueness and the
`r110_stationary` C3 skip reason) into `claims.tsv`/`report_round11.md`, and
consider promoting the extra valid-alignment grid and the manifest hash audit
into the stage-C cross-lane verification set.
