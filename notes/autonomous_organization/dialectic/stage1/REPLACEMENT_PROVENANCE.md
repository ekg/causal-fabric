# Stage 1 Replacement Provenance

*Replacement session provenance record, authored 2026-12-31 by fresh
orientation-compliant research-worker session
`bc83af7e-6450-42a5-80a9-e9243bbc0976` (session log id
`01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 2026-12-31T21:08:58.670Z).
Governing vision: [`DIRECTION.md`](../../../../DIRECTION.md). No commit was
made; the working tree is left unstaged for the main thread.*

## 1. Replacement scope and baseline

- **Clean baseline:** `main` at commit
  `5277dc49724a47829e241c8d9fd25a5c5d711412` (`5277dc49`), clean working tree
  before this session's first write (`git status --porcelain` empty at
  2026-12-31T21:09:22Z).
- **Historical source branch:** `ao-stage1-pre-replacement` at commit
  `8010ee860a3aac8ddc2b28ef43a333ba451c812c` (`8010ee86`), inspected read-only
  only after the mandatory reads and after replacement `orientation.md` was
  written. No branch ref, successor branch, root document, frozen prior tree,
  or baseline history was modified.
- **Files reissued fresh in the clean baseline worktree (29 files total):**
  - `experiments/autonomous_organization/dialectic/stage1/` (13 files:
    `AutonomousDialecticStage1.lean`, `adaptive_topology_organization.py`,
    `check_stage1.py`, `cross_family.py`, `data/raw.json`,
    `data/results.json`, `generational_organization.py`, `manifest.json`,
    `resource_condensation.py`, `run_all.py`, `test_stage1_contract.py`,
    `verifier.py`, `visualize.py`);
  - `notes/autonomous_organization/dialectic/stage1/` (15 files:
    `ASSUMPTIONS.md`, `STATUS.md`, `claims.tsv`, `discoveries.md`,
    `dispositions.md`, `evidence_record.md`, `ORIENTATION_EVIDENCE.md`,
    `orientation.md`, `REPLACEMENT_PROVENANCE.md`, `report.md`,
    `theorem_map.tsv`, and `visualizations/{family_comparison.svg,
    generational_growth.svg, metadata.json, rule_scale_boundaries.svg}`);
  - `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
    (condensed 741-word discovery note).
- **Scientific preservation:** the verified Stage-1 code, data, Lean file,
  visualizations, claims rows, theorem map, and condensed discovery note are
  carried byte-identically from the historical branch and revalidated by this
  replacement session. The five Lean theorems, adaptive per-goal profiles
  (`16/10/6`), six endpoint-action mappings, six-event counts
  (`160/125/35/5`), encoding equivalence, recovery boundaries, and fixed
  schedule `{n-2,n-1}` are preserved. No scientific result was changed.
- **Documentation changes relative to the historical branch:** replacement
  `orientation.md` (authored fresh before any branch inspection/copy); fresh
  `REPLACEMENT_PROVENANCE.md` and `ORIENTATION_EVIDENCE.md`; replacement
  provenance headers/timestamp and final-validation synchronization in
  `ASSUMPTIONS.md`, `STATUS.md`, `discoveries.md`, `dispositions.md`,
  `evidence_record.md`, and `report.md`; refreshed `manifest.json`.

## 2. Mandatory reads BEFORE first prior-branch inspection

All four mandatory documents were read in full before any prior-branch
inspection, prior-stage note, auditor note, checklist, or retained Stage-1
artifact was read.

| Step | Command / tool | UTC timestamp (2026-12-31) | Evidence |
|---|---|---|---|
| Read start / sizes | `cd /home/erikg/causal-fabric && echo "MANDATORY_READ_START_UTC=$(date -u '+%Y-%m-%dT%H:%M:%SZ')" && wc -lc AGENTS.md DIRECTION.md AUTONOMOUS_ORGANIZATION_AGENDA.md manuscript_necessary_fabric.md` | call/result 21:09:08.741Z/21:09:08.785Z; marker `21:09:08Z` | `AGENTS.md` 29 lines/3436 bytes; `DIRECTION.md` 90/19324; `AUTONOMOUS_ORGANIZATION_AGENDA.md` 88/5014; `manuscript_necessary_fabric.md` 412/22591 |
| `AGENTS.md` full read | `read` tool | result 21:09:10.661Z | full file returned (first heading through final sentence) |
| `DIRECTION.md` full read | `read` tool | result 21:09:11.416Z | full file returned |
| `AUTONOMOUS_ORGANIZATION_AGENDA.md` full read | `read` tool | result 21:09:12.389Z | full file returned |
| `manuscript_necessary_fabric.md` full read | `read` tool | result 21:09:13.070Z | full file returned (412 lines; under read limits) |
| Read-end / hashes / baseline metadata | `cd /home/erikg/causal-fabric && echo "MANDATORY_READ_END_UTC=$(date -u '+%Y-%m-%dT%H:%M:%SZ')" && sha256sum AGENTS.md DIRECTION.md AUTONOMOUS_ORGANIZATION_AGENDA.md manuscript_necessary_fabric.md && echo "BASELINE_HEAD=$(git rev-parse HEAD)" && git status --porcelain` | call/result 21:09:22.023Z/21:09:22.092Z; marker `21:09:22Z` | `AGENTS.md` `8569c5da80b145d7ef3df642f7c988c70d266bf22e8ef51153f4c64d853be5ca`; `DIRECTION.md` `7f096e188e5928cf39502dddbe5a4b7951fb5fd8f313486453d14522a1b7be98`; `AUTONOMOUS_ORGANIZATION_AGENDA.md` `939974648a5482ee44463e7046aa9f56508b9e6759f71cac9b06fe2c08ecb1da`; `manuscript_necessary_fabric.md` `c2507d0717df79fe08c30f79b2906f5761fe37707fe51834834f6cb899055816`; HEAD `5277dc49724a47829e241c8d9fd25a5c5d711412`; clean status |

Primary session evidence is the JSONL log at
`/home/erikg/.pi/agent/sessions/--home-erikg-causal-fabric--/2026-12-22T10-03-24-601Z_01a29d34-ac37-75b1-8436-244bec2b9ca0/bc83af7e-6450-42a5-80a9-e9243bbc0976/run-0/session.jsonl`.
`AGENTS.md` was also delivered in system project context at session start
21:09:00.343Z; it was additionally read in full via the `read` tool at
21:09:10.661Z. No external literature search was required for this internal
replacement provenance; retained prior-art citations are historical context
only and no novelty claim is made.

## 3. Exact orientation write timestamp BEFORE branch inspection and copying

- **Orientation write-start timestamp command:** call 21:09:25.402Z, result
  21:09:25.431Z (`ORIENTATION_WRITE_START_UTC=2026-12-31T21:09:25Z`).
- **`orientation.md` write tool call:** 21:09:49.195Z; write success result
  21:09:49.201Z; filesystem mtime **2026-12-31T21:09:49.199473129+00:00**.
  Initial sha256 `0f39929d8fb433bc7597bbf18844a4ed7ab974d9cb8343e9903de3893fa30dab`.
- **First historical-branch inspection:** bash call 21:09:50.254Z, result
  21:09:50.331Z (`git rev-parse ao-stage1-pre-replacement` and
  `git ls-tree -r --name-only ao-stage1-pre-replacement`), strictly after the
  orientation file was written (21:09:49.199Z) and after all four mandatory
  reads (21:09:13.070Z; recorded read-end 21:09:22Z).
- **First retained-artifact copy:** bash call 21:11:53.603Z, result
  21:11:53.695Z; markers `COPY_RETAINED_ARTIFACTS_START_UTC=2026-12-31T21:11:53Z`
  and `COPY_RETAINED_ARTIFACTS_END_UTC=2026-12-31T21:11:53Z`, strictly after
  orientation write.
- **Later refinement:** after the initial oriented write and copy, the status
  paragraph of `orientation.md` was refined (2026-12-31T21:26Z window) to record
  the exact mtime, session identifiers, first-branch-inspection time and copy
  time; no scientific or Stage-1 artifact was copied before the initial
  21:09:49.199Z write. Current replacement `orientation.md` sha256:
  `b34f4aa6941a97c539d6b7dc3c4d3573b2e93e37532c498da6fa44a21805fdc9`.
- `orientation.md` cites `DIRECTION.md`, contains the required five numbered
  points (1–5), explicitly opens this replacement stage, states it supersedes
  the historical pre-replacement branch for submission, states historical
  orientation exceptions are not retroactively cured, and states the old branch
  is not relied upon.

## 4. Sessions/agents involved in the submitted replacement

| Session / agent | Role in submitted replacement | Files / actions |
|---|---|---|
| Fresh research-worker session `bc83af7e-6450-42a5-80a9-e9243bbc0976` (log session id `01a2cdef-40ad-70aa-bcc9-edfa08cf1f98`, started 2026-12-31T21:08:58.670Z) | **Only author/contributor of submitted replacement files** | Mandatory reads, replacement `orientation.md`, fresh provenance/evidence records, reissue of all permitted files, provenance headers/final-validation sync, manifest recomputation, final gate runs |
| Main thread / parent session `01a29d34-ac37-75b1-8436-244bec2b9ca0` | **Git coordination only** | Baseline reset to `5277dc49`, delegation, staging/commit ownership; authored no submitted replacement file |

No other session, subagent, auditor, or agent contributed to the submitted
replacement. The historical branch sessions recorded in the archived
`ORIENTATION_EVIDENCE.md` on branch `ao-stage1-pre-replacement` are **not**
part of the submitted replacement roster.

## 5. Historical branch supersession and noncompliance honesty

- **All historical branch session contributions are explicitly
  non-relied-upon and superseded for submission.** They are not relied upon for
  orientation compliance, provenance, contributor compliance, or gate
  validation. Their previously verified scientific code/data/notes are carried
  as archival scientific content, freshly reissued in the clean worktree and
  independently revalidated by this replacement session.
- **No retained noncompliant contributor.** Every submitted file was freshly
  written or reissued by this fresh oriented replacement session. Retained
  branch notes carry a leading replacement-session provenance header marking
  their historical provenance/gate text as archival only; `claims.tsv` is
  reissued byte-identically with its historical provenance suffixes treated as
  archival only. No historical noncompliant/ordering/partial-read contributor is
  retained as a submitted contributor.
- **Historical orientation exceptions remain historical and are not
  retroactively cured.** The archived branch records historical orientation
  exceptions (including initial-pass timing and remediation history). Those
  exceptions exist only in that archived branch and are not part of the
  submitted replacement; this replacement does not claim they were cured, does
  not claim operator acceptance, and relies on its own orientation record
  written after the mandatory full reads.
- **No commit; no ref or frozen/root file changes.** No operator acceptance is
  claimed. Branch refs, successor branches, root docs, and frozen prior trees
  are untouched.

## 6. Manifest recomputation and final validation

- **Manifest:** `experiments/autonomous_organization/dialectic/stage1/manifest.json`
  recomputed with the historical branch schema over the same **30 required
  files** listed by the branch manifest/checker: 4 root docs (`AGENTS.md`,
  `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
  `manuscript_necessary_fabric.md`), the exact discovery note, 12
  experiment/code/data/Lean files (excluding `manifest.json` itself), and 13
  notes docs/visualizations. Current hashes are recorded for all 30.
  - `baseline`: `5277dc49`
  - `run_id`: `d-20261231T092855-86b69918`
  - `stage`: `autonomous_organization_dialectic_stage1`
  - `claim_count`: `11` (from current `claims.tsv`)
  - `claim_sha256`:
    `9e3b2b371a3f4302c423be609a796b42582ccce9db71f8cd8f608bffa6d20160`
  - five Lean theorem names in order: `first_writer_necessity`,
    `autonomous_accumulation_lower_bound`,
    `combined_structure_growth_lower_bound`, `condensation_priming_lower_bound`,
    `adaptive_topology_spanning_lower_bound`
  - `verifier_tamper_floor`: `{"total": 1252, "categories": 16}`
  - **manifest file sha256:**
    `a9ad2bda043a2f4b8db8c02bd64bc0ed149138a93f33493eb9b97835b22d97bf`
- **Supplementary provenance records:** `REPLACEMENT_PROVENANCE.md` and
  `ORIENTATION_EVIDENCE.md` are replacement governance records under the
  allowed notes prefix; they are intentionally outside the 30-file scientific
  manifest (matching the branch schema/list) and are reissued by this session.
- **Final gate observations (this replacement session, after manifest
  refresh):**
  - `python3 experiments/autonomous_organization/dialectic/stage1/verifier.py
    --json` from repo root: rc0, status PASS, **30 checks**, **0 errors**,
    **1252 tamper probes**, **16 categories**, 0 tamper failures
    (21:13:35Z–21:17:18Z; final checker rerun also PASS).
  - `python3 -m pytest -q
    experiments/autonomous_organization/dialectic/stage1/test_stage1_contract.py`
    from repo root: **11 passed in 422.68s** (0:07:02), rc0
    (21:17:23Z–21:24:26Z; final checker rerun also 11 passed).
  - `python3 experiments/autonomous_organization/dialectic/stage1/visualize.py
    --check --json`: rc0, `ok=true`, `checked_svg_count=3`, `errors=[]`, raw sha
    `152adab0...`, metadata sha `58f5ba3f...`, semantics sha `361c74f1...`
    (21:24:33Z; final checker rerun also ok).
  - `python3 experiments/autonomous_organization/dialectic/stage1/check_stage1.py
    --json` from repository root **AND** cwd `/tmp`: overall **PASS**,
    `errors=[]`, all eight checker gates pass; verifier PASS 30/0/1252/16/0;
    pytest 11 passed; visualizations ok=true/3 SVGs; Lean compile rc0, axiom
    probe rc0, all five theorems and witnesses on allowed axioms only
    (`first_writer_necessity`: `[propext, Quot.sound]`; other four:
    `[propext, Classical.choice, Quot.sound]`; forbidden tokens `[]`); strict
    preservation baseline `5277dc49` verified with only AO dialectic prefixes
    (`experiments/autonomous_organization/dialectic/`,
    `notes/autonomous_organization/dialectic/`) and exact discovery note
    `.pi/dialectic/runs/d-20261231T092855-86b69918/discoveries/stage-1.md`
    allowed (no successor paths).
- **Allowlist/preservation:** `check_stage1.py` allows only the two AO dialectic
  prefixes plus the exact discovery note; root/frozen tracked files remain
  byte-identical to baseline `5277dc49`; no successor paths are permitted or
  changed. `git diff --cached --name-only` is empty (no staged files); no commit
  was made.
- **Residual risks/qualifications:** finite deterministic exact worlds only;
  no universal necessity, universal repair, schedule-independent organization,
  or physical/quantum/gravity/agency/selection claim; general
  stochastic/continuous/infinite/asymptotic theory remains open/unclaimed. The
  baseline checkout gitignores `.pi/`, so the exact discovery note is present on
  disk and hash-validated but ignored by ordinary `git status`; the main thread
  must force-add it if committing. The fresh provenance/evidence records are
  outside the 30-file manifest by branch schema; their own hashes are reported
  in the final acceptance report. Historical branch orientation exceptions
  remain archived and are not claimed cured.
