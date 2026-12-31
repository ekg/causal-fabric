# Stage 1 Replacement Orientation Evidence

*Replacement session evidence record, authored 2026-12-31 by fresh
orientation-compliant research-worker session
`bc83af7e-6450-42a5-80a9-e9243bbc0976` (log session id
`01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 2026-12-31T21:08:58.670Z; log
`/home/erikg/.pi/agent/sessions/--home-erikg-causal-fabric--/2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0/bc83af7e-6450-42a5-80a9-e9243bbc0976/run-0/session.jsonl`).
Governing vision: [`DIRECTION.md`](../../../../DIRECTION.md). No commit was
made; no operator acceptance is claimed.*

## 1. Compliance conclusion

This fresh session is the **only** contributor to the submitted replacement
Stage 1. It read all four mandatory documents in full **before** inspecting the
historical branch or any prior-stage note/artifact (mandatory reads completed
by 2026-12-31T21:09:13.070Z, with the read-end/hash/status command completing
21:09:22.092Z), wrote replacement `orientation.md` at
**2026-12-31T21:09:49.199473129Z** (write success 21:09:49.201Z), and only then
performed the first historical-branch inspection (21:09:50.254Z) and the first
retained-artifact copy (21:11:53.603Z). `check_stage1.py` and the baseline
diff/status verify that only the AO dialectic prefixes and the exact discovery
note are new/changed. Historical branch contributions and orientation
exceptions are archived only, non-relied-upon, and superseded; no historical
exception is claimed retroactively cured.

## 2. Mandatory full-read timeline and commands

All timestamps are UTC on 2026-12-31; session-log timestamps are from the
read-only JSONL log cited above.

| Event | Tool / exact command (abbreviated where long) | Timestamp | Result |
|---|---|---|---|
| Session start | session record | 21:08:58.670Z | cwd `/home/erikg/causal-fabric`, baseline `5277dc49` |
| Read start and sizes | `cd /home/erikg/causal-fabric && echo "MANDATORY_READ_START_UTC=$(date -u '+%Y-%m-%dT%H:%M:%SZ')" && wc -lc AGENTS.md DIRECTION.md AUTONOMOUS_ORGANIZATION_AGENDA.md manuscript_necessary_fabric.md` | call 21:09:08.741Z; result 21:09:08.785Z; marker `21:09:08Z` | `AGENTS.md` 29 lines/3436 bytes; `DIRECTION.md` 90/19324; `AUTONOMOUS_ORGANIZATION_AGENDA.md` 88/5014; `manuscript_necessary_fabric.md` 412/22591 |
| `AGENTS.md` full read | `read` tool (full file returned) | call 21:09:10.651Z; result 21:09:10.661Z | full text; also present in system project context at 21:09:00.343Z |
| `DIRECTION.md` full read | `read` tool (full file returned) | call 21:09:11.407Z; result 21:09:11.416Z | full text |
| `AUTONOMOUS_ORGANIZATION_AGENDA.md` full read | `read` tool (full file returned) | call 21:09:12.383Z; result 21:09:12.389Z | full text |
| `manuscript_necessary_fabric.md` full read | `read` tool (full file returned) | call 21:09:13.060Z; result 21:09:13.070Z | full text (412 lines; below truncation limits) |
| Read-end / hashes / baseline check | `echo "MANDATORY_READ_END_UTC=..." && sha256sum AGENTS.md DIRECTION.md AUTONOMOUS_ORGANIZATION_AGENDA.md manuscript_necessary_fabric.md && echo "BASELINE_HEAD=$(git rev-parse HEAD)" && git status --porcelain` | call 21:09:22.023Z; result 21:09:22.092Z; marker `21:09:22Z` | hashes below; HEAD `5277dc49724a47829e241c8d9fd25a5c5d711412`; status empty |

Mandatory-document hashes at read completion:

- `AGENTS.md`: `8569c5da80b145d7ef3df642f7c988c70d266bf22e8ef51153f4c64d853be5ca`
- `DIRECTION.md`: `7f096e188e5928cf39502dddbe5a4b7951fb5fd8f313486453d14522a1b7be98`
- `AUTONOMOUS_ORGANIZATION_AGENDA.md`: `939974648a5482ee44463e7046aa9f56508b9e6759f71cac9b06fe2c08ecb1da`
- `manuscript_necessary_fabric.md`: `c2507d0717df79fe08c30f79b2906f5761fe37707fe51834834f6cb899055816`

No prior-stage note, auditor note, checklist, branch content, or git history
content was read before the four full reads completed. The only operations
between session start and read completion were the size/read commands above;
the 21:09:22Z command inspected only baseline HEAD/status metadata and hashes
of the four mandatory docs.

## 3. Orientation-record timing before branch inspection and copying

| Event | Tool / exact command | Timestamp | Evidence |
|---|---|---|---|
| Orientation write-start marker | `echo "ORIENTATION_WRITE_START_UTC=$(date -u '+%Y-%m-%dT%H:%M:%SZ')"` | call 21:09:25.402Z; result 21:09:25.431Z; marker `21:09:25Z` | before any branch inspection/copy |
| Write replacement `orientation.md` | `write` tool to `notes/autonomous_organization/dialectic/stage1/orientation.md` | call 21:09:49.195Z; success 21:09:49.201Z; mtime **21:09:49.199473129+00:00** | initial sha256 `0f39929d8fb433bc7597bbf18844a4ed7ab974d9cb8343e9903de3893fa30dab`; five numbered points; cites `DIRECTION.md` |
| First historical-branch inspection | `git rev-parse ao-stage1-pre-replacement` and `git ls-tree -r --name-only ao-stage1-pre-replacement` | call 21:09:50.254Z; result 21:09:50.331Z | strictly after orientation write; branch commit `8010ee860a3aac8ddc2b28ef43a333ba451c812c` |
| Focused branch listing | `git ls-tree -r --name-only ao-stage1-pre-replacement \| grep -E '^(experiments/...\|notes/...\|\.pi/...)'` | call 21:09:52.300Z; result 21:09:52.358Z | identified exact 28 historical files in permitted paths + discovery note |
| First retained-artifact copy | `mkdir -p ... && cp -a /tmp/ao_old/...` (git archive extracted to `/tmp/ao_old` first) | call 21:11:53.603Z; result 21:11:53.695Z; markers `COPY_RETAINED_ARTIFACTS_START_UTC=2026-12-31T21:11:53Z`, `..._END_UTC=2026-12-31T21:11:53Z` | strictly after orientation write; 26 retained branch files copied from `/tmp/ao_old` (13 experiments + 12 retained notes/visualizations + discovery note); old branch `orientation.md`/`ORIENTATION_EVIDENCE.md` superseded by fresh replacement records (29 submitted files total) |
| Orientation status refinement | `edit` to status paragraph adding exact mtime/session/timeline | 21:26Z window | initial orientation file already existed before branch inspection/copy; current replacement `orientation.md` sha256 `b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9` |

The replacement orientation record is at
`notes/autonomous_organization/dialectic/stage1/orientation.md`. It explicitly
cites `DIRECTION.md`, has the required five numbered points (conceptual
question; alternatives/assumptions; advance/boundary/failure; avoiding
count/checklist progress; unresolved/redirection), opens this replacement stage,
states that the replacement supersedes the historical pre-replacement branch
for submission, and states that historical orientation exceptions are not
retroactively cured and the old branch is not relied upon.

## 4. Sessions/agents in the submitted replacement

| Session / agent | Role | Submitted-file authorship |
|---|---|---|
| Fresh research-worker session `bc83af7e-6450-42a5-80a9-e9243bbc0976` (log id `01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, start 21:08:58.670Z) | Sole oriented replacement builder | Authored/reissued all 29 submitted files: replacement `orientation.md`, `REPLACEMENT_PROVENANCE.md`, this `ORIENTATION_EVIDENCE.md`, provenance headers/final-validation sync in six retained notes, refreshed `manifest.json`, and fresh copies of all permitted code/data/Lean/visualization/note/discovery files |
| Main thread / parent `01a29d34-ac37-75b1-8436-244bec2b9ca0` | Git coordination only | Baseline reset to `5277dc49`, delegation, staging/commit ownership; authored no submitted file |

