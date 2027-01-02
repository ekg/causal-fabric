# Wave-8 independent artifact verification

*Verification pass started 2027-01-02T06:39Z and completed 2027-01-02T06:46Z.
Verifier: independent `research-worker` subagent. Scope: read-only verification
of Wave-8 artifacts; the only file written is this note. No research source,
lab source, Lean source, manuscript, prior wave, or official `run_eval` file was
edited; no commit or staging was performed.*

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric
   possess for coherent, extended, *sustained generative* computation, and which
   structures are necessary versus supplied, recoverable, or
   representation-relative? This verification pass does not reopen the
   mathematical programme; it tests whether the Wave-8 lane artifacts that claim
   to address those questions are reproducible, correctly hashed, honestly
   scoped, and free of stale or overbroad formulations.
2. **Alternatives and assumptions held open.** Wave-8 lanes use declared finite
   carriers (block codes, semi-Thue ULRF, finite graphs/posets, convex
   realization data, PES/ACF bases, deterministic functional charts, coding
   models, synthetic typed fabrics, finite Lean transition systems). The
   verifier keeps these as declared specializations, not physical or emergent
   structures. The independence check is against hashes, exact finite outputs,
   and internal consistency of stated hypotheses/limits; it does not replace
   primary literature review of the notes' cited works.
3. **Advance, boundary, or failure for this pass.** Advance: independent
   confirmation that every documented Wave-8 executable check and artifact hash
   reproduces, that only the authorized Lean files and new Wave-8 paths differ
   from committed Wave-7, and that no official blinded-evaluation artifact was
   touched. Boundary: a reproducible executable with an overbroad summary
   sentence (found in W8-G) or a snapshot hash that changes only with volatile
   metadata (found in the Lean verifier report). Failure: non-reproducible
   counts/hashes, staged or prior-wave edits, symlinks, stale formulas presented
   as current, or claims contradicting the lab.
4. **Avoiding proxy progress.** The many checks, tests, constants, probes,
   modules and hashes below are audit evidence only. They attest reproducibility
   and scope preservation, not progress on sustained organization. The
   substantive check is whether each lane's claims are conditional on its
   declared class and whether the lab/Lean facts support the stated finite
   statements; the W8-G count inconsistency is exactly the kind of
   checklist-adjacent error this pass exists to surface.
5. **Unresolved and redirection.** W8-L (fresh independent synthesis) is in the
   brief but not yet present; `ORCHESTRATION_LOG.md` still marks synthesis and
   manuscript work unchecked. W8-G's headline residue-class count and remaining
   residue list need correction in the note. W8-K's §5.6 status relative to
   W8-A was explicitly written before W8-A existed and is now time-stamped
   stale. No Wave-8 file was changed by this pass; the parent should decide
   whether to correct W8-G before manuscript integration.

## 1. Inputs read

- `/home/erikg/causal-fabric/DIRECTION.md` (full).
- `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md` (full; note: there is
  no root-level `WAVE8_BRIEF.md`, the brief is under `notes/.../wave8/`).
- `notes/computation_as_spacetime/wave8/ORCHESTRATION_LOG.md`.
- All eleven lane notes `W8-A_...md` through `W8-K_...md` (orientation,
  result, evidence, limits and file-manifest sections).
- All lab `README.md` files and W8-K's note commands.
- `proofs/lean/CausalFabric/README.md`, `CORRESPONDENCE.md`,
  `Integration.lean` diff, `Wave8Formal.lean` (token scan) and verifier report.

## 2. Repository, scope, and preservation checks

Executed from `/home/erikg/causal-fabric`.

| Command | Result |
|---|---|
| `git rev-parse HEAD` | `9f61040db97a1ced5c2528a7041112f81a6678cd` (Wave 7 commit) |
| `git diff --check` | RC 0, no output |
| `git diff --cached --check` | RC 0, no output |
| `git diff --cached --name-only` | empty (0 staged files) |
| `git status --porcelain` | exactly `M proofs/lean/CausalFabric/{CORRESPONDENCE.md,Integration.lean,README.md}`, `?? experiments/computation_as_spacetime/wave8/`, `?? notes/computation_as_spacetime/wave8/`, `?? proofs/lean/CausalFabric/Wave8Formal.lean` |
| `git diff --stat` | only the three authorized Lean files changed |
| `sha256sum claims.tsv` vs `git show 9f61040d:claims.tsv \| sha256sum` | both `5d27703b1dc043a7feac953c463ecc47fa9a8830c2d8c96e6cb63e04b66966dc` (unchanged) |
| `find notes/computation_as_spacetime/wave8 experiments/computation_as_spacetime/wave8 -type l -print` | none |
| `git ls-files --others --exclude-standard -s \| awk '$1==120000{print}'` | none |

