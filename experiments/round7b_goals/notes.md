# Round 7B lane 10 — Automated goal generation and protocol test

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted.
All checks in this lane are deterministic text/TSV parsing and exact file/state checks;
no language model, network call, sampling, background daemon or unbounded search is used.
Machine-readable outputs are in `experiments/round7b_goals/results.json` and
`mission_queue_round7b.json`; lane claims are in `experiments/round7b_goals/claims.tsv`.

## 0. Answer in one paragraph

A deterministic extractor over `claims.tsv`, `GOALS.md` and `report*.md` finds 167
source-located findings (100 open conjectures, 30 refuted hypotheses, 29 unresolved
tensions, 6 report next experiments, 2 `GOALS.md` objectives). A fixed-weight,
factor-transparent priority rule turns 79 candidate goals into the 24-goal
`mission_queue_round7b.json`, each with dependencies, evidence paths, acceptance
files/tests/claims, stop/redirect rules and a proposed future workspace. A pure
evaluator checks whether those acceptance files, test functions and claim rows/statuses
exist, hashes canonical progress observations, and declares staleness from caller-supplied
state and optional caller clock. This tests a **goal-definition/protocol prototype**, not
autonomy: it cannot invent or judge mathematics, does not wake itself, does not run tests,
and does not launch agents. A cron/CI/systemd timer or orchestrator wake source, worktree
and worker launcher, state persistence, clock injection, semantic review, ledger merge
and stop/redirect decision all remain external.

## 1. Declared model and assumptions

Sources read (fixed committed paths):

- `claims.tsv` — integrated ledger with columns `id, claim, status, evidence, source,
  assumptions, strongest_objection, owner, round` (873 rows at this snapshot;
  statuses: 641 proved, 68 independently reproduced, 36 numerically supported,
  98 conjectural, 30 refuted).
- `GOALS.md` — open goals `G1` and `G2`, each with objective/problem, success certificate
  and stop/redirect field, plus the goal-definition protocol paragraph.
- `report.md`, `report_round3.md`, `report_round4.md`, `report_round5.md`,
  `report_round6.md` — report synthesis text; the extractor reads explicit
  "Next experiment most likely to change the answer" paragraphs and explicit
  open/unresolved report statements.

No other source is parsed into goals, and no arithmetic outside exact integer scoring is
performed. Rules are lexical and deliberately visible in `extract.py`; classification of
wording is heuristic, not a semantic proof of what a claim "really means". The extractor
records every finding's source path, row/line locator and matched rule names so a reviewer
can audit each candidate.

## 2. What the extractor finds

`extract.extract_all()` returns 167 findings:

| kind | count | subtypes |
|---|---:|---|
| `goal_objective` | 2 | `goals_md` (G1, G2) |
| `next_experiment` | 6 | `report_next_experiment` (report.md 1, round3 2, round4 1, round5 1, round6 1) |
| `open_conjecture` | 100 | 98 ledger `conjectural` rows + 2 report open statements: `open_question` 9, `prior_art_gap` 11, `unverified_source` 20, `report_open_question` 2, `conjectural_statement` 58 |
| `refuted_hypothesis` | 30 | `hypothesis_form` 6, `result_form` 24 |
| `unresolved_contradiction` | 29 | `explicit_unresolved` 8, `unaudited_support` 13, `refuted_open_boundary` 7, `ledger_status_ambiguity` 1 |

Failure boundaries checked explicitly:

- Negated/resolved conflict language is excluded: `L1-011` "conflict ... resolved in
  notes and fixture" and `R5BPRED-R5BL1-016` "0 conflict keys" do not become tensions;
  `report_round5.md` "no unresolved test or import conflicts" does not become an open
  statement.
- `conjectural_statement` rows are extracted for audit but are **not** fed into goal
  candidates: citing a reported fact/preprint is not the same as an open research question.
- Refuted rows have two text geometries in the current ledger: 6 rows state the refuted
  hypothesis (`L6-12`, `L8-C11`, `L8-C12`, `L8-C13`, `ad-16`, `ad-17`) while 24 rows state
  the refuting result (`L2-013`, `L2-R2-004`, `R4ADV-AD8-007`, ...). `extract.py` tags both
  forms and emits `LEDGER:REFUTED_STATUS_FORMS` (subtype `ledger_status_ambiguity`); a
  consumer must not infer row truth value from `status='refuted'` alone.
- Refuted claims are never turned into positive goals. Only the residual boundary in their
  `strongest_objection` (e.g. `ad-17` omega>2 open, `L5-11` charged wiring not tested,
  `R4ADV-AD8-007` other coupled CA witnesses not ruled out) becomes a redirect candidate.

## 3. Prioritized goal candidates and dependencies

`queue.build_candidates()` scores every candidate with an exported additive formula:

