# Verification — Spontaneous Organization Round 1

Date: 2026-12-31. Independent unblinded verification worker. Baseline for
preservation: `5277dc49`. No lane code/data/notes or AO Stage-1 files were
edited by that worker; no commit was made. Caches: all commands used
`PYTHONDONTWRITEBYTECODE=1` and `pytest -p no:cacheprovider`; any reproduction
runs were done in `/tmp` copies. No new caches were created under the repository.

*Seventh-auditor addendum (later worker, 2026-12-31): original agent read
compliance was not documented and is NOT relied upon; this sync worker read
`AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` in full before reading any prior notes. Lane
G was re-verified with its corrected results (verifier PASS 29 tamper probes;
pytest 15 passed; `run_all.py` deterministic results SHA
`82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`, SVG SHA
`8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`). Prior G
run (11 tests/16 tamper probes) is historical. Other lanes'
tests and the Lean core were not rerun in this sync; the prior 85-test total
and Lean rc 0 remain prior verification results, not a new combined total.*

## Lane tests and checkers (all rc 0)

| Lane | Command | Result |
|---|---|---|
| A | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/a_homogeneous/tests/test_a_homogeneous.py` | `11 passed in 0.65s` |
| B | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/b_scheduling/test_scheduler_info.py` | `16 passed in 2.88s` |
| B | `run_prototype.py` in depth-matched `/tmp` copy | outputs byte-identical to lane data (`results.json` sha `d0d01482…`, `fairness_walks.json` sha `5cf579ee…`) |
| C | `PYTHONPATH=experiments/spontaneous_organization/lanes/c_self_maintenance:experiments/autonomous_organization python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/c_self_maintenance/test_c_lane.py` | `9 passed in 34.12s` |
| C | `python3 …/c_self_maintenance/visualize.py --check` | `metadata check PASS`, raw/SVG hashes match |
| D | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/d_geometry/test_dgeom_contract.py` | `11 passed in 0.36s` |
| D | `verify_study.py` in `/tmp` copy | `13` checks, `0` failed, tamper `8/8`, `passed: True` |
| D | `python3 …/d_geometry/visualize_profiles.py --check` | `{"ok": true, "checked": 3, "errors": []}` |
| E | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/e_cumulative/test_e_cumulative.py` | `16 passed in 7.59s` |
| E | `python3 …/e_cumulative/verify_e_cumulative.py` | `"verifier": "PASS"` (10 checks) |
| E | `python3 …/e_cumulative/visualize.py --check` | `{"check": "PASS", "figures": 2}` |
| F | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/f_statistical/test_f_statistical.py` | `11 passed` (2.59s rerun after 17:50 results refresh; first run 2.72s) |
| F | `python3 …/f_statistical/check_f_statistical.py` | `ok=true`, `49/49` checks, tamper `15/15` rejected |
| G | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/g_information/test_g_info.py` | `15 passed in 4.58s` (seventh-auditor re-run; prior `11 passed`) |
| G | `python3 experiments/spontaneous_organization/lanes/g_information/verifier.py` | `independent validation PASS (29 tamper probes, 29 caught, missed=[])` (seventh-auditor re-run; prior `16` tamper probes) |

Prior verification total: **85 pytest passed, 0 failed** (with G at 11 tests/
16 tamper probes; see seventh-auditor section for G-only re-run). Manifest
hash sweep from the prior verification: B 12/12, C 15/15, D 26/26, E 16 source
+ 2 data hashes match disk. No new combined pytest total is claimed; only G
was rerun in this seventh-auditor sync.

## Lean

From `proofs/lean_mathlib`: `lake env lean
../../experiments/spontaneous_organization/lean/SpontaneousOrganization.lean`
→ rc 0. Seven `#print axioms` checks report only `[propext, Quot.sound]` or
`[propext, Classical.choice, Quot.sound]`; no `sorry`/`admit`/`native_decide`/
`unsafe`/custom axiom tokens (word-bounded search).

## Preservation