- No prior-wave note, frozen lab, manuscript, verifier, or root `claims.tsv` is
  modified. The three modified Lean files are the authorized W8-I updates:
  `Integration.lean` adds `import CausalFabric.Wave8Formal` and 20 explicit
  `#print axioms` anchors (through-Wave-8 heading); `README.md` and
  `CORRESPONDENCE.md` update current counts/scope and add §13 while retaining
  the historical Wave-7 counts.
- Pre-existing Wave-8 non-pyc file manifest before this note: 85 files total (13 under
  `notes/computation_as_spacetime/wave8/`, 71 under
  `experiments/computation_as_spacetime/wave8/`, and
  `proofs/lean/CausalFabric/Wave8Formal.lean`).
  Every file in each lab directory is named in its lane note or README; every
  lane directory has a `README.md` except W8-K, whose note §7 accounts for its
  three lab files (`cpf_lab.py`, `check_cpf.py`, `results.json`). Ignored
  `__pycache__/` bytecode is present in some lab directories and is excluded by
  `.gitignore`; it is not part of the deliverable paths.
- No W8-L note/lab exists yet, consistent with the task list (W8-A..K) and
  `ORCHESTRATION_LOG.md`'s pending synthesis checkbox.

## 3. Lane-by-lane executable checks

All commands were run from the repository root unless a `cd` is shown. Timeouts
are the explicit `timeout` values shown. Every producer was run once; the
pre-existing `results.json` hash was recorded before runs and compared after.
The full pre/post manifest of all 85 Wave-8 non-pyc files was byte-identical
(`diff -u /tmp/wave8_pre.sha256 /tmp/wave8_post.sha256` RC 0), so all producer
rewrites were byte-identical.

### W8-A — constructional dependence

```bash
(cd experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence && timeout 120 python3 w8a_lab.py results.json)
(cd experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence && timeout 120 python3 -m unittest discover -s tests -v)
```

- Producer RC 0: `checks: 50/50`, `wrote results.json`.
- `results.json` SHA-256 `019a7b5afedea81c6cc20622210b684009c10b1fc795b835773cc9079f3ff7bb`
  (matches README/note; unchanged from pre-run).
- Tests RC 0: `Ran 7 tests ... OK`.

### W8-B — ULRF boundary and serialized table E1

```bash
(cd experiments/computation_as_spacetime/wave8/W8_B_ulrf && timeout 120 python3 w8b_ulrf.py)
(cd experiments/computation_as_spacetime/wave8/W8_B_ulrf && timeout 120 python3 -m unittest discover -s tests -v)
```

- Producer RC 0: `ALL_CHECKS_PASS: True`; branch records by depth
  `{0:1,1:2,2:3,3:4,4:5,5:6,6:7}`, `dead_ends: 12 distinct bad records: 12`.
- `tables/E1_ulrf.json` SHA-256 `7137b79ddb467e5bc5209c042d1c54aa7b996a79ebc4c24b150d416f1f4cf1c7`
  (matches note/README).
- `results.json` SHA-256 `00d7da68ee60b6afe9f6c6e96a5250ba9baac4f534df7f54f51d907681ca3c95`
  (matches note/README).
- Tests RC 0: `Ran 7 tests ... OK`.

### W8-C — task-language geometry classification

```bash
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_C_task_geometry/w8c_task_geometry.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave8/W8_C_task_geometry/tests/test_w8c_task_geometry.py -v
```

- Producer RC 0: `checks: 130/130`; printed and actual `results.json` SHA-256
  `0c24f97e5bf249fa70f88dc9f59582dc7bb79010acc87c9b288839c7edc0af1d`
  (matches README/note).
- Tests RC 0: `Ran 11 tests ... OK` (~0.981 s).

### W8-D — common convex-realization functor / ALT-E status

```bash
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/experiment.py
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave8/W8_D_common_obstruction_or_alt_e/tests/test_w8_d.py -v
```