```
score = category_base + subtype_adjustment + 3*round
      + goal_alignment_bonus (6 if aligned to G1/G2 by declared keyword set)
      + existing_evidence_bonus (1 per existing extracted path, capped at 4)
      - source_audit_penalty (20 for SOURCE/audit-owned rows)
      + cross_source_bonus (1 per related finding sharing >=3 significant tokens,
                            capped at 6)
```

Category bases: goal objective 100, next experiment 70, open question 52,
unresolved tension 48, redirect from refutation 44, source verification 30,
meta ledger ambiguity 58. Ties break by `(-score, category_order, goal_id)`.

`mission_queue_round7b.json` caps at 24 goals (`DEFAULT_MAX_GOALS=24`); 55 candidate ids are
recorded in `omitted_candidate_ids` so nothing is silently dropped. Current selection:
2 `goal_objective`, 6 `next_experiment`, 6 `open_question`, 9 `unresolved_tension`,
1 `redirect_from_refutation`. Top priorities are `GOALS:G1` and `GOALS:G2` (109 each),
then `NEXT:report_round6:1` (97), `TENSION:R6PRED-R6L3-003` (94),
`NEXT:report_round5:1` and `TENSION:R6PRED-R6L3-004` (93).

Every goal contains:

- `id`, `priority`, `priority_score`, `priority_factors` (base/subtype/round/alignment/
  evidence/penalty/cross-source components), `category`, `subtype`, `title`, `objective`,
  `model_assumptions`, `aligned_goal`, `source_refs` (path, locator, claim id, status, round);
- `evidence_paths`: existing motivating repository paths (source file and extracted
  evidence paths; queue filters to paths that exist);
- `acceptance`: `workspace`, `files`, `tests`, `claims` and prose `criteria`. Future
  acceptance artifacts use the declared proposal convention
  `experiments/goal_<slug>/notes.md`, `tests/test_goal_<slug>.py` and
  `experiments/goal_<slug>/claims.tsv` (plus, for a conjectural ledger question, the row in
  `claims.tsv` must move to a terminal status: proved, refuted or independently reproduced);
- `stop_redirect` and staleness thresholds (`stale_after_evaluations=2`,
  `stale_after_seconds=604800`);
- `depends_on` and `requires_external_scheduler=true`.

Dependencies are deterministic and acyclic. Umbrella objectives decompose into aligned
selected subgoals (`GOALS:G1` depends on 8 aligned subgoals, `GOALS:G2` on 8); leaves take
dependencies from explicit claim-ID mentions found in extracted text that are also
selected goals. Cycle edges are skipped deterministically and recorded in
`dropped_cycle_edges` if ever produced.

The acceptance target paths are **proposals for the next wave**, not claims that the files
exist now. The coordinator may remap them and regenerate the queue; when remapped, update
the queue rather than treating the proposal as a contract.

## 4. Deterministic evaluator

`experiments/round7b_goals/evaluator.py` is a pure function over queue JSON, repo root,
opaque state and optional caller-supplied `now_epoch`:

1. `acceptance.files`: each declared path must exist relative to repo root; file hashes
   feed the signature.
2. `acceptance.tests`: each entry is either `path::test_name` (file must exist and contain
   an exact `def test_name(` definition) or `path` (file must exist and contain some
   `def test_...(` function).
3. `acceptance.claims`: each spec names a TSV `source` and either `claim_id` or
   `evidence_contains`, with optional `status_in`. The source must exist with header
   columns `id, claim, status, evidence`; a matching row must exist and satisfy the status
   filter. **Existence only: tests are not executed and claims/proofs are not semantically
   checked.**
4. `progress_signature`: SHA-256 of canonical observations (paths, existence, file hashes,
   test-presence booleans/reasons, matched claim ids/statuses and row fingerprints). It is
   content-derived and independent of wall-clock time.
5. Progress label: `accepted` when all three check families pass; `in_progress` when at
   least one artifact passes; otherwise `not_started`.
6. Staleness:
   - accepted goals are never stale (`acceptance_met`);
   - if `unchanged_evaluations >= stale_after_evaluations` -> stale
     (`no_progress_for_N_evaluations`), where the evaluator increments the counter only
     from state supplied by the caller;
   - if caller gives `now_epoch` and `now_epoch - last_changed_epoch >= stale_after_seconds`
     -> stale (`time_threshold_exceeded`);
   - first evaluation is not stale; without a caller clock no time threshold can fire.
7. Queue evaluation adds dependency blocking (`blocked_by` for unmet/unknown dependencies),
   `action` (`none`, `wait_on_dependencies`, `stop_or_redirect_review`, `propose`), summary
   id lists, `stale_review`, and `next_wave_proposal` = top-priority ready goals (acceptance
   unmet, no blocked dependency, not stale).

CLI usage (passive, one shot, no polling):

