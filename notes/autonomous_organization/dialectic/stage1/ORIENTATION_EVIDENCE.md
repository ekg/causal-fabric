# Stage 1 mandatory-orientation evidence record

*Ninth-auditor remediation. Initial evidence collected 2026-12-31
20:07–20:17 UTC by session `a0bfc1d1-0fd7-4134-99ed-f631057226b5`
(research-worker); updated by orientation-compliant remediation session
`d72eb1e1-d227-4723-a702-aa110fc48db5` (research-worker, started
2026-12-31T20:17:59Z). Repository HEAD is `0c75cca4`; the working tree carries
uncommitted remediation edits to the permitted Stage-1 notes/discovery,
`check_stage1.py` and `manifest.json`, plus the earlier `d34e3de2` edits to
`report.md` and the mandatory discovery note. No commit was made.*

**Current remediation session read evidence (`d72eb1e1`).** Before reading any
prior stage note, auditor note, or checklist, session `d72eb1e1` read the four
mandatory AO documents in full on 2026-12-31 at 20:18:03.526Z (`AGENTS.md`,
also delivered in system project context at session start 20:18:00Z),
20:18:03.528Z (`DIRECTION.md`), 20:18:03.529Z
(`AUTONOMOUS_ORGANIZATION_AGENDA.md`), and 20:18:03.533Z
(`manuscript_necessary_fabric.md`). The two successor documents named in the
remediation prompt (`SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`) are absent from the main
checkout (ENOENT at 20:18:03.534Z); they were read from the separate
`spontaneous-organization-round1` branch object at 20:18:09.8Z before any
prior note. The first prior-stage-note read was `orientation.md` at
20:18:16.835Z. Its session log is
`/home/erikg/.pi/agent/sessions/--home-erikg-causal-fabric--/2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0/d72eb1e1-d227-4723-a702-aa110fc48db5/run-0/session.jsonl`.
It reverted `check_stage1.py` to strict preservation at 20:21:30Z, wrote the
remediation `orientation.md` section at 20:33:05Z (after the strict-checker
edit and initial verifier/pytest runs, but before note/manifest finalization
and full checker gates), and authored the refreshed notes, claims, manifest
and gates; this timing is recorded without claiming pre-work orientation for
that first checker edit. It claims no operator acceptance.

This record audits the actual session logs for every Stage 1 participating
subagent session, the main session, and the later Stage-1 compatibility/final
gate workers. It distinguishes what is proven contemporaneously from what
remains a historical exception. No operator acceptance of the historical
exception was found (the operator messages in the main session on 2026-12-31
are at 09:07:45, 09:26:02, 09:36:30, 10:44:01, and 17:03:10; none accepts the
orientation-process exception). No external literature was required for this
internal evidence audit and no novelty claim is made.

## 1. Evidence basis and counting rules

Primary evidence is the read-only session JSONL logs under:

`/home/erikg/.pi/agent/sessions/--home-erikg-causal-fabric--/`

Main session log:
`2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0.jsonl`.

Subagent logs:
`2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0/<session-dir>/run-0/session.jsonl`
(full session directory names are listed in Appendix A; timestamps are UTC,
2026-12-31 unless stated).

Counting rules applied to the logs:

- Required documents: `AGENTS.md`, `DIRECTION.md`,
  `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
  `manuscript_necessary_fabric.md` (412 lines, 22,591 bytes at the relevant
  commits; each required doc is below the read-tool truncation limits).
- `AGENTS.md` counts as delivered for every subagent when the system message's
  `sections.project_context` contains the full
  `<project_instructions path="/home/erikg/causal-fabric/AGENTS.md">` text. I
  verified that each subagent system message contains both the first heading
  and the final sentence (`must not displace the conceptual question.`). The
  main session's system message has no `project_context`; the main session
  instead read `AGENTS.md` via the `read` tool.
- `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
  `manuscript_necessary_fabric.md` were counted only when a tool result
  actually returned the document content, verified by matching both its first
  line and its final line (or, for chunked reads, complete contiguous line
  coverage). File names in prompts, `ls`/`find`/`wc`, `sha256sum`, `grep`
  matches, diffs, and edits were **not** counted as reads.
