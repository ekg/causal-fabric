# Round-9 lane `object-adv` — independent adversarial replication of object discovery and boundary comparison

Lane owner: `round9-object-adv`. Owned files: `experiments/round9_object_adv/` and
`tests/test_round9_object_adv.py`.  All computations are exact integer / Boolean /
bitmask / SHA-256 statements; deterministic; no floating point or tolerance sweep.
Bounded scans are supporting finite evidence only and are never reported as
asymptotic claims.

## 1. Targets inspected and scope

Target artifacts in this worktree (checked by directory listing):

| target | status |
|---|---|
| `experiments/round9_object_rule184/` | present (core.py, run_all.py, data/results.json, manifest.json, notes.md, claims.tsv) |
| `experiments/round9_object_theory/` | present (transducers.py, objects.py, boundaries.py, cybernetics.py, run_all.py, data/results.json, manifest.json, notes.md, claims.tsv) |
| `experiments/round9_object_rule110/` | **absent** in this checkout |

Because the Rule-110 glider target is absent, **no Rule-110 glider discovery claim
was replicated and none is made here**.  All available object-discovery and
boundary-comparison artifacts were replicated from scratch.

**Independence.** The implementation in this lane
(`mealy.py`, `ca_line.py`, `frames.py`, `boundaries.py`, `cyber.py`,
`replicate.py`) imports only the standard library and its own modules; it does
**not** import any module from `experiments.round9_object_rule184` or
`experiments.round9_object_theory` (AST-enforced in
`tests/test_round9_object_adv.py::test_independent_implementation_no_target_imports`).
The target lanes' committed `data/results.json` files are read **as data only**
for the cross-check comparison.  The line simulation uses a different internal
representation (exact defect-position sets, no finite padding) than the target
(finite arrays padded by `steps+2`), so agreement is not circular.

## 2. Replication method

* `mealy.py` — fresh finite Mealy machinery: exact refinement `~_h`/`~_inf`,
  quotient, declared economy profile tuple, componentwise Pareto comparison,
  layered backward residual cost, sensor pair-product BFS, actuator
  classification, memory-beyond-I/O, persistent quotient classes, environmental
  perturbation distance, behavioral response trees, distinguishing words.
* `ca_line.py` — fresh Rule-184 infinite-line model (defect sets), bounded rigid
  moving-window discovery, support-containment localization filter, exact Moore
  moving-window transducer builder/minimizer (reachable-from-word **or** all
  `2**w` states; readouts `window_word`, `edge_pair`, `leading_bit`,
  `trailing_bit`), exact spacetime/boundary-stream SHA-256 certificate,
  velocity-refutation table, sensor analysis, static zero-input decay.
* `frames.py` — fresh ring ECA, open-boundary moving-frame transducers, ring
  common-task layered realizations (induced frame vs microscopic row), economy
  comparison, translation gauge check, frame-persistence scan.
* `boundaries.py` — fresh open-line block layered transducers, all contiguous
  partition profiles, full-family and genuine-boundary minimization, greedy
  single-cut stabilization, plus objective-sensitivity scans.
* `cyber.py` — fresh toy machines, gauge expansion/relabeling, extraction
  reports, identifiability/agency witnesses, trivial-vs-object control,
  economy-profile collision scan.
* `replicate.py` — orchestration, 11 adversarial tests, cross-lane
  reconciliation, and 504-field cross-check against the committed target data.

## 3. Exact replicated results

### 3.1 Rule-184 particle discovery (`experiments/round9_object_rule184`)

Cross-check: **235/235 compared fields match** (`rule184_mismatches = 0`).

* Rule convention `f_R(l,c,h)=(R>>(4l+2c+h))&1` matches the traffic formula
  `(l&~c)|(c&h)|(l&h)` on all 8 triples; repo conventions Rule 90 `l^h`,
  Rule 102 `c^h`, Rule 170 `h` verified on all 8 triples.
* Single car seed `{0}`: exact row `{t}` for every `t=0..16` in the independent
  defect-set simulation; induction hypotheses `f(0,1,0)=0`, `f(1,0,0)=1`,
  `f(0,0,1)=0`, `f(0,0,0)=0` all hold.