- Experiment RC 0: wrote `results.json`; printed parity/Mermin/CHSH/OCB/pinch/toy
  checks consistent with README; file 13,561 bytes, SHA-256
  `984c2ad0fca097626357679b9ea4198e62822dc27796d2babd33da86de1b1bcd`
  (matches README/note).
- Independent `check.py` RC 0: `CHECK OK`.
- Tests RC 0: `Ran 13 tests ... OK`.

### W8-E — minimum-base classification and strong properness

```bash
cd experiments/computation_as_spacetime/wave8/W8_E_minimum_base
cp results.json /tmp/w8e_results_pre.json
PYTHONHASHSEED=1 timeout 180 python3 minimum_base_w8.py
cp results.json /tmp/w8e_results_seed1.json
PYTHONHASHSEED=2 timeout 180 python3 minimum_base_w8.py
cmp /tmp/w8e_results_seed1.json results.json
cmp /tmp/w8e_results_pre.json results.json
timeout 120 python3 check_results.py
timeout 120 python3 -m unittest -v test_minimum_base_w8.py
```

- Both producer runs RC 0; `results.json` SHA-256
  `fc8a26707484c88dceb88133f3542b32ae9c1485c88ebe4e02ee3c75da5942c9`,
  byte-identical across both `PYTHONHASHSEED` values and against the pre-run copy
  (`cmp` RC 0 both times), matching README/note.
- `check_results.py` RC 0: `ALL W8-E CHECKS PASSED` (all individual checks
  printed `ok:`; bounded census counts `n=1..6`: graphs `1,1,3,19,207,3571`,
  graph-PES ACF/covering mismatches `0`, `n=3` prefix-antichain 403/0).
- Tests RC 0: `Ran 11 tests ... OK` (~0.257 s).

### W8-F — operational premium tensor/asymptotic/k components

```bash
timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/independent_check.py
timeout 120 python3 -m pytest -q experiments/computation_as_spacetime/wave8/W8_F_operational_premium/tests/ -p no:cacheprovider
```

- Experiment RC 0: `{"all_checks_ok": true, "sha256": "19cb10e6ef9f659914e004074f0738e06bba185e7023c374b255d934a916fd81", "bytes": 8948}`
  (canonical hash excluding hash field, matches note); written `results.json`
  SHA-256 `8786e417b3b8a101e7b465eb79ac8fc04fc8d47dff246e0b358aab22bb473332`,
  8,948 bytes (matches note).
- Independent checker RC 0: `{"ok": true, "checks": 57, "failures": []}`.
- Pytest RC 0: `5 passed in 0.21s`.

### W8-G — exact coding and repeated-fault classification

```bash
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/w8g_coding_hardening.py
timeout 180 python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/independent_check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/tests/test_w8g_coding_hardening.py -v
```

- Producer RC 0: `{"all_passed": true, "producer_checks": 1021}`;
  `results.json` 147,188 bytes, SHA-256
  `343f35f936f358fa962ce6c9d0a807da850b4f425a77b429fd3468d66f85aa11`
  (matches README/note).
- Independent checker RC 0: `{"checks": 377, "failures": [], "ok": true}`.
- Tests RC 0: `Ran 11 tests ... OK`.

### W8-H — independent blinded discovery round 3

Official `run_eval` was **not** modified and the official experiment was not
rerun. To test the verifier without touching official artifacts, the whole
`run_eval/` directory was copied to `/tmp/w8h_run_eval_verify_copy`, and the
verifier was run against the copy:

```bash
rm -rf /tmp/w8h_run_eval_verify_copy
cp -a experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/run_eval /tmp/w8h_run_eval_verify_copy
(cd experiments/computation_as_spacetime/wave8/W8_H_blinded_round3 && timeout 180 python3 -I independent_verify.py /tmp/w8h_run_eval_verify_copy)
sha256sum /tmp/w8h_run_eval_verify_copy/verification.json run_eval/verification.json
cmp /tmp/w8h_run_eval_verify_copy/verification.json run_eval/verification.json
timeout 120 python3 -m pytest -q experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/tests/ -p no:cacheprovider
```

- Copy-verifier RC 0: `{"failures": [], "metric_mismatches": [], "n_checks": 43, "n_failed_checks": 0, "ok": true}`.
- Copy `verification.json` SHA-256
  `824276c3780f9b946b9e69015358a45a62a32ea22ab7bcb044b11b0c89a286e0`
  equals official `run_eval/verification.json` and `cmp` RC 0 (byte-identical).