- Chunked full reads were accepted only when the chunks together covered the
  whole file: `678bbe24` read manuscript lines 1–400 at 11:29:03 and 401–412 at
  11:29:04; `d53e8104` `head -100` at 12:48:24 and offset-100 read at 12:48:29.
  `1fae0f65` only ran `head -120 manuscript_necessary_fabric.md` at 10:30:44
  and never read the rest.
- `COMPLIANT`: all four required documents read/delivered in full before any
  prior stage note, auditor note (including `run.json` audit reports), or
  checklist/gate artifact was read, and before the first repo write.
- `ORDERING`: all four documents were eventually read in full before the first
  substantive write, but a prior note/auditor/checklist read occurred before
  the last required document completed.
- `INCOMPLETE`: one or more required documents were never read in full.
- The external dialectic auditor is not a pi session in this directory; its
  reports are embedded in `run.json` and were treated as auditor notes when
  read.

## 2. Main session and orientation-record timing

Main session (`2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0.jsonl`):

- `AGENTS.md`: read in full 2026-12-30T22:01:33.665Z via `read` (3,434 chars;
  first and last lines verified). No `project_context` in its system message.
- `DIRECTION.md` and `manuscript_necessary_fabric.md`: read in full
  2026-12-31T09:08:01.817Z via `read` (19,322 and 22,559 chars; first and last
  lines verified), immediately after the 09:07:45 operator directive.
- `AUTONOMOUS_ORGANIZATION_AGENDA.md`: **authored/written** by the main session
  at 09:10:38 (first Stage 1 write); it could not have pre-read a file it
  created. It later read the agenda at 17:03:16 during the successor-program
  reorientation.
- First Stage 1 write 09:10:38 was after the full AGENTS/DIRECTION/manuscript
  reads. Main thus meets the pre-write read requirement for the three existing
  documents and authored the fourth; the agenda pre-read is not applicable.

Orientation-record timing (reported without retrospective claims):

- 09:17:00 main wrote `notes/autonomous_organization/orientation.md` for the
  refocus study, after creating its first refocus study files (09:10:38–09:15:23).
- Stage 1 dialectic subagents started 09:37:23. `notes/autonomous_organization/dialectic/stage1/orientation.md`
  was first written by session `b6dcbc30` at **09:42:27**, after main's Stage 1
  code/data work and after worker reads began. There was no pre-work Stage 1
  orientation record for the initial pass.
- The first-auditor rework orientation was written by `98966854` at 11:15:14
  (commit `77d76113`), after first-rework code edits began at 10:54:00 and
  verifier edits at 11:03:32. Its text explicitly acknowledges that the
  initial pass (commit `6aa4133b`) had no pre-work orientation record and
  claims no retrospective orientation for it.
- Main wrote pre-work orientation records for the subsequent reworks before
  spawning their workers: 11:28:35 (2nd rework; spawn 11:28:53), 12:47:49 (3rd;
  spawn 12:48:11), 13:58:43 (4th; spawn 13:58:53), 16:00:10 (5th; spawn
  16:00:25).
- For the ninth-auditor remediation spawned at 20:00:32, no new orientation
  record was written before the spawn; the existing 16:00 fifth-auditor record
  remained and was read by `d34e3de2` at 20:00:58 and by the earlier evidence
  worker `a0bfc1d1`.
- For the orientation-compliant remediation session `d72eb1e1` spawned at
  20:17:59, the four mandatory AO documents were read in full by 20:18:03.533Z
  before any prior note (first prior note `orientation.md` 20:18:16.835Z). Its
  remediation `orientation.md` section was written at 20:33:05Z, after the
  strict-checker revert (20:21:30Z) and initial verifier/pytest runs, before
  manifest/notes finalization and full checker gates; this is the current
  remediation record, not a retrospective claim about the initial pass.

## 3. Per-session compliance table

Legend: all times are UTC on 2026-12-31; `ctx` means full AGENTS system-context
delivery at the listed system-message timestamp; `AG`/`DIR`/`AGENDA`/`MS`
are the four required documents. “First prior” is the first note/auditor/
checklist content read; metadata commands are excluded. “First write” is the
first repository write/edit (temp-only commands excluded).

### Initial Stage 1 pass (09:37–10:36)