* Bounded discovery (`widths [1,2,3,4]`, `velocities [-2..2]`, `max_period 3`,
  `horizon 16`, onset 0): **710 scanned candidates, 10 moving records, 0 static
  records**; exactly `w in 1..4`, offset `j in 0..w-1`, pattern
  `0^j 1 0^(w-1-j)` at anchor `-j`, `v=1`, `p=1`, `anchor_count=1`; all
  localized (`max_outside=0`).
* Certificate (`w=2, v=1, anchor=0, T=16`, input offsets `{2,3}`, 34 spacetime
  cells, word `10`, input `00`, output `10` at every step):
  * `spacetime_sha256 = 6160a7d70b9e5d90655a1b75f3aca00742258941e209b094d84adac89a070fcb`
  * `window_word_sha256 = bc9c687782e01710176f842327db2e1d42e1a90fd535e302cae22757cdbe11aa`
  * `boundary_input_sha256 = d4e2c284281c3c8ab11cc3c0b5742cb70299c15656dd767a27bf7942b83e1a4f`
  * `boundary_output_sha256 = a8b9dd7f292ea1a75d04913152c7dacd5541293b15dca5ca57c61b138fbee69a`
  All four independently reproduced byte-for-byte.  Velocity refutation at one
  step matches the target table (`v=1` matches; `v=0` gives `01`, `v=2/-1/-2`
  give `00`).
* Causal window interfaces reproduced: `v=1 -> {w,w+1}`,
  `v=0 -> {-1,w}`, `v=2 -> {w,w+1,w+2}`, `v=-1 -> {-2,-1}`.
* Boundary transducers (declared reachable-from-initial-word convention):
  canonical `w=2,v=1,'10',window_word`: reachable `{01,10,11}`, `q=3`,
  `state_bits=2`, `in=2`, `out=2`, `interface=4`, `entries=12`,
  `program_bits=48`, exact transition table `10: 00/01/10->10, 11->11`;
  `01` and `11` identical transitions.  Leading-bit readout `q=2` (`01~11`);
  trailing-bit `q=3`.  `w=1`: `q=2`, 8 entries; `w=3`: 6 reachable states,
  `q=6`, 24 entries; `w=4`: 10 reachable states, `q=10`, 40 entries; anchored
  `'01'` has identical cost to `'10'`; static `v=0` reaches all 4 states
  (16 entries); `v=2` 4 states (32 entries); `v=-1` 3 states `{00,01,10}`.
  All 10 alternative transducer tables/costs match the target exactly.
* Sensors/actuators/memory: every input bit individually sensitive in every
  reachable state; minimum input alphabet = 3 symbols = 2 bits (state `11` has
  3 successors), so the declared 2-bit interface is minimal; per-state distinct
  successor counts `10->2, 01->3, 11->3`.  Reachable readouts `{01,10,11}` (3),
  output state-controlled; readout-change inputs `10:{11}`, `01:{10,11}`,
  `11:{00,01,10}`; residual memory bits = 2.  All match.
* Alternative regions/frames/speeds: static decay `10->01->00->00->00`; static
  far ahead (anchor 12) and behind (-6) see `00` only; static on path words
  `10,01,00,00,00,00,00` (not periodic); wrong speeds `v=2` and `v=-1` give
  `10,00,...` (not periodic); discovery finds no `v!=1` and no static record.
* Interaction cases match exactly: `{0,1}` 43 raw / 15 collapsed / 4 onset-0
  moving / 0 static, rear join at onset 1 `w=2 '10'` anchors `[-1,1]`;
  `{0,2}` 52 raw / 13 collapsed / 13 onset-0 moving (anchors `[0,2]` for
  `w=2 '10'`) / 0 static; `{0,2,3}` 39 raw / 21 collapsed / 4 onset-0 moving /
  0 static, trigger witness `10 --(11)--> 11` exact.