- At the prior verification time, `git diff --name-only 5277dc49`: 27 paths,
  all under AO Stage-1 dialectic prefixes, the exact
  `.pi/.../discoveries/stage-1.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, or
  the successor `experiments/spontaneous_organization/` /
  `notes/spontaneous_organization/` prefixes.
- Prior check: `check_stage1._preservation_errors(git diff --name-only 5277dc49,
  git status --porcelain=v1 --untracked-files=all)` → `[]`; all 5,585
  baseline-tracked files outside the allowlist were then byte-identical; root
  `notes/autonomous_organization/claims.tsv` (sha `669718a44826…`),
  `ASSUMPTIONS.md`, and `dispositions.md` unchanged.
- Current seventh-auditor working tree has pre-existing modifications by
  other workers in `experiments/spontaneous_organization/lanes/g_information/`
  (lane code/data/README/SVG/tests/verifier) and in
  `notes/spontaneous_organization/hierarchy/*` and
  `notes/spontaneous_organization/programs/G_information_team1.md`; this sync
  did not edit them. It edited only the nine permitted notes files:
  `SYNTHESIS_ROUND1.md`, `ADVERSARIAL_REVIEW_ROUND1.md`, `STATUS.md`,
  `claims.tsv`, `evidence_record.md`, `discoveries.md`, `dispositions.md`,
  `VERIFICATION_ROUND1.md`, and `theorem_map.tsv`; `next_cycle/*` untouched.
- `git diff --cached --name-only` is empty (no staged files; no commit).

## Seventh-auditor re-verification (G lane)

Executed read-only with respect to lane files (`PYTHONDONTWRITEBYTECODE=1`; no
cache files created under the repository):

- `PYTHONDONTWRITEBYTECODE=1 python3 experiments/spontaneous_organization/lanes/g_information/verifier.py`
  → `independent validation PASS (29 tamper probes, 29 caught, missed=[])`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/g_information/test_g_info.py`
  → `15 passed in 4.58s`.
- `run_all.py` determinism: invoked twice with `OUT`/`SVG` redirected to
  `/tmp/g_check_1` and `/tmp/g_check_2` (read-only w.r.t. repo). Both runs
  produced results SHA-256
  `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5` and SVG
  SHA-256
  `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`,
  byte-identical to the committed `data/results.json` and
  `visualizations/lane_g_map.svg`.
- Direct `sha256sum` of committed `data/results.json` and
  `visualizations/lane_g_map.svg` gave the same two hashes.
- Prior G verification (11 tests/16 tamper probes) and the prior 85 pytest
  total and Lean rc0 are historical and were not rerun here; no new combined
  total is claimed.

## Missing artifacts / caveats

- **A, F, G incomplete.** Each lacks `prereg.json`, `manifest.json`,
  `claims.tsv`, `dispositions.md`, `evidence_record.md` (checked again for G
  in this seventh-auditor sync: all five still absent). F was actively
  mutating during the prior verification (`results.json` 17:50,
  `run_all.py` 17:49); its tests/checker were rerun afterward. A last wrote
  17:29, G 17:24 (prior observation; G lane files were updated by G workers
  before this sync).
- **D manifest** includes 4 `.pytest_cache` entries; cleaning those caches
  before commit would invalidate manifest hash checks. Pre-existing D
  `__pycache__`/`.pytest_cache` were left untouched.
- B's `scheduler_info.py` resolves `ROOT = parents[4]`; shallow `/tmp` copies
  fail, so reproduction used a matching-depth copy (rc 0, byte-identical).

## Honest assessment

Available tests and checkers are green and preservation passes cleanly within
the scope above. However, Round 1 is not fully complete: A, F and G still lack
required protocol artifacts, and F changed during the prior check. The
seventh-auditor sync re-verified G only (verifier 29/29 tamper probes, pytest
15 passed, deterministic run_all results/SVG hashes). Prior G (11 tests/16
tamper) and the prior 85-test total/Lean rc0 were not rerun. Counts here are
verification scaffolding only; this was an unblinded execution check, not a
conceptual or claim-level scientific audit.