| Session | Role / duty | Start–end | AG | DIR | AGENDA | MS | First prior/auditor/checklist | First write | Compliance |
|---|---|---|---|---|---|---|---|---|---|
| `8a5b2d9c` | initial verifier/checker/tests | 09:37:23–09:54:11 | ctx 09:37:25; read 09:37:27 | 09:37:28 | 09:37:28 | 09:37:29 | prior checker/manifest 09:37:45 (after docs) | 09:44:34 | COMPLIANT |
| `b6dcbc30` | initial docs/notes; wrote first Stage 1 orientation | 09:37:23–09:52:13 | ctx 09:37:25; read 09:37:27 | 09:37:29 | 09:37:29 | 09:37:29 | `run.json` 09:37:34 | 09:42:27 | COMPLIANT |
| `b6f3c4ef` | initial Lean | 09:37:23–09:39:53 | ctx 09:37:25; read 09:37:27 | 09:37:27 | 09:37:27 | 09:37:31 | code/Lean 09:37:29 (before MS; not note/auditor/checklist) | 09:38:43 | COMPLIANT* (code before MS) |
| `b13786c5` | initial visualizations | 09:37:23–09:48:41 | ctx 09:37:25; read 09:37:27 | 09:37:27 | 09:37:27 | 09:37:27 | code 09:37:31 (after docs) | 09:44:26 | COMPLIANT |
| `f89b9f4c` | independent reviewer (read-only) | 09:37:23–09:54:55 | ctx 09:37:25; read 09:37:30 | 09:37:30 | 09:37:30 | 09:37:32 | root/notes STATUS 09:37:35 | none | COMPLIANT (read-only) |
| `0928da59` | initial code fixes | 09:56:10–10:02:59 | ctx 09:56:11; read 09:56:14 | 09:56:14 | 09:56:16 | 09:56:16 | checker/tests 09:56:47 (after docs) | 10:00:07 | COMPLIANT |
| `965284eb` | initial verifier/checker sync | 10:03:20–10:30:10 | ctx 10:03:21; read 10:04:08 | 10:04:08 | 10:05:38 | 10:07:30 | code 10:07:18 (before MS; not note/auditor/checklist); tests/checker 10:08:44 | 10:15:27 | COMPLIANT* (code before MS) |
| `188d427b` | initial docs sync | 10:03:20–10:10:37 | ctx 10:03:22; read 10:03:24 | 10:03:24 | 10:03:26 | 10:03:26 | code 10:03:28; prior notes after | 10:07:32 | COMPLIANT |
| `1fae0f65` | initial final gates | 10:30:25–10:36:18 | ctx 10:30:26; read 10:30:38 | 10:30:38 | 10:30:44 | **10:30:44 `head -120` only (partial)** | manifest/checker/claims/discovery 10:30:57 | 10:32:37 (manifest) | **INCOMPLETE** (MS partial) |

\* For `b6f3c4ef` and `965284eb`, code/Lean was read before the manuscript
finished, but no prior note, auditor note, or checklist was read before the
manuscript; all four docs completed before any write.

### Auditor reworks and later workers (10:48–20:08)