* Controls match exactly: Rule-184 empty seed 0 records; Rule 0 seed 0 records;
  Rule 204 seed 20 raw / 10 collapsed, all `v=0`, 10 localized static;
  Rule 170 seed 20 raw / 10 collapsed, all `v=-1`, 10 localized moving;
  Rule 90 seed 48 raw / 34 collapsed (velocities `-1,+1`) but **0 localized**
  (light-cone edge rays); Rule-184 all-ones background single hole: hole at
  `-t`, 3 moving records all `v=-1`, 0 static.

### 3.2 Object theory (`experiments/round9_object_theory`)

Cross-check: **269/269 compared fields match** (`theory_mismatches = 0`).

* Rule-184 width-2 speed-+1 closed form `next=(u1 if s1 else s0, u2 if u1 else s1)`
  matches all 16 state-input pairs, 0 mismatches; output readout = state.
* Moving-frame portraits for rule 184, widths 1..4, speeds -1/0/+1 (all `2**w`
  states, edge-pair readout): all 12 profiles, partitions and nontrivial
  persistence flags match (e.g. `w1/v1: q=2, sb=1, in=2, out=1, entries=8,
  program=10, persistent=True`; `w2/v1: q=4, sb=2, in=2, out=2, entries=16,
  program=40, True`; `w3/v1: q=7, sb=3, entries=28, program=98, True`;
  `w3/v0: q=8, entries=32, program=112, False`; `w4/v1: q=12, sb=4,
  entries=48, program=216, True`).
* Frame-persistence summary (2304 triples, rules 0..255, widths 1..3, speeds
  -1/0/+1): counts by frame `w1: 192/192/192`, `w2: 192/216/192`,
  `w3: 192/212/192`; across rules x widths `moving_only=108, fixed_only=56,
  both=564, neither=40`; rule 184 width 1: `-1 False, 0 False, +1 True`.
* Common-task economy comparison (rule 184, ring N=6, horizon 3, observation
  `[[0],[1],[2]]`, 72 frames): 13 admissible, 59 rejected, all 13 and the
  microscopic row realize the same **8 output streams**; microscopic profile
  `(q=8, sb=3, clock=2, in=0, out=1, entries=14, program=56)`, q-by-layer
  `[8,4,2]`; moving `a=0,w=1,v=1` profile `(2,1,2,2,1,24,30)`; Pareto set is
  exactly `{microscopic_row, a=0,w=1,v=1}`; all 13 candidate profiles and
  per-layer detail match.  Translation gauge: all 5 nonzero joint shifts leave
  the profile equal.
* Extraction: rule 184 `w1/v1` sensors `ext_1,ext_2` (delayed 1), rule 204
  `w1/v0` no sensors; actuators `state_controlled`; memory beyond I/O `None`
  for w1/w2, `True` for w3 (`q_io=4, q_eventual=7, excess=1 bit`); environmental
  disruption distance `1` (`ext_1` essential) for w1, `2` jointly for w2
  (`ext_2,ext_3`) and w3, `None` for rule 204; width-3 hidden-memory witness
  states `100` vs `110` share current edge symbol `1`, distinguishing word
  `[0,0]` gives outputs `[1,1]` vs `[1,0]`.  All toy machines (feedthrough,
  hidden_tracker, latch_accumulator, delay2_memory) and geometric delay(3)
  match exactly.
* Natural subsystem boundaries (open line N=5, horizon 3, all 256 rules x 16
  contiguous partitions = 4096 profiles): single block optimal for 256/256;
  0 rules with any nontrivial partition strictly beating the no-boundary
  baseline; 0 rules with `sum_block_state_bits < single_block_state_bits`
  (**P5 hypothesis holds on all 4096 profiles**); 0 rules where a multi-cut
  partition beats the best single cut; best-single-cut distribution
  `{"0": 249, "3": 7}` with cut-3-only rules `[3,16,64,136,140,191,239]`;
  full-family greedy stabilization reaches no cuts from both coarsest and
  finest for 256/256; genuine-boundary stabilization is start-dependent for
  exactly those 7 rules (finest start suboptimal).  Sample rule 184:
  no-boundary 5, best single cut 7 (all four cuts tie), finest path
  `13->11->9->7->5`; rule 204: no-boundary 2, best single cuts `[0]`,`[3]`
  combined 5; all 256 per-rule summary rows and sample paths match.
