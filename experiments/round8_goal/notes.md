# Round 8 lane X2 — deterministic frontier goal queue and complete-certificate evaluator

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted. Goal `mxyg3lem-z1tb6w`; lane owner `round8-x2-goal`.

Lane deliverables: `mission_queue_round8.json`, `experiments/round8_goal/`
(`queue.py`, `certificates.py`, `evaluator.py`, `run_all.py`, `claims.tsv`,
this file) and `tests/test_round8_goal.py`. All checks are deterministic,
offline, bounded and pure: no clock, randomness, model call, network, thread,
subprocess or daemon is used.

## 0. Answer in one paragraph

The new frontier goal `mxyg3lem-z1tb6w` ("resolve at least one of tracks A, B,
C") is encoded as a single deterministic mission queue with 14 task nodes and
five mandatory acceptance gates: selected frontier theorem, adversarial
replication, source novelty, tests/Lean, and final report. The evaluator is a
passive pure function: unenforced missing artifacts or incomplete certificates
are recorded **pending**, enforced failures (queue checks, `done` tasks/goals,
`enforce_now`) make `ok` false, and **stale** statuses derive only from
caller-persisted state and an optional caller-supplied `now_epoch`. Crucially,
the acceptance predicate for the frontier theorem is a **complete proof
certificate** (`round8_proof_certificate_v1`), not the presence of notes or
test files: the certificate must declare its model and hypotheses, hash-bind a
proof artifact, bind a terminal claim row, include independent confirmed
adversarial replication, include a `sources/` novelty audit, and include exact
test nodes, Lean (or an explicit waiver), a checker and passed command records.
No external scheduler, wake source or daemon is faked; all of that remains
explicitly external.

## 1. Declared model and assumptions

Sources read: `ROUND8_BRIEF.md`, `LANE_BOARD_ROUND8.md`, `GOALS.md`,
`GOAL_SPEC.md`, `ASSUMPTIONS.md`, `report_round7.md`, `mission_queue.json` and
`mission_queue_round7b.json`. The queue is built from static declared data plus
SHA-256 hashes of `ROUND8_BRIEF.md` and `LANE_BOARD_ROUND8.md`; sibling-lane
deliverable paths follow the lane-board conventions and are remappable by the
coordinator (regenerate via `python3 -m experiments.round8_goal.run_all`).

Assumptions:

- A complete result is one of: exact proof/certificate, explicit counterexample
  or explicit reduction/counterexample; bounded searches and tests are
  supporting evidence only.
- Every theorem declares its track model fields: track A/B fix rule scope,
  boundary, N encoding, SLP size convention, T encoding, field, output,
  uniformity, query model and cost unit; track C fixes allowed replacement
  class, observation semantics, feedback semantics, interface protocol, clock
  accounting and cost unit. Common fields are summary, cost unit and hypotheses.
- Independent adversarial replication and a primary-source novelty audit are
  mandatory; `round8_proof_certificate_v1` rejects a certificate whose
  adversarial/source lane equals the author lane, whose adversarial outcome is
  not `confirmed`, or whose novelty outcome is `prior_art`.
- All prior negative/collapse results remain preserved; interface/clock/
  encoder/table costs must be charged; no heuristic impossibility claim is
  accepted.

## 2. Mission queue (`mission_queue_round8.json`)

Schema `round8_mission_queue_v1`, `goal_id = mxyg3lem-z1tb6w`,
`current_round = updated_round = 8`. One goal (priority 1, status `active`,
`status_label = conjectural`, `last_progress_round = 8`) with 14 tasks:

| task | priority | owner lane | gate/purpose |
|---|---:|---|---|
| `R8-TA` | 1 | `round8-track-a` | Track A algorithm/lower-bound package + certificate |
| `R8-TA-ADV` | 2 | `round8-a5-additive-adv` | independent adversarial replication A |
| `R8-TB` | 3 | `round8-track-b` | Track B H1 lift/alternative hardness + certificate |
| `R8-TB-ADV` | 4 | `round8-b4-rule110-adv` | independent adversarial replication B |
| `R8-TC` | 5 | `round8-track-c` | Track C partial-observation/feedback theorem + certificate |
| `R8-TC-ADV` | 6 | `round8-c4-partial-adv` | independent adversarial replication C |
| `R8-TADV` | 7 | `round8-x1-global-adv` | global adversarial audit |
| `R8-TSRC` | 8 | `round8-s1-source-audit` | primary-source novelty audit |
| `R8-TLEAN` | 9 | `round8-c3-lean` | Lean core and test harness |
| `R8-TCHECK` | 10 | `round8-x5-certcheck` | independent certificate checker |
| `R8-TBENCH` | 11 | `round8-x3-bench` | held-out benchmark vs baselines |
| `R8-TBRIDGE` | 12 | `round8-x4-bridge` | model bridge across tracks |
| `R8-TCLAIMS` | 13 | `round8-x2-goal` | this lane (status `done`) |
| `R8-TINT` | 14 | `round8-parent-integration` | integrated claims + final report |

Dependencies: `R8-TINT` depends on `R8-TADV`, `R8-TSRC`, `R8-TLEAN`; other
tasks are parallel-ready (adversarial lanes are not blocked by primary lanes to
preserve independent replication). Task priorities are unique; dependency
cycles/unknown ids are structural errors.

Goal-level acceptance criteria are tagged with the five required gates:

1. `frontier_theorem` — `R8-G-AC1` is `proof_certificate_any` over the seven
   candidate certificate paths for tracks A/B/C, requiring any one **complete**
   certificate (`round8_proof_certificate_v1`). A plain file-exists/test check
   on notes is explicitly not the theorem gate.
2. `adversarial_replication` — `R8-G-AC2..4`: global adversarial notes, test
   nodes and a terminal claim row; plus the certificate's own independent
   confirmed replication block.
3. `source_novelty` — `R8-G-AC5..7`: `sources/round8_findings.md`,
   `sources/round8_claims.tsv` and a terminal source-audit claim; plus the
   certificate's `sources/` novelty block with closest prior work.
4. `tests_lean` — `R8-G-AC8..10`: `proofs/lean/Round8.lean` with a `theorem`
   declaration and `tests/test_round8_lean.py` test nodes; plus the
   certificate's hash-bound test nodes and Lean-or-waiver block.
5. `final_report` — `R8-G-AC11..12`: `report_round8.md` naming
   `mxyg3lem-z1tb6w` and `Status labels:`, plus a terminal integrated
   `claims.tsv` row referencing `experiments/round8_`.

Task-level criteria use `file_exists`, `text_contains`, `claim_status`,
`test_node`, `proof_certificate` and `proof_certificate_any`; every task has
planned evidence paths and acceptance criteria. `R8-TCLAIMS` is the only task
marked `done` at this snapshot and its evidence files all exist; all other
tasks are `queued` with planned evidence paths.

`queue_checks` Q-1..Q-9 are always enforced: queue file, schema string,
evaluator, certificate module, notes, claims ledger, tests, the proved
certificate-predicate claim `R8X2-C3`, and an exact test node. Stop rules cover
two-round stall (with `obstruction_record` required by the evaluator), missing
replication/novelty audit (no certificate acceptance), and search-as-proof or
uncharged cost (downgrade and re-run exact checker). `external_requirements`
declares the evaluator passive, no daemon/polling in the package, and lists
what remains external.

## 3. Complete proof certificate predicate (`certificates.py`)

`verify_certificate(root, path, expected_goal_id, allowed_tracks,
allowed_statuses)` is a pure structural + hash-bound predicate returning
`complete`, ordered `reasons` codes, resolved hashes and summary fields. For
`round8_proof_certificate_v1` it requires:

- `schema`, `certificate_id`, `goal_id`, `track` (A/B/C), `theorem_id`,
  `status` (`proved`/`refuted`), `result_kind`
  (`theorem`/`counterexample`/`reduction`), `statement`, `author_lane` and a
  non-empty `strongest_objection`;
- `model` with `summary`, `cost_unit`, `hypotheses` list and all track-specific
  fields listed in `MODEL_FIELDS_BY_TRACK` (`MODEL_COMMON_FIELDS` + track
  fields exposed in queue protocol);
- `proof`: artifact path exists, `artifact_sha256` matches current bytes, and
  `locator` is non-empty;
- `claims`: non-empty rows in a real TSV ledger with all nine columns non-empty,
  terminal status consistent with certificate status (`proved`/`independently
  reproduced` for proved; `refuted`/`independently reproduced` for refuted), and
  evidence binding the proof artifact path or certificate id;
- `adversarial_replication`: non-empty distinct lane (`lane != author_lane`),
  `outcome == "confirmed"`, non-empty scope, hash-bound artifact, and
  `independently reproduced` claim row bound to the artifact/certificate;
- `source_novelty`: distinct lane, artifact under `sources/`, hash-bound,
  `novelty` in `{novel, partially_novel}` (not `prior_art`), non-empty
  `closest_prior_work`, and terminal `proved`/`independently reproduced` claim;
- `verification`: non-empty exact test nodes (each path+sha256+exact
  `def test_name(`), Lean artifact under `proofs/lean/` with sha256 and
  declaration **or** explicit waiver `{waived: true, reason, substitute_tests}`
  with valid substitute test nodes, hash-bound `checker`, and non-empty
  `commands` each with command/summary and `result == "passed"` (command
  records are declared evidence; the evaluator never executes them).

If any required component is missing, tampered, non-terminal, non-independent
or unbound, `complete` is false with stable reason codes such as
`missing_certificate`, `certificate_missing_keys`, `proof_sha256_mismatch:<p>`,
`proof_claim_claim_status_not_allowed:<id>:<status>`,
`adversarial_lane_not_independent`,
`adversarial_outcome_not_confirmed:<o>`,
`source_artifact_not_under_sources:<p>`,
`source_novelty_not_accepted:prior_art`, `verification_tests_empty`,
`lean_declaration_missing`, `checker_missing:<p>` and
`verification_command_not_passed:<i>:<result>`.

**Tests + files alone are insufficient:** a queue task with notes.md, a test
node, a proved claim row and a missing/stub certificate scores `pending` (or
`failed` when enforced). The mutation tests explicitly exercise this case.

## 4. Evaluator semantics (`evaluator.py`)

Criterion kinds: `file_exists`, `text_contains`, `text_contains_all`,
`claim_status` (by `claim_id`, `evidence_contains`, or any row),
`json_value_equals`, `test_node` (exact name or any `test_`), `proof_certificate`
and `proof_certificate_any`.

Statuses:

- criterion: `passed` | `pending` | `failed`;
- task/goal derived: `satisfied` | `pending` | `stale` | `blocked` | `failed`;
- precedence: enforced failure -> `failed`; all criteria passed -> `satisfied`;
  unmet dependency -> `blocked`; stale -> `stale` (action
  `stop_or_redirect_review`); otherwise `pending` (action `propose`).

Structural validation rejects wrong schema, missing required fields, duplicate
goal/task/criterion ids, invalid status labels/statuses, unknown or cyclic
dependencies, priority-order violations, stop rules without redirect, active
goals stalled >= `stop_after_rounds_without_progress` (2) without
`obstruction_record`, done tasks with missing evidence files, done goals with
non-done tasks, invalid criterion fields/kinds, path traversal, missing required
gate criteria, non-passive protocol or fake-daemon flags.

Pending/stale without a daemon:

- Unenforced missing artifacts are `pending` and not errors; `ok` is true if
  there are no structural or enforced errors. A `done` task/goal, queue check,
  or `enforce_now: true` makes missing criteria `failed` and sets `ok` false.
- Each task and goal has a content-derived `progress_signature` over criterion
  observations (artifact SHA-256s, claim-row fingerprints, certificate verdicts
  and reasons, declared statuses). Staleness computes
  `unchanged_evaluations` from the caller's previous state, marks stale at
  `stale_after_evaluations` (default 2) or when caller `now_epoch -
  last_changed_epoch >= stale_after_seconds` (default 7 days); satisfied nodes
  are never stale; a content change resets the counter.
- `updated_state` (`round8_goal_state_v1`) is returned for the caller to
  persist; the CLI can write it only to a caller-named `--write-state` path.
  With no caller state/clock, staleness cannot advance and no epoch is invented.
- `next_wave_proposal` lists up to `--max-next` ready `pending` tasks ordered by
  (goal priority, task priority, id), excluding blocked/stale/satisfied/failed
  tasks; `stale_review` lists stale goals/tasks with reasons.

Passivity: no `import time`, `threading`, `schedule`, `socket`, `subprocess`,
`while True` or `time.time(` exists in `evaluator.py`, `certificates.py` or
`run_all.py`; tests assert this.

## 5. Validation on the current repository

Run commands:

```bash
python3 -m experiments.round8_goal.run_all          # write mission_queue_round8.json
python3 -m experiments.round8_goal.run_all --check  # byte-identical generator check
python3 -m experiments.round8_goal.run_all --status # passive baseline summary
python3 -m experiments.round8_goal.evaluator --max-next 5
python3 -m pytest -q tests/test_round8_goal.py
```

Committed-snapshot baseline (`run_all --status` at the time this lane was
committed; sibling Round-8 lanes are not merged in this worktree):
`ok = true`, 0 errors, 0 failed criteria; 80 criteria total (19 passed, 61
pending), goal derived `pending`, `R8-TCLAIMS` satisfied, `R8-TINT` blocked on cross-cutting tasks,
all five gates pending, stale lists empty, next proposal starts with `R8-TA`,
`R8-TA-ADV`, `R8-TB`, `R8-TB-ADV`, `R8-TC`. The live test asserts `ok` true and
`failed == 0` rather than freezing pending counts, because sibling lanes may
legitimately move gates from pending to passed.

Mutation/validation coverage in `tests/test_round8_goal.py` (21 test functions, 21 passed):

- committed queue structure/gates/tasks/external requirements and generator
  determinism/check mutation;
- live evaluation no-failure/pending baseline and passive-source inspection;
- complete certificate predicate for tracks A/B/C, model-field mutations, proof
  binding/hash/tamper, terminal/bound claims, independent adversarial
  replication, `sources/` novelty audit, tests/Lean/waiver/checker/commands;
- files+tests+claims without certificate stays pending and fails when enforced;
- pending vs enforced failure; tampered bound artifact changes signature;
- unchanged-evaluation and caller-clock staleness/reset, satisfied-never-stale;
- dependency blocking, proposal ordering, stale review, unknown dependency;
- queue structural mutation cases (schema, fields, statuses, duplicate ids,
  cycle, priorities, stop rules, stall obstruction, evidence, gate coverage,
  path traversal, invalid tracks/kind, passive/no-daemon flags, done-goal/task);
- verifier non-mutation of repository; CLI state round trip and exit codes;
- lane claims/notes well-formedness.

## 6. Strongest objection and scope limitations

1. **Structural completeness is not mathematical proof.** The evaluator
   verifies the declared certificate surface and artifact hashes; it cannot
   check that a proof step is valid, that a reduction preserves encodings, or
   that a claim is true. Independent adversarial/source review, external test
   run and coordinator reading remain mandatory. This is deliberately a gate
   against accepting mere files/tests, not a proof assistant.
2. **Hash binding is tamper-evident, not signed.** An actor with write access
   can edit a bound artifact and rewrite the hash; the certificate is only
   tamper-evident relative to the committed snapshot and independent review.
3. **Declared command records are self-reported.** `verification.commands`
   records command strings/results; the passive evaluator never runs them.
4. **Acceptance paths are proposals.** Sibling lanes may write different
   filenames; the coordinator can remap paths and regenerate the queue, but then
   source paths/certificate candidates must be updated consistently.
5. **Staleness is advisory.** `stale` is a caller-state scheduling signal for
   stop/redirect review, not a refutation or automatic retirement; no wake
   source or agent launch is implemented.
6. **Baseline counts move.** The committed snapshot records all gates pending;
   merged Round-8 lanes will move some predicates to passed and must keep
   `evaluate_queue` `ok` true with zero failed criteria.

## 7. Next experiment

Add a semantic review layer owned by the coordinator: run the declared
verification commands, have the independent certificate checker (X5) re-verify
each `round8_proof_certificate_v1` certificate against its own registry, then
merge lane claims and update `mission_queue_round8.json` task statuses so the
evaluator can promote the selected track gate from `pending` to `passed`
without faking execution or a wake daemon.