| Session | Role / duty | Start–end | AG | DIR | AGENDA | MS | First prior/auditor/checklist | First write | Compliance |
|---|---|---|---|---|---|---|---|---|---|
| `6f449e46` | 1st-auditor code | 10:48:50–10:59:48 | ctx 10:48:51; read 10:48:53 | 10:48:53 | 10:48:55 | 10:48:57 | attempted audit ENOENT 10:48:55; actual audit/notes 10:49:03 | 10:54:00 | COMPLIANT |
| `0f6c8bbc` | 1st-auditor verifier/checker | 11:00:26–11:09:48 | ctx 11:00:28; read 11:00:29 | 11:00:29 | 11:00:32 | 11:00:33 | `discoveries.md` 11:00:34 | 11:03:32 | COMPLIANT |
| `98966854` | 1st-auditor docs + orientation | 11:10:07–11:23:11 | ctx 11:10:08; read 11:10:11 | 11:10:10 | 11:10:11 | 11:10:12 | attempted audit ENOENT 11:10:11; actual notes 11:10:14 | 11:15:14 | COMPLIANT |
| `5bcc6465` | 2nd-auditor code/visualize | 11:28:56–11:48:14 | ctx 11:28:57; read 11:29:00 | 11:28:59 | 11:29:00 | 11:29:00 | `run.json` 11:29:01 | 11:34:04 | COMPLIANT |
| `678bbe24` | 2nd-auditor Lean | 11:28:56–11:41:30 | ctx 11:28:57; read 11:28:59 | 11:28:59 | 11:29:00 | 11:29:03–11:29:04 chunked full | manifest 11:29:02 (code 11:29:01) **before MS completed**; notes 11:29:07 | 11:37:47 | **ORDERING** |
| `8534c160` | 2nd-auditor verifier/checker | 11:48:42–12:17:00 | ctx 11:48:43; read 11:48:46 | 11:48:46 | 11:48:47 | 11:48:47 | `run.json`/manifest 11:48:49 | 11:56:19 | COMPLIANT |
| `45b5d5d2` | 2nd-auditor docs | 12:09:09–12:32:24 | ctx 12:09:11; read 12:09:24 | 12:09:17 | 12:09:24 | 12:09:26 | **auditor `run.json` 12:09:24 before MS** | 12:20:13 | **ORDERING** |
| `aaa1c410` | targeted `run_all` fix | 12:19:20–12:22:34 | ctx 12:19:22 (no tool read) | 12:19:23 | **never** | **never** | code 12:19:29 (no AGENDA/MS) | 12:20:17 | **INCOMPLETE** (AGENDA+MS never) |
| `49314fbd` | 2nd-auditor final gates | 12:32:35–12:42:13 | ctx 12:32:37 (no tool read) | 12:32:38 | 12:32:38 | 12:32:41 | **auditor `run.json` + manifest 12:32:40 before MS** | 12:36:13 | **ORDERING** |
| `d53e8104` | 3rd-auditor code/visualize | 12:48:13–13:04:18 | ctx 12:48:14; read 12:48:18 | 12:48:17 | 12:48:18 | 12:48:24 `head -100` + 12:48:29 rest (full) | **`run.json` 12:48:21, recovery/events 12:48:22 before MS completed** | 12:52:45 | **ORDERING** |
| `9180a705` | 3rd-auditor Lean | 12:48:13–12:54:03 | ctx 12:48:14; read 12:48:16 | 12:48:16 | 12:48:17 | 12:48:18 | **`run.json` listed before MS in same message 12:48:18** | 12:52:21 | **ORDERING** |
| `4e611e9f` | 3rd-auditor verifier/checker | 13:04:31–13:30:43 | ctx 13:04:33 (no tool read) | 13:04:35 | 13:04:35 | 13:04:43 | **`run.json` audit report printed 13:04:37–13:04:41 before MS** | 13:12:56 | **ORDERING** |
| `4d917246` | 3rd-auditor docs | 13:04:47–13:35:03 | ctx 13:04:49; read 13:04:58 | 13:04:58 | 13:05:00 | 13:05:00 | `run.json`/orientation 13:05:01 | 13:08:25 | COMPLIANT |
| `3ee8667d` | 3rd-auditor final gates | 13:35:14–13:50:36 | ctx 13:35:16; cat 13:35:18 | 13:35:18 | 13:35:19 | **never** | manifest 13:35:21 (MS never read) | 13:39:40 | **INCOMPLETE** (MS never) |
| `1203dca8` | 4th-auditor code/data/viz | 13:58:55–14:13:34 | ctx 13:58:56; cat 13:58:58 | 13:58:58 | 13:58:59 | 13:58:59 | `run.json` 13:59:00; orientation 13:59:04 | 14:03:31 | COMPLIANT |
| `cfcd82a2` | 4th-auditor verifier/checker | 14:14:01–15:08:48 | ctx 14:14:03; read 14:14:08 | 14:14:04 | 14:14:10 | 14:14:10 | `run.json` 14:14:10 (listed after MS in same message) | 14:22:31 | COMPLIANT* (same-message order) |
| `8d3883df` | 4th-auditor docs | 14:14:02–14:26:58 | ctx 14:14:03; read 14:14:06 | 14:14:06 | 14:14:06 | 14:14:07 | **stage-1 orientation 14:14:06 before MS** | 14:19:29 | **ORDERING** |
| `8be36a85` | 4th-auditor final gates | 15:09:06–15:54:35 | ctx 15:09:07 (no tool read) | 15:09:12 cat | 15:09:12 cat | 15:09:12 cat | manifest/discovery 15:09:21 | 15:18:30 | COMPLIANT |
| `5070a627` | 5th-auditor code/data/viz | 16:00:27–16:20:49 | ctx 16:00:29; read 16:00:33 | 16:00:31 | 16:00:33 | 16:00:36 | **auditor `run.json`/recovery 16:00:33 before MS** | 16:06:41 | **ORDERING** |
| `4540e850` | 5th-auditor verifier/checker | 16:21:10–17:09:14 | ctx 16:21:11; read 16:21:13 | 16:21:13 | 16:21:16 | 16:21:16 | `run.json` 16:21:19 | 16:29:34 | COMPLIANT |
| `8d118714` | 5th-auditor docs | 16:21:10–16:32:27 | ctx 16:21:12; read 16:21:15 | 16:21:13 | 16:21:15 | 16:21:15 | `run.json`/orientation 16:21:15 (listed after MS in same message) | 16:25:37 | COMPLIANT* (same-message order) |
| `017728eb` | Stage-1 checker allowlist + notes (successor allowlist sync) | 17:10:21–17:16:40 | ctx 17:10:23; read 17:10:29 | 17:10:29 | **never** | **never** | `check_stage1.py` 17:10:32; SPONT docs 17:10:31; notes 17:10:48 | 17:12:35 | **INCOMPLETE** (AO AGENDA+MS never) |
| `404df630` | 5th-auditor final gates (successor-phase prompt) | 17:20:55–18:06:33 | ctx 17:20:57; read 17:21:03 | 17:21:03 | **never** | **never** | `run.json` 17:21:09; SPONT docs 17:21:06 | 17:37:16 | **INCOMPLETE** (AO AGENDA+MS never) |
| `d34e3de2` | 9th-auditor doc fixes | 20:00:34–20:08:36 | ctx 20:00:36; read 20:00:45 | 20:00:42 | 20:00:45 | 20:00:50 | orientation 20:00:58; SPONT docs searched, absent on main | 20:04:50 | COMPLIANT (AO four; SPONT files absent) |
| `a0bfc1d1` | orientation-evidence worker (initial record) | 20:07:14–20:17:59 | ctx 20:07:15; read 20:07:18 | 20:07:18 | 20:07:18 | 20:07:18 | stage orientation read during first tool block; SPONT files absent, later read from branch git object | this file | COMPLIANT (evidence record; not retained artifact author) |
| `d72eb1e1` | ninth-auditor remediation: strict checker, notes, manifest, fresh final gates | 20:17:59– | ctx 20:18:00; read 20:18:03.526 | 20:18:03.528 | 20:18:03.529 | 20:18:03.533 | orientation/prior notes 20:18:16.835 | `check_stage1.py` 20:21:30 | COMPLIANT (four AO docs before any prior note/write; successor docs absent on main, read from branch 20:18:09 before prior notes; orientation section 20:33:05 after checker revert but before manifest/notes final gates) |