* Identifiability/controls: latch/gauge-expansion/relabel behavior equal in
  declared modes with equal minimal profile `(q=2, sb=1, ...)` and raw states
  2 vs 4; feedthrough vs hidden tracker behaviorally equal with identical
  sensor/actuator/memory verdicts while raw states 1 vs 2; trivial-vs-object
  identical profile `(2,1,0,2,1,8,10)` with opposite persistence;
  economy-profile collision scan 2304 transducers -> **6 distinct profiles**,
  **726148 equal-profile unordered pairs**, **254000 pairs with differing
  nontrivial persistence** across all 6 profile groups.
* Width-2 v1 rule184 quotient: the rule-184 lane reports `q=3` (reachable from
  canonical word `'10'`) while the object-theory lane reports `q=4` (all 4
  states declared).  Both are correct for their declared initial-state sets;
  the `'00'` state is unreachable from `'10'`, and transitions agree on the
  common reachable subset.  Same pattern at width 3: edge-pair readout over all
  8 states `q=7` (object theory), reachable edge-pair `q=5`, reachable full-word
  `q=6` (rule-184 lane), full-word all-states `q=8`.

## 4. Adversarial tests (all 11 passed; exact witnesses in `data/results.json`)

1. **ADV-01 mirror-rule sign symmetry.** Rule 226 (left-right mirror of 184),
   seed `{0}`: positions `{-t}`, discovery returns 10 moving records all
   `v=-1`, 0 static, `w=2` patterns `01,10`.  Velocity is derived from data, not
   hardcoded.
2. **ADV-02 shifted seed covariance.** Seed `{5}` yields the same 10-record
   family with every anchor shifted by `+5`; window word constant `10`; the
   spacetime hash differs from the anchor-0 certificate as expected.
3. **ADV-03 scan caps explicit and non-hiding.** 710 candidates for the declared
   caps; widening widths to 5 yields 5 extra width-5 copies at `v=1` (no new
   velocity); widening velocities to `[-3..3]` (994 candidates) yields the same
   10 records all `v=1`; widening `max_period` to 5 leaves all `p=1`.
4. **ADV-04 chaotic/dense negatives.** Rule 90: 48 raw / 34 collapsed / 0
   localized; Rule 30 seed `{0}`: 30 raw / 23 collapsed / 0 localized
   (velocities `-1,+1` edge rays); dense multi-car rule-184 seed
   `[-5,-3,-2,0,1,3,4,6]`: 22 raw / 21 collapsed / 0 localized.
5. **ADV-05 direct persistence and hash.** Exact trajectory for `t=0..16`;
   induction hypotheses hold; constant `10`/`00` streams; the four hashes above.
6. **ADV-06 initial-state-set and readout convention.** `w2 v1`: reachable
   `q=3` vs all-states `q=4`; `w1`: `q=2` both; `w3 v1`: full-word reachable 6,
   full-word all-states 8, edge-pair all-states 7 (= object-theory portrait),
   edge-pair reachable 5; transitions agree on the common reachable subset;
   `'00'` is unreachable from `'10'`.
7. **ADV-07 readout convention sensitivity.** Edge-pair readout reports
   `q_io=4, q_eventual=7` (1 hidden bit) for w3 v1 vs full-word readout where
   `q_io = q_eventual = 6` (no hidden memory); witness `[0,0]` gives
   `[1,1]` vs `[1,0]`.
8. **ADV-08 identifiability / no agency from profile.** Trivial v=0 and
   persistent v=+1 rule-184 width-1 frames share the exact profile; persistence
   differs; feedthrough vs hidden tracker behaviorally equal with identical
   extraction verdicts and raw states 1 vs 2; minimal gauge profiles equal.
9. **ADV-09 economy-profile collisions.** 2304 transducers, 6 profiles, 726148
   equal unordered pairs, 254000 differing-persistence pairs.
10. **ADV-10 alternative boundaries common task.** 72 declared frames, 13
    admissible, 59 rejected (all 24 speed -1 frames + 21 misaligned speed 0 +
    14 misaligned speed +1), 8 streams shared, Pareto `{microscopic_row,
    a=0,w=1,v=1}`.