```bash
python3 -m experiments.round7b_goals.evaluator \
  --queue mission_queue_round7b.json --root . \
  --state /path/to/state.json --write-state /path/to/state.json \
  --now-epoch "$(date +%s)" --max-next 5
```

Baseline run without state: all 24 goals are `not_started`; `GOALS:G1` and `GOALS:G2` are
blocked on aligned subgoals; 22 goals are ready; the first five proposed ids are
`NEXT:report_round6:1`, `TENSION:R6PRED-R6L3-003`, `NEXT:report_round5:1`,
`TENSION:R6PRED-R6L3-004`, `NEXT:report_round4:1`.

## 5. What still requires an external scheduler / wake source

This package does **not** fake a daemon. Explicitly external:

- **Wake/tick source:** cron, CI schedule, systemd timer or parent orchestrator must invoke
  the evaluator. There is no loop, thread, async task, webhook or socket in the package.
- **Worktree and worker launch:** a launcher must create the worktree, choose model and
  budget, and spawn a worker for a proposed id. The evaluator returns only an ordered id
  list with priorities and titles.
- **Clock and state persistence:** the evaluator reads no clock; it returns `updated_state`
  and writes it only to a path named by the caller (`--write-state`). The caller must pass
  `now_epoch` and carry state between wake-ups; otherwise staleness never advances.
- **Compute caps and concurrency:** budget allocation, bounded-search caps per goal,
  parallel lane count and run cancellation are scheduler decisions.
- **Semantic acceptance:** humans or adversarial reviewers must verify that a new test
  actually checks the intended certificate, that a claim label is justified, and that the
  strongest objection is preserved. File/test/claim existence is necessary but not
  sufficient.
- **Ledger merge and status updates:** an integrator must merge lane-local `claims.tsv`
  into the integrated ledger and change source claim statuses; the evaluator never edits
  ledgers.
- **Stop/redirect action:** the evaluator flags `stale`/`stop_or_redirect_review`; a
  scheduler or owner must decide whether to redirect, extend the cap or retire the goal.
- **Acceptance-path remapping:** the `experiments/goal_<slug>/` convention is a proposal;
  the coordinator owns final lane directory and test naming.

`mission_queue_round7b.json` records this boundary in `external_requirements`
(`scheduler_wake_source_required`, `not_implemented`, `evaluator_is_passive`,
`no_daemon_or_polling_in_package`).

## 6. Strongest objection and scope limitations

1. **Lexical extraction is not semantic goal invention.** Rules find phrases and ledger
   structures; they cannot prove that a candidate is the right next mathematical question,
   nor detect a paraphrase or new kind of contradiction. False positives/negatives are
   controlled only on the current corpus and synthetic fixtures.
2. **Priorities are hand-chosen configuration.** Category bases, the 24-goal cap, keyword
   alignment terms and the source-audit penalty are declared judgment calls. The score is
   transparent and reproducible, not a validated utility function; a small weight change
   can reorder the queue.
3. **Dependency coverage is sparse.** Only umbrella decomposition and explicit claim-ID
   mentions produce edges; real mathematical prerequisites that are not written as claim ids
   are not captured.
4. **Existence checks can be gamed.** A stub test file or empty note passes acceptance
   checks; the evaluator deliberately does not execute pytest (that is a scheduler action)
   and cannot verify proofs.
5. **No autonomous wake or state.** Without an external caller and persisted state, the
   evaluator has no reaction to time passing and no way to launch the next wave. "Autonomy"
   here means deterministic goal extraction, prioritisation and progress evaluation under
   external orchestration, not a self-starting agent.
6. **Corpus mutation changes the queue.** Source hashes and counts are recorded at
   generation time; later `claims.tsv` or report edits require regenerating
   `mission_queue_round7b.json` and `results.json`. Historical refuted-row form ambiguity
   is surfaced rather than silently normalized.

## 7. Reproduction and validation

```bash
python3 -m experiments.round7b_goals.run_all --check
python3 -m experiments.round7b_goals.run_all --evaluate-baseline
python3 -m pytest -q tests/test_round7b_goals.py
```

Fast targeted tests cover live extraction, `GOALS.md` parsing, mini-corpus determinism,
queue structure/dependencies/acceptance contract, committed artifact consistency,
file/test/claim evaluator checks, signature changes, serialized state round trips,
evaluation-count and caller-clock staleness, dependency blocking, next-wave proposal and
CLI persistence; see `tests/test_round7b_goals.py` for the exact test list.

## 8. Next experiment most likely to change the answer

Add a semantic/execution layer owned by an actual orchestrator: run pytest for accepted
test nodes, require a checker/certificate review record, and feed real worker outcomes back
into `updated_state`. That would test whether the deterministic queue's priorities lead to
useful next-wave work, closing the remaining gap between lexical goal extraction and
observed research progress. Until then the correct status is a **proved deterministic
goal/protocol prototype with explicit external-scheduler boundary**, not an autonomous
research agent.