- Official `run_eval` 18-file manifest before vs after was identical
  (`/tmp/w8h_runeval_pre.sha256` vs post; outer manifest SHA-256
  `40eb8ff5a805d811532fa5a3cd8ed6f4faad06f4040bb71eb4a9771cb7d37b5e`).
- Documented official hashes all match actual files: `PREREGISTRATION.md`
  `e8c1e309...65d418`; `frozen_calibration.json` `012d4fc8...e0a79f`; public
  `80628ddd...af916f2`; truth `9fb51fc4...f07fa854`; predictions
  `bdb3a402...0471df67`; evaluation `957c21de...5a0f4e39`; protocol log
  `7ad0f1365e8c08a25d5817a495b505e7d8b869863bf131a5639722894942b419`;
  `blinding_audit.json` `ba737518...bfcf17` (`ok=true`); `verification.json`
  `824276c3...a286e0`; `truth_commitment.json` `ccf159c0...1cfe99c8`;
  `salt_reveal.json` `9fb7b9e4...0fd4b2dc`; `prereveal_commitment.json`
  `ca046c46...262a33c`. `generator.py` actual hash
  `e968233e...d75f038` and `observer.py` `1e845cd1...c6a83e4` match the
  artifact hashes recorded in `verification.json`.
- Pytest RC 0: `5 passed in 2.53s`.
- Verifier scope caveats are as documented: deterministic replay reuses
  `generator.py`, fresh observer checks reuse `observer.py`, and isolation is
  local cooperative code hygiene rather than OS confinement. Official honest
  miss `h5_motif2_PR_ba_ge_0.80` (0.7917 < 0.80) is preserved with
  `prereg_all_checked_pass=false`; this pass did not rerun or tune the
  experiment.

### W8-I — Lean formalization and full verifier

```bash
timeout 900 python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_w8_final.json \
  > /tmp/cf_verify_w8_final.stdout.json 2> /tmp/cf_verify_w8_final.stderr
```

- Verifier RC 0 in 2m12.744s; stderr `# summary: PASS`.
- Fresh report `/tmp/cf_verify_w8_final.json`: **22 modules**, all compile
  (`all_ok: true`; `Wave8Formal` RC 0, no sorry warning, empty output),
  static scan 22 files with 0 forbidden/advisory hits, topology pass, integration
  pass (21 imports, no missing imports), axiom audit
  `AXIOM_AUDIT_STATUS pass checked=2027 theorems=1189 violations=0`, allowed
  axioms `propext`, `Classical.choice`, `Quot.sound`, print-axioms probes
  `requested=932 observed=932 missing=[] violations=[]`, `passed: true`,
  `failures: []`. This matches the task expectation and W8-I note counts.
- Fresh report SHA-256 `aa86568acb2567357e5e20680c9002f943dc15d8f04cf6e09e5f88958ce12a60`.
  The prior W8-I snapshot `/tmp/cf_verify_w8.json` still exists with SHA-256
  `bc65048dd7b42474efd228602e478d54beaf77f078857341ce33c303ceb8039a`
  (the documented hash). A structural JSON diff of the two reports shows the
  **only** differences are `generated_utc` (`2027-01-02T06:14:44Z` →
  `2027-01-02T06:40:26Z`) and the random tempdir name inside each of the 22
  per-module `command` strings; every count, status, module list and audit row
  is identical. The report hash is therefore a run-snapshot hash, not a
  cross-run deterministic hash. Source hashes match the note:
  `Wave8Formal.lean` `269efd9150fccb84965c23a0227f314aa8354da90eb22a4d0ef265b146dce7dd`,
  `Integration.lean` `409ed2d63327f1b98aba88412c027a6bef1cafd67f2223b9ad6ea630c3d9a738`.
- `Wave8Formal.lean` token scan found no `sorry`, `admit`, `axiom`, `unsafe`,
  `native_decide`, `implemented_by`, or `extern`; the verifier's static scan and
  axiom audit independently pass.

### W8-J — dynamical geometry / common fabric response

```bash
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/w8j_lab.py
PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest discover -s experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/tests -p 'test_*.py' -v
```

- Producer RC 0: `checks: 25 all_pass: True`; `results.json` SHA-256
  `aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`
  (matches README/note).
- Tests RC 0: `Ran 11 tests ... OK` (~0.165 s).

### W8-K — fresh independent CPF alternative