11. **ADV-11 natural-boundary collapse + objective sensitivity.** 256/256
    rules, 0/4096 P5 violations.  **Sensitivity finding:** the collapse is
    specific to the declared `state_bits + 2*n_cuts` objective.  Under the
    `sum_program_bits` component of the same reported cost tuple, **1275 of
    3840 nontrivial partitions across 155 rules have strictly lower total
    program bits than the single block** (e.g. rule 5, cut `[1]`: 208 vs 336;
    rule 184, cuts `[0,1]`, blocks `[0,0],[1,1],[2,4]`: 192 vs 203, while the
    declared combined objective is 9 vs 5).  Under `sum_transition_entries`
    there is no such split preference (0/3840).  This does not refute the
    target claim (which is explicitly limited to the declared combined
    objective and states other weights may give different optima); it gives an
    exact witness that the collapse is objective-relative.

## 5. Verdicts

* **Rule-184 particle discovery (`round9_object_rule184`): replicated.** All 235
  cross-checked fields and all adversarial/negative witnesses agree exactly;
  no discrepancy found.
* **Object-theory frames, extraction, economy, identifiability
  (`round9_object_theory`): replicated.** All 269 compared fields agree; no
  discrepancy found.
* **Object-theory natural-boundary collapse: replicated, with a qualification.**
  The declared objective collapses exactly as reported; the same data show the
  collapse is objective-specific (1275 profiles prefer splitting under
  `sum_program_bits`).
* **Declared convention differences between the two target lanes: reconciled,
  not a contradiction.** Initial-state set (reachable vs all `2**w`) and
  readout (full word vs edge pair) explain `q=3` vs `q=4` (w2 v1) and the
  width-3 hidden-memory/quotient differences; transitions agree on the common
  reachable subset.
* **Rule-110 glider discovery: not replicated** because
  `experiments/round9_object_rule110/` is absent in this worktree.

## 6. Weaknesses found in target artifacts (no numeric error)

1. `round9_object_rule184/core.py::actuator_and_memory_analysis` hardcodes
   `output_channel_controlled_by_state = True` and computes
   `output_change_inputs_from_state` by comparing the next full state word with
   the current state word; that comparison is only valid for the default
   `window_word` readout.  For the reported canonical transducer the verdict is
   independently verified true, so no reported value is wrong; the helper is
   not a generic readout analysis.
2. The two target lanes use different declared readouts and initial-state sets
   without a cross-reference in either note; a reader comparing `q=3` and `q=4`
   or `memory beyond I/O = true/false` for width 3 could see an apparent
   contradiction.  Our `cross_lane_reconciliation` section records the exact
   correspondence.

## 7. Open risks

* All evidence is finite and bound-relative (rule-184 caps `steps=16`,
  `widths 1..4`, `velocities -2..2`; natural boundaries `N=5, h=3`; economy
  `N=6, h=3`; collision scan widths 1..3).  No asymptotic/universality claim.
* Rule-110 glider discovery was not replicated (target absent).  If that lane
  appears, it needs the same independent treatment.
* Cross-check values are read from the target lanes' committed
  `data/results.json`; if those files change after this commit, the committed
  cross-check records the version hashed in this lane's manifest (the cross-check
  itself only stores compared values, not target file hashes).  Re-run
  `run_all.py` after any target-lane change.
* The objective-sensitivity scan is for the declared block readout (edge pair)
  and declared interface charge; other readouts/weights were not exhaustively
  classified.

## 8. Reproduction

```
python3 -m experiments.round9_object_adv.run_all
python3 -m pytest tests/test_round9_object_adv.py -q
```

`run_all.py` writes `data/results.json` and `manifest.json` (`results_file =
"data/results.json"`, `results_sha256`, `source_sha256` over every owned source
file including this note, `claims.tsv` and the test file).  Full run takes
about 2 seconds.  Machine-readable ledger: `experiments/round9_object_adv/claims.tsv`
(`ADV-01`..`ADV-16`, owner `round9-object-adv`, round `9`).