## 4. Supersession and reliance of noncompliant/support work

The following noncompliant/support outputs are superseded or not relied upon
as sole evidence for retained Stage 1 claims:

- **`1fae0f65` (initial final gates; MS partial).** Its manifest write at
  10:32:37 was overwritten by `98966854`'s orientation-compliant manifest writes
  at 11:20:08/11:22:05 and by every later final-gates manifest; it authored no
  retained scientific/note artifact. Its verification is superseded by later
  orientation-compliant gate workers.
- **`aaa1c410` (targeted `run_all.py` fix; AGENDA/MS never read).** Its
  `run_all.py` edit and regenerated `data/results.json` were subsequently
  edited/regenerated by later code/data workers (`d53e8104`, `5070a627`, and
  orientation-compliant `1203dca8` at 14:03–14:10), and the retained results
  were independently validated by orientation-compliant verifier `4540e850`
  (verifier/tests/checker and Lean compile). No retained claim rests solely on
  `aaa1c410`.
- **`3ee8667d` (3rd-auditor final gates; MS never read).** Its notes were
  overwritten by the later docs workers `4d917246` (orientation-compliant) and
  `8d3883df`/`8d118714`; its manifest was overwritten by orientation-compliant
  `8be36a85` (15:35:12) and later final gates. Its output is not retained.
- **Ordering-violation workers whose artifacts were overwritten:** `45b5d5d2`
  docs overwritten by `4d917246` (compliant) and later docs workers;
  `49314fbd` notes/manifest overwritten by `4d917246` (compliant) and
  `8be36a85` (compliant); `4e611e9f` verifier/tests/checker overwritten by
  `cfcd82a2` (compliant) and `4540e850` (compliant); `8d3883df` docs overwritten
  by `8d118714` (compliant). None of these is retained.