No other session, subagent, auditor, or agent contributed to the submitted
replacement. No external literature was required for this internal orientation
evidence record; no novelty claim is made.

## 5. Historical branch supersession and orientation-exception honesty

- **Historical branch:** `ao-stage1-pre-replacement` commit
  `8010ee860a3aac8ddc2b28ef43a333ba451c812c`. All session contributions
  recorded in that branch's archived notes/evidence—including its historical
  remediation/audit sessions—are **non-relied-upon and superseded for
  submission**. They are not relied upon for orientation compliance,
  provenance, contributor compliance, or gate validation.
- **No retained noncompliant contributor.** Every submitted file is freshly
  written or reissued by this fresh session. Retained note files carry the
  replacement provenance header clearly marking historical provenance/gate
  text as archival only and not relied upon. `claims.tsv` is reissued
  byte-identically with its historical provenance suffixes marked archival
  only. The submitted replacement therefore retains no noncompliant
  contributor.
- **Historical orientation exceptions exist only in the archived branch and
  are not retroactively cured.** The historical branch's own
  `ORIENTATION_EVIDENCE.md` records historical initial-pass orientation timing
  and prior remediation history, including that earlier orientation exceptions
  were acknowledged rather than cured. Those exceptions are archival facts of
  that branch, not of the submitted replacement; this replacement does not
  claim they are cured and does not claim operator acceptance. The replacement
  stage relies on its own `orientation.md` written after the mandatory full
  reads at 21:09:49.199Z, before first branch inspection/copy.
