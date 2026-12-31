# Verification — Spontaneous Organization Round 1

Date: 2026-12-31. Independent unblinded verification worker. Baseline for
preservation: `5277dc49`. No lane code/data/notes or AO Stage-1 files were
edited by that worker; no commit was made. Caches: all commands used
`PYTHONDONTWRITEBYTECODE=1` and `pytest -p no:cacheprovider`; any reproduction
runs were done in `/tmp` copies. No new caches were created under the repository.

*Correction-sync addendum (later worker, 2026-12-31): Lane G was re-verified
with its corrected results (verifier PASS 26 tamper probes; pytest 14 passed;
`run_all.py` deterministic results/SVG hashes). The earlier table values for G
(11 passed; 16 tamper probes) are retained in the correction-sync section as
prior results. Other lanes' tests and the Lean core were not rerun in this
sync; the prior 85-test total and Lean rc 0 remain prior verification results,
not a new combined total.*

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
| G | `python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/g_information/test_g_info.py` | `14 passed in 4.57s` (correction-sync re-run; prior run `11 passed in 2.38s`) |
| G | `python3 experiments/spontaneous_organization/lanes/g_information/verifier.py` | `independent validation PASS (26 tamper probes, 26 caught, missed=[])` (correction-sync re-run; prior `16 tamper probes, 16 caught`) |

Prior verification total: **85 pytest passed, 0 failed** (with G at 11 tests/
16 tamper probes; see correction-sync section for G-only re-run). Manifest
hash sweep from the prior verification: B 12/12, C 15/15, D 26/26, E 16 source
+ 2 data hashes match disk. No new combined pytest total is claimed; only G
was rerun in this correction sync.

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
- Current correction-sync working tree has pre-existing modifications by other
  workers in `experiments/spontaneous_organization/lanes/g_information/`
  (lane code/data/README/SVG/tests/verifier) and in
  `notes/spontaneous_organization/hierarchy/*` and
  `notes/spontaneous_organization/programs/G_information_team1.md`; this
  correction sync did not edit them. It edited only the eight permitted notes
  files: `SYNTHESIS_ROUND1.md`, `ADVERSARIAL_REVIEW_ROUND1.md`, `STATUS.md`,
  `claims.tsv`, `evidence_record.md`, `discoveries.md`, `dispositions.md`,
  `VERIFICATION_ROUND1.md`; `theorem_map.tsv` and `next_cycle/*` untouched.
- `git diff --cached --name-only` is empty (no staged files; no commit).

## Correction-sync re-verification (G lane)

Executed read-only with respect to lane files (`PYTHONDONTWRITEBYTECODE=1`; no
cache files created under the repository):

- `python3 experiments/spontaneous_organization/lanes/g_information/verifier.py`
  → `independent validation PASS (26 tamper probes, 26 caught, missed=[])`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider experiments/spontaneous_organization/lanes/g_information/test_g_info.py`
  → `14 passed in 4.57s`.
- `run_all.py` determinism: invoked twice with `OUT`/`SVG` redirected to
  `/tmp/g_det1` and `/tmp/g_det2` (read-only w.r.t. repo). Both runs produced
  results SHA-256
  `b0b2ec5b9e6ff1be77b5fe3a8b6aa3a9d31f7d44378be1737c6bce98999be04e` and SVG
  SHA-256
  `8b79e354d9f49d277be33e4b1676c8fca93250b7ed8cd0ead8c5446e9582643a`,
  byte-identical to the committed `data/results.json` and
  `visualizations/lane_g_map.svg` (G worker reported the same hashes).
- G lane `data/results.json` was also hashed directly before the rerun:
  `b0b2ec5b9e6ff1be77b5fe3a8b6aa3a9d31f7d44378be1737c6bce98999be04e`.
- Prior `VERIFICATION_ROUND1` results for A/B/C/D/E/F and the Lean core remain
  prior results from the earlier verification and were not rerun here; the
  prior 85 pytest total (G then 11) and Lean rc0 are not recomputed or
  restated as a new total.

## Missing artifacts / caveats

- **A, F, G incomplete.** Each lacks `prereg.json`, `manifest.json`,
  `claims.tsv`, `dispositions.md`, `evidence_record.md` (checked again for G
  in this correction sync: all five still absent). F was actively mutating
  during verification (`results.json` 17:50, `run_all.py` 17:49); its
  tests/checker were rerun afterward. A last wrote 17:29, G 17:24 (prior
  observation; G lane files were updated by G workers before this sync).
- **D manifest** includes 4 `.pytest_cache` entries; cleaning those caches
  before commit would invalidate manifest hash checks. Pre-existing D
  `__pycache__`/`.pytest_cache` were left untouched.
- B's `scheduler_info.py` resolves `ROOT = parents[4]`; shallow `/tmp` copies
  fail, so reproduction used a matching-depth copy (rc 0, byte-identical).

## Honest assessment

Available tests and checkers are green and preservation passes cleanly within
the scope above. However, Round 1 is not fully complete: A, F and G still lack
required protocol artifacts, and F changed during the prior check. The
correction sync re-verified G only (verifier 26/26 tamper probes, pytest 14
passed, deterministic run_all hashes). Counts here are verification scaffolding
only; this was an unblinded execution check, not a conceptual or claim-level
scientific audit.