```bash
(cd experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative && timeout 120 python3 cpf_lab.py)
(cd experiments/computation_as_spacetime/wave8/W8_K_fresh_alternative && timeout 120 python3 check_cpf.py)
```

- Producer RC 0: wrote `results.json`; SHA-256
  `166eb5928026985f4e4358590f3db35c0910df6578d2997a4ad5bc08df8b9955`
  (matches note; unchanged from pre-run). Printed exact summaries:
  `cases: 12`; `n2` 4096 fabrics, 4 behaviors, max fiber 2304, fiber histogram
  `{256:1,768:2,2304:1}`, 16384 terminal pairs unique; `x4` 4096 scanned, 1606
  solutions, 58 minimal bases with sizes `{4:6,5:36,6:16}`; spectator checks.
- Independent checker RC 0: `ALL CHECKS PASSED (140 independent checks)` with
  recomputed `n2` and `x4` counts matching `results.json`.
- W8-K has no separate unittest/pytest file and no README; its note manifest
  lists exactly `cpf_lab.py`, `check_cpf.py`, `results.json`, and
  `check_cpf.py` is the independent 140-check checker. Counts and paths are
  accounted for; absence of a `README.md`/pytest suite is a format difference
  from the other lanes, not an unaccounted path.

## 4. Note content: orientation, honesty, stale formulas, path accounting

All eleven notes (`W8-A` through `W8-K`) contain an orientation record citing
`DIRECTION.md`, alternative explanations/assumptions, a statement of what would
count as advance/boundary/failure, an explicit anti-proxy-progress statement,
and unresolved/redirection items. The content is generally candid about scope:
W8-A reports a trace-level no-go and bolt-on limits rather than a completed
criterion; W8-B explicitly does **not** claim a positive ULRF table; W8-C keeps
metrics/templates/doubling supplied and rejects intrinsic geometry claims;
W8-D says ALT-E remains absent and no common cohomology/latent-space
identification; W8-E labels finite censuses bounded and all-`k` statements
symbolic; W8-F says `(3/14)R`/`(3/7)R` are not improved and the stronger all-`R`
`A=1` claim is not proved; W8-G labels database entries `[R]` and finite P1
scans as not all-epoch; W8-H preserves its honest miss and verifier-bug note;
W8-I lists correspondence gaps; W8-J disclaims universal response/curvature;
W8-K labels its independent derivation timing and monotone-model limits.

### 4.1 Documentation drift / inconsistencies found