- **Preservation/allowlist:** the strict `check_stage1.py` allowlist permits
  only `experiments/autonomous_organization/dialectic/`,
  `notes/autonomous_organization/dialectic/`, and the exact discovery note
  `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`.
  No successor paths, root docs, frozen prior trees, or branch refs are
  touched. No commit was made and no files are staged.

## 6. Replacement manifest, artifacts, and validation

- **Reissued files:** all 26 retained permitted files from the historical branch
  (13 experiments + 12 retained notes/visualizations + exact discovery note),
  plus fresh replacement `orientation.md`, `REPLACEMENT_PROVENANCE.md`, and
  this `ORIENTATION_EVIDENCE.md` (29 submitted files total), under only the two
  AO dialectic prefixes and the exact discovery note; no other paths changed.
  Detailed file list and supersession notes are in `REPLACEMENT_PROVENANCE.md`.
- **Manifest:** `manifest.json` recomputed over the same **30 required files**
  from the branch checker/manifest list with current hashes; `claim_count=11`;
  `claim_sha256`
  `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`; five
  Lean theorems in order (`first_writer_necessity`,
  `autonomous_accumulation_lower_bound`,
  `combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`,
  `adaptive_topology_spanning_lower_bound`); tamper floor `1252` probes / `16`
  categories; **manifest sha256**
  `a9ad2bda043a2f4b8db8c02bd64bc0ed149138a93f33493eb9b97835b22d97bf`.
  `REPLACEMENT_PROVENANCE.md` and this evidence record are supplementary
  allowed-prefix governance records outside the 30-file scientific manifest
  (matching branch schema); their hashes are reported in the final acceptance
  report.
- **Standalone replacement gate observations:**
  - `python3 experiments/autonomous_organization/dialectic/stage1/verifier.py
    --json` (repo root): rc0, status PASS, **30 checks**, **0 errors**,
    **1252 tamper probes**, **16 categories**, 0 tamper failures
    (21:13:35Z–21:17:18Z).
  - `python3 -m pytest -q
    experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`
    (repo root): **11 passed in 422.68s** (0:07:02), rc0
    (21:17:23Z–21:24:26Z).
  - `python3 experiments/autonomous_organization/dialectic/stage1/visualize.py
    --check --json`: rc0, `ok=true`, `checked_svg_count=3`, `errors=[]`, raw
    sha `152adab0...`, metadata sha `58f5ba3f...`, semantics sha `361c74f1...`
    (21:24:33Z).
- **Final checker validation after manifest refresh:**
  `python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py
  --json` from repository root **and** cwd `/tmp`: overall **PASS**,
  `errors=[]`, all eight checker gates pass; verifier PASS 30 checks/0
  errors/1252 probes/16 categories/0 failures; pytest rc0/11 passed;
  visualizations ok=true/3 SVGs; Lean compile rc0, axiom probe rc0, all five
  theorems and witnesses on allowed axioms only
  (`first_writer_necessity`: `[propext, Quot.sound]`; other four: `[propext,
  Classical.choice, Quot.sound]`; forbidden tokens `[]`); strict preservation
  baseline `5277dc49` verified; `git diff --cached --name-only` empty (no staged
  files).
- **Residual risks:** the scientific scope limits recorded in `STATUS.md` and
  `report.md` remain (finite deterministic exact worlds; no universal
  necessity/repair/schedule-independence/physical claim; open
  stochastic/infinite/asymptotic and lift questions); historical branch
  orientation exceptions remain archived and uncured; the exact `.pi`
  discovery note is gitignored in the baseline checkout and present/hash-validated
  on disk (main thread must force-add it if committing).