- **Ordering-violation workers with retained artifacts, revalidated by later
  orientation-compliant workers:**
  - `678bbe24` Lean was overwritten by `9180a705`; the retained Lean was then
    independently compiled/axiom-checked by compliant `4d917246` and
    `8be36a85` (checker Lean compile/axioms, rc0) and compiled by compliant
    `4540e850` (Lean compile rc0).
  - `d53e8104` code was later edited by orientation-compliant
    `1203dca8` and by ordering-violation `5070a627`; retained code/verifier
    results were validated by compliant `4540e850`.
  - `9180a705` authored the retained Lean (not overwritten afterwards); it was
    revalidated as above by compliant `4d917246`, `8be36a85`, and `4540e850`.
  - `5070a627` authored the retained final code/data/visualization edits (all
    four documents were complete by 16:00:36, before its first write at
    16:06:41, but `run.json`/recovery were read at 16:00:33 before the
    manuscript). Its retained gate work was independently revalidated by
    compliant `4540e850` (verifier diagnostic PASS, pytest 11 passed, visualize
    ok, Lean compile rc0), though its manifest was pending final gates.
  - **`017728eb` (checker successor allowlist + notes wording) — REMOVED /
    SUPERSEDED by orientation-compliant remediation `d72eb1e1`.** The retained
    allowlist version of `check_stage1.py` (old sha256 `96e8023a...`) was
    reverted to strict baseline preservation (current sha256
    `36706b4853481c40190673b57862b7bffa6ae41db4644081871245103d2eb818`, 25,341
    bytes): only AO Dialectic Stage-1 prefixes and the exact discovery note
    are allowed; successor entries/comments are gone. Its successor
    preservation wording in `report.md`, `STATUS.md`, `evidence_record.md`,
    `dispositions.md`, `discoveries.md`, `ASSUMPTIONS.md` and the discovery
    note was removed/rewritten; the discovery note had already been replaced
    by `d34e3de2` (condensed 741 words preserved). No retained bytes from
    this work remain.
  - **`404df630` (retained manifest + note sync) — REMOVED / SUPERSEDED by
    orientation-compliant remediation `d72eb1e1`.** The retained manifest (old
    sha256 `ef1f9b0481d8dc505ec731a6346e70973b1620a5a5bb21caffa71e950a6f7bc7`)
    was regenerated by `d72eb1e1` over all 30 required Stage-1 artifacts with
    current hashes and claim sha; its note sync in `claims.tsv`, `STATUS.md`,
    `evidence_record.md`, `report.md`, `discoveries.md`, `ASSUMPTIONS.md`,
    `dispositions.md` and the discovery note was re-read, rewritten or
    refreshed by `d72eb1e1` (`claims.tsv` independently re-read and reissued
    with remediation provenance; discovery note replaced by `d34e3de2`, 741
    words preserved). No noncompliant output is relied upon.

## 5. Previously retained exceptions — removed/superseded by ninth-auditor remediation

The two previously retained exceptions identified by `a0bfc1d1` were both
contributors whose prompts substituted the successor Spontaneous Organization
documents for the two AO agenda/manuscript documents:

1. **`017728eb` (17:10:21–17:16:40).** Read full `AGENTS.md`, `DIRECTION.md`,
   `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, and
   `notes/spontaneous_organization/orientation.md`; never read
   `AUTONOMOUS_ORGANIZATION_AGENDA.md` or `manuscript_necessary_fabric.md`
   (verified: no content body in tool results). It edited retained
   `check_stage1.py` (allowlist for additive successor paths; old sha256
   `96e8023a...`) and preservation wording in `report.md`, `STATUS.md`,
   `evidence_record.md`, `dispositions.md`, `discoveries.md`,
   `ASSUMPTIONS.md`, and the discovery note (the latter later replaced by
   `d34e3de2`). **Status after remediation:** all of these retained outputs
   are removed/superseded by orientation-compliant `d72eb1e1`: `check_stage1.py`
   reverted to strict baseline (`36706b48...`, 25,341 bytes; only AO Dialectic
   prefixes + exact discovery note allowed), all successor wording removed
   from the retained notes/discovery, and the 741-word discovery note from
   `d34e3de2` preserved. No `017728eb` bytes remain in the retained tree.
2. **`404df630` (17:20:55–18:06:33).** Read full `AGENTS.md`, `DIRECTION.md`,
   `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, and
   `notes/spontaneous_organization/orientation.md`; never read
   `AUTONOMOUS_ORGANIZATION_AGENDA.md` or `manuscript_necessary_fabric.md`
   (no content body in tool results; only a hash command at 17:41:10). It
   regenerated the retained `manifest.json` at 17:41:29 (old sha256
   `ef1f9b0481d8dc505ec731a6346e70973b1620a5a5bb21caffa71e950a6f7bc7`) and
   edited retained `claims.tsv`, `STATUS.md`, `evidence_record.md`,
   `report.md`, `discoveries.md`, `ASSUMPTIONS.md`, `dispositions.md`, and
   the discovery note. **Status after remediation:** its manifest is
   superseded by the fresh manifest regenerated by orientation-compliant
   `d72eb1e1`; all touched notes/discovery were rewritten/refreshed by
   `d72eb1e1`, and `claims.tsv` was independently read and reissued with
   remediation provenance. No `404df630` output is relied upon.

No retained Stage 1 contribution from a noncompliant session remains, and no
operator acceptance is claimed.

## 6. Precise conclusion

Contemporaneously proven from session logs:

- Every subagent session received full `AGENTS.md` via system project context
  at session start (except main, which read it in full 2026-12-30 22:01:33),
  and every session that is marked COMPLIANT read `DIRECTION.md`,
  `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and `manuscript_necessary_fabric.md` in
  full before reading prior notes/auditor notes/checklists and before writing.
- The main session read full AGENTS/DIRECTION/manuscript before its first
  Stage 1 write and authored the agenda; its initial Stage 1 pass had no
  pre-work orientation record.
- Initial Stage 1 orientation was first recorded 09:42:27 after work began;
  the 77d76113 orientation explicitly acknowledges that initial-pass defect.
  First-auditor rework orientation (11:15:14) was written after that rework's
  code/verifier edits started; main wrote pre-work orientation records for the
  2nd–5th reworks; no new orientation record preceded the 20:00 ninth-auditor
  spawn. For the remediation session `d72eb1e1`, the four AO mandatory reads
  preceded every prior note and write (20:18:03Z); its remediation orientation
  section was written at 20:33:05Z (after the strict-checker revert and
  initial verifier/pytest runs, before manifest/notes finalization and full
  checker gates), recorded honestly without claiming pre-work timing for that
  first checker edit.
- Support outputs of `1fae0f65`, `aaa1c410`, and `3ee8667d` are superseded/not
  relied upon for retained claims; ordering-violation outputs except the
  retained Lean/code were overwritten, and the retained Lean/code were
  revalidated by later orientation-compliant workers (`4d917246`, `8be36a85`,
  `4540e850`, `1203dca8`).

What remains historically recorded (all retained outputs superseded;
no operator acceptance claimed):

1. The initial Stage 1 pass had no pre-work orientation record (acknowledged
   in `77d76113`; no retrospective claim).
2. `1fae0f65`, `aaa1c410`, and `3ee8667d` did not read all four required
   documents in full; their direct outputs are superseded as documented above.
3. Eight sessions read all four documents only after a prior
   note/auditor/checklist read (all before substantive writing): `678bbe24`,
   `45b5d5d2`, `49314fbd`, `d53e8104`, `9180a705`, `4e611e9f`, `8d3883df`,
   `5070a627`. Their retained artifacts are limited to the revalidated Lean and
   code/data described above, except where overwritten.
4. **No retained mandatory-read exceptions remain.** The previously retained
   `017728eb` (checker allowlist + note wording) and `404df630` (manifest and
   note sync) outputs were removed/superseded by orientation-compliant
   remediation session `d72eb1e1`, which read all four AO documents before any
   prior note and regenerated the strict checker state, notes, claims and
   manifest and ran fresh gates. No operator acceptance was found in the logs
   and none is claimed.

## 7. Ninth-auditor remediation validation (orientation-compliant session
`d72eb1e1`)

- Mandatory reads: `AGENTS.md`, `DIRECTION.md`,
  `AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md` in
  full at 20:18:03.526–20:18:03.533Z before any prior stage note/auditor
  note/checklist; first prior note 20:18:16.835Z.
- Strict checker: `check_stage1.py` sha256
  `36706b4853481c40190673b57862b7bffa6ae41db4644081871245103d2eb818` (25,341
  bytes); `_path_allowed` true only for AO Dialectic Stage-1 prefixes and the
  exact discovery note, false for prior tracked paths and successor paths;
  `_preservation_errors` over actual baseline diff/status `[]`.
- Fresh gates (after final note edits and manifest refresh): `verifier.py
  --json` PASS rc0, 30 checks, 0 errors, 1252 tamper probes/16 categories, 0
  failures; `pytest -q test_stage1_contract.py` 11 passed in 425.73s;
  `visualize.py --check --json` ok=true/3 SVGs/errors=[];
  `check_stage1.py --json` overall PASS `errors=[]` from repository root AND
  `/tmp` (Lean compile rc0, axiom probe rc0, all five theorems allowed axioms
  only; strict preservation baseline `5277dc49` verified); `manifest.json`
  regenerated over all 30 required Stage-1 artifacts with `claim_count=11`,
  `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`, five
  theorem names and tamper floor `{"total":1252,"categories":16}`.
- Result: no retained mandatory-read exceptions remain; `017728eb` and
  `404df630` retained outputs are removed/superseded; no operator acceptance
  is claimed; historical initial-pass orientation timing remains recorded
  honestly; all scientific counts/claims, the `{n-2,n-1}` adaptive scale
  schedule and the condensed 741-word discovery note are preserved.

## Appendix A — Full session directory names

All are under
`/home/erikg/.pi/agent/sessions/--home-erikg-causal-fabric--/2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0/`
with `run-0/session.jsonl`:

`8a5b2d9c-9da6-47d3-83c2-40e517bad90e`,
`b6dcbc30-c78f-4de8-b270-570183caa475`,
`b6f3c4ef-992a-465c-92d5-1d197948cf7c`,
`b13786c5-ef54-4f71-acf2-4ebdbad2f7c5`,
`f89b9f4c-0331-4f84-895b-c323a4b957d3`,
`0928da59-cdab-48ca-9530-0f79ce4b9cc1`,
`965284eb-dda1-4eb6-9d6a-45d04dc5bb99`,
`188d427b-592b-4156-9c87-bb4249a6d6ce`,
`1fae0f65-0977-4722-a72a-ba0646bb3481`,
`6f449e46-531e-4a12-a9f3-7ca2c65d89ad`,
`0f6c8bbc-8c98-4c3e-9536-23e861d5eaaa`,
`98966854-cf0d-4720-8b2d-709c011536ea`,
`5bcc6465-5217-471d-888a-008480494a58`,
`678bbe24-1cbc-403e-9885-7787d572b0ab`,
`8534c160-bceb-4789-bdcc-a57dd162253d`,
`45b5d5d2-27d9-4d39-b06f-220e3fe7bac8`,
`aaa1c410-53c9-456c-a85c-a0c98eac0f39`,
`49314fbd-1eb0-45d3-9246-c222f6e751a9`,
`d53e8104-0edb-41da-969d-4150cff8f62f`,
`9180a705-097d-4cc8-bcd9-41a7198bc042`,
`4e611e9f-46e3-410f-b470-cfad0ec39a52`,
`4d917246-4e65-4488-81c8-72f7b887e0d4`,
`3ee8667d-672d-40ad-8b5f-2544c2bd46b2`,
`1203dca8-fd26-4ebf-8d19-c3e3728a29e2`,
`cfcd82a2-ea2a-4a1d-81dc-a7c385b0cfd0`,
`8d3883df-1ce6-42ea-a010-5a3e8cc6effa`,
`8be36a85-dc62-4062-b3b3-da79ceb3f545`,
`5070a627-9c66-41d7-bde4-1c3a9604ae48`,
`4540e850-3300-4b15-894e-8a0175e4c4e8`,
`8d118714-33c8-4c0e-b5bf-0c4cf8234621`,
`017728eb-ccde-4cc2-92b0-86c485491c87`,
`404df630-3ab0-4da9-ac8b-2b868a237213`,
`d34e3de2-b594-4aaf-871a-daf0ec7980fe`,
`a0bfc1d1-0fd7-4134-99ed-f631057226b5` (initial evidence session),
`d72eb1e1-d227-4723-a702-aa110fc48db5` (orientation-compliant remediation session).