1. **W8-G note residue-class counts are internally inconsistent (documentation
   error, lab unaffected).**
   - `W8-G_coding_hardening_exact.md` lines 13, 14, 125 and 177 say `r_2(5,f)` is
     exact on **12 of 16** residue classes (and "bracketed ... on the other
     four").
   - Theorem 2.6 (lines 127–153) gives exact all-`q` formulas only for
     `f mod 16 ∈ {6,...,15}` — **10** classes — plus individual small values
     `f=0..5`.
   - `results.json` confirms this: `exact_growing_f.formulas.n5_exact_residues_f_mod_16_6_to_15`
     has 10 entries and `n5_small_exact` has 6 entries; the producer's
     `expected_m(5,f)` returns no all-`q` formula for residues `0..5`.
   - Theorem 2.7 table (2.9) has **six** bracket rows (`16q` through
     `16q+5`), matching the ledger line 319 ("10 residue classes `f mod16=6..15`;
     width-1/2 brackets for other residues"), while line 374 says the remaining
     residues are only `0,1,4,5 mod16` (four, omitting 2,3 which table 2.9
     brackets).
   - The executable results and Theorem 2.6/2.7 are self-consistent (10 exact
     all-`q` classes + six small exact values + six bracketed residue rows).
     The "12/16"/"other four" headline and the line 374 residue list are stale
     or miscounted prose. No lab or proof file needs changing for the finite
     checks; the note headline should be corrected before synthesis/manuscript.
2. **W8-K §5.6 status relative to W8-A (honestly time-stamped, now stale).**
   It says no W8-A note existed at the time of comparison and leaves the
   comparison open; W8-A now exists. This is not a false claim (it is explicitly
   qualified), but a fresh synthesis should update the cross-lane comparison.
3. **W8-I report hash is snapshot-only.** The note's hash
   `bc65048d...` matches `/tmp/cf_verify_w8.json`, but a fresh verifier run
   produces `aa86568a...` because `generated_utc` and the per-module tempdir
   command path change; all mathematical/audit content is identical (see §3).
   The note says "hash at the successful source snapshot", so it is honest, but
   the report hash should not be treated as reproducible across runs.
4. **W8-H verifier hash transition is disclosed.** `PREREGISTRATION.md` lists
   `independent_verify.py` `362d53a1d17324e2967fe8f04a3092038f39c77ad0add9081cb7d352c68844c7`;
   current file hash is `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`.
   README and note both disclose the two post-eval verifier-only bug fixes, and
   official `run_eval` artifacts are unchanged. Not a hidden stale hash, but a
   known deviation from preregistration that a reviewer must accept explicitly.
5. **W8-L absent.** `ORCHESTRATION_LOG.md` still has unchecked boxes for
   synthesis/manuscript and no W8-L file exists. Within this task's A-K scope
   this is pending work, not a failed artifact.

No other stale formula was found: W8-C correctly generalizes the prior
`R=O(log n)` divergence to `R=n^{o(1)}`; W8-F explicitly keeps
`(3/14)R`/`(3/7)R` as unimproved baselines and conditions tensor statements on
synchronization; W8-E's 16-event `W_prime` matches its lab; W8-H's headline
miss is preserved; Lean docs retain historical counts only in the history table.

## 5. Residual limitations

- This pass verifies reproducibility, hashes, scope and note/lab consistency;
  it does **not** independently re-prove the symbolic theorems in the eleven
  notes or re-audit their primary external literature. Those remain as labelled
  in each lane note.
- No new external literature search was appropriate for this artifact-verification
  task; no novelty, priority, physical, curvature, quantum-gravity, selection or
  agency claim is made here.
- The Lean verifier was rerun at the current source snapshot; its report hash is
  volatile as described. The historical snapshot `/tmp/cf_verify_w8.json` was
  retained and diffed semantically.
- W8-H's independent verifier is independent of the evaluator but reuses
  `generator.py`/`observer.py` for replay, as the lane discloses; its isolation
  is local cooperative code hygiene only. This pass additionally verified that
  the official `run_eval` files were untouched.
- Several producers rewrote `results.json`; all rewrites were byte-identical to
  the pre-run hashes. Ignored `__pycache__` directories may have been created or
  refreshed by running Python tests; they are excluded by `.gitignore` and are
  not deliverables.
- The W8-G "12 of 16" note error is a documentation defect only; the exact finite
  artifacts and tests pass. The parent should not cite the 12/16 claim without
  correcting it.

## 6. Verdict

**PASS for all executable Wave-8 artifacts, hashes, reproducibility, scope
preservation and the full Lean verifier gate (with one documentation-only
caution).** All requested producer, independent-checker, and test counts match
the documented values; all result/table/Lean source hashes match; no staged
files, no symlinks, no prior-wave/claims/manuscript edits, and no official
`run_eval` modifications were found. The only substantive inconsistency is in
the W8-G note prose ("12 of 16" / "other four" vs the theorem/lab's 10 exact
all-`q` residue classes plus six bracketed rows, and line 374's residue list),
which does not affect the executable lab or the formal checks but should be
corrected before using that note in synthesis/manuscript. W8-K's W8-A status is
explicitly time-stamped stale and W8-L remains pending.

### Verification file manifest

- Created by this pass: `notes/computation_as_spacetime/wave8/VERIFICATION_WAVE8.md` only.
- No other source, lab, Lean, manuscript, or result file content changed; no
  staged files; no commit.

---

## 7. Dated post-audit addendum (2027-01-02; audit-fix and manuscript-integration pass)

*Appended without altering §§0–6, which remain the historical pre-fix
verification record. This addendum records the state after the audit-fix pass
(`W8_AUDIT_FIXES.md`) and the Wave-8 manuscript-integration pass; it is not a
replacement for the pre-fix evidence in §§1–6 and does not claim a new
mathematical result.*

### 7.1 Corrections applied after the pre-fix verification

- **W8-A (E1, E2, G1, G6).** Post-fix producer: **56/56 checks, 8 unittests**;
  `results.json` SHA-256
  `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740`
  (two `PYTHONHASHSEED` runs byte-identical). The six added Part A checks are
  the exact multi-block three-replica counterexample (`S={0,1,2}`,
  `W={(0,0,0),(1,1,1)}`, `D={0,1}`, `j=2`, giving `2∈Dep(0)`; `Dep=K3` for all
  `|D|≤2`; `Dep=∅` for single-block damage only). Lemma 2.6(b)/D3 now carry the
  single-block damage hypothesis (`|D|≤1`, `|S|≥3`); Thm 4.2/Cor. 4.3 use the
  corrected `≼_impl` orientation (`b_0≼_impl b_1≼_impl⋯`; strict upward
  `b_{n+1}≺_impl b_n`; `b_0≼_impl b` for `b∈ℳ(b_0)`); Prop. 1.2 carries
  branch-richness `(N1)–(N2)`, θ-recoverability `(R1)` and recursive `J`; Prop.
  1.1's collapse is qualified as syntactic only if restriction maps are
  declared constructor operations; lab Part D is explicitly single-step only;
  Prop. 3.4's `H(T)`/`F_B` exclusion is qualified to single-copy-per-block
  damage `𝔇_1`. The pre-fix §3 W8-A row (`checks: 50/50`, 7 tests, hash
  `019a7b5a…`) is **historical only**; parity-vs-replica Lemma 2.7 and Theorem
  3.1 are unaffected.
- **W8-G (E5, G7).** `r₂(5,f)` is exact for **10 all-`f` residue classes**
  `f mod 16 ∈ {6,…,15}` plus **six isolated small values** `f=0,1,2,3,4,5` at
  `q=0`, with width-≤2 brackets on the remaining six residues `0,…,5 mod 16`.
  This resolves the pre-fix §4.1(1)/§6 documentation-only caution; no lab or
  proof value changed and `results.json` remains
  `343f35f936f358fa962ce6c9d0a807da850b4f425a77b429fd3468d66f85aa11`. The
  earlier “12 of 16” note prose is historical only and must not be cited.
  Theorem 5.2's local-support proof now states neighbour-pattern weight `≥f`
  and full projected `(d+1)`-vector weight `≥f+1` (inequality unchanged).
- **W8-H (G4).** The preregistered verifier hash
  `362d53a1d17324e2967fe8f04a3092038f39c77ad0add9081cb7d352c68844c7`
  (listed in `PREREGISTRATION.md`) differs from the current post-eval fixed
  `independent_verify.py` hash
  `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`
  because of two verifier-only bugs (relative probe target; truthiness of
  non-empty status strings instead of comparison to `"pass"`).
  `run_eval/verification.json` (`824276c3…`, `ok=true`, 43 checks,
  `failures=[]`, `metric_mismatches=[]`) is therefore **post-hoc verification
  by the fixed verifier**, not output of the preregistered verifier. The
  reason/behavioral diff is archived in
  `experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/VERIFIER_HASH_DEVIATION.md`
  (SHA-256 `0559bed0986d69e913f15e66061e0247f6673f75f431d335297c7074a92f1e81`);
  `PREREGISTRATION.md` was not edited; the official 18-file `run_eval/`
  manifest is unchanged (`af12b70d…`). The honest miss
  `h5_motif2_PR_ba_ge_0.80` (0.7917 < 0.80) and the `generator.py`/`observer.py`
  replay-independence limitation are preserved.
- **W8-K (G5).** §5.6 is marked **STALE AS ORIGINALLY WRITTEN** with the
  historical text preserved and an actual post-W8-A comparison added;
  Theorem 4(4)'s latent-spectator example is qualified to bases already having
  `{a}` (as in `F₁`, not `F₀`). No mathematical error was found in Theorems
  1–5; lab/results hash `166eb592…` is unchanged.
- **Remaining audit fixes.** **E3** (W8-B D1 per-phase, not global, branch-label
  injectivity; 13 atomic tokens): note-only, `results.json 00d7da68…` and
  `E1_ulrf.json 7137b79d…` unchanged. **E4** (W8-C Thm 4.3(2) coordinator
  realizer): note-only, `results.json 0c24f97e…` unchanged. **G2** (W8-C
  planarity Hanf sub-proof uses equal `d`-type counts below `m` and
  max-degree-`≤3` after subdivision, no `3N_base≥m` requirement): note-only.
  **G3** (W8-D Thm 6(2)/headlines narrowed to the standard AMB/Carù Čech
  obstruction hierarchy on the support presheaf; exact CHSH support no-go and
  proper-reduction CNS no-go retained): note-only, `results.json 984c2ad0…`
  unchanged; AMB/Carù/Libkin primary passages re-fetched in the audit-fix
  pass (recorded in `W8_AUDIT_FIXES.md` §2).
- **Unchanged lanes / prior verification.** W8-B `results.json` `00d7da68…`,
  `E1_ulrf.json` `7137b79d…`, 7 tests; W8-C `0c24f97e…`, 11 tests; W8-D
  `984c2ad0…`, `CHECK OK`, 13 tests; W8-E `fc8a2670…`, checker PASSED, 11
  tests; W8-F `8786e417…` (canonical `19cb10e6…`), 57 independent checks, 5
  pytest; W8-G `343f35f9…`, 1021 producer/377 independent checks, 11 tests;
  W8-J `aa782667…`, 25/25 checks, 11 tests; W8-K `166eb592…`, 140 independent
  checks. W8-E/F/I/J were not edited and were not rerun in the audit-fix pass;
  their prior verification in §§0–6 stands.

### 7.2 Pre-fix verification observations now resolved or qualified

- **W8-G count inconsistency (pre-fix §4.1(1)/§6):** resolved in the note by
  the E5 correction; the executable lab and proof theorem were already
  self-consistent. Nothing in the pre-fix verification's PASS verdict changes,
  but the §6 sentence asking the parent not to cite “12/16” is superseded by
  the corrected 10+6+brackets statement.
- **W8-K §5.6 stale comparison (pre-fix §4.1(2)):** updated with the actual
  post-W8-A comparison while preserving the stale original text as history.
- **W8-L absent (pre-fix §4.1(5)):** `SYNTHESIS_WAVE8.md` now exists and has
  been updated post-audit-fix; the pre-fix observation is historical.
- **W8-I report hash volatility (pre-fix §4.1(3)):** unchanged qualification —
  the snapshot hash `bc65048d…` is timestamp/tempdir-volatile; a fresh
  verification run produced `aa86568a…` with identical counts/content (22
  modules, 2027 audited constants, 1189 theorem constants, 932/932 probes, 0
  violations).
- **W8-H preregistered-vs-fixed verifier hash (pre-fix §4.1(4)):** now fully
  archived and labelled post-hoc; official `run_eval` files are untouched.

### 7.3 Validation of the manuscript-integration pass (2027-01-02)

All commands run from `/home/erikg/causal-fabric`; no prior-wave note, lab
result, Lean source, root `claims.tsv`, or official W8-H `run_eval/` artifact was
modified by the audit-fix or integration pass; no commit; no staged files.

| Check | Observed |
|---|---|
| `git diff --check` | RC 0, no output |
| `git diff --cached --name-only` | empty (0 staged files) |
| Manuscript header | `Draft 0.8 — Wave-8 consolidation (Waves 1–8; … §17 for the Wave-8 record)` |
| Manuscript new section | `## 17. Wave-8 consolidation — results, corrections, and explicit gaps` with `### 17.1`–`### 17.15` (15 subsections) |
| Change-log row | `| 0.8 (Wave-8 consolidation) | …` present in §11; row 0.7 preserved |
| Preservation | §§1–16 text unchanged; the historical Draft 0.7 closing line preserved; only the header line, one change-log row and appended §17 differ in `manuscript_causal_fabric.md` |
| Stale-claim scan on changed files | no live W8-G “12/16” claim; no reversed `≼_impl` orientation; no bad `C_n` realizer; no broad “no Čech-cohomology invariant” claim; no preregistered-verifier label for `run_eval/verification.json`; old hashes appear only with historical labels |
| New/updated files | `notes/computation_as_spacetime/wave8/STATUS_WAVE8.md`; `ORCHESTRATION_LOG.md`; `manuscript_causal_fabric.md` (Draft 0.8); this addendum to `VERIFICATION_WAVE8.md` |

**Residual risk of this addendum.** The pre-fix verification pass §§0–6 remains
the authoritative record of the pre-fix tree; its W8-A counts/hash
(`50/50`, 7 tests, `019a7b5a…`) and W8-G “12/16” caution must not be cited as
current. W8-H verification remains post-hoc and generator-replay limited;
W8-H, W8-E/F/I/J and the W8-G/W8-D/W8-C/W8-B note corrections were not all
independently re-executed in this integration pass beyond the audit-fix
reproductions recorded in `W8_AUDIT_FIXES.md` §3. The overall program remains
not completed; final post-synthesis verification and commit are pending at
write time.

*End of dated post-audit addendum. Historical §§0–6 above are preserved
unedited.*
