# W6-G — Repair After Adversarial Review (WAVE6)

*Date: 2027-01-02. Scope: `experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/` plus `notes/computation_as_spacetime/wave6/W6-G_blinded_unseen.md`. No commit. Frozen `PREREGISTRATION.md` preserved byte-identically (`2fb06f40ab97ec9f01afba05b0264ffdb295a9e4a628e04c18c1544bdb2cb251`); new `PREREGISTRATION_REPAIR_ADDENDUM.md` (`d11529cd5df12ab107bde110e22547e8c4cfd510f3888e58ee3a7f327f934767`).*

## What was repaired (mapping to `ADVERSARIAL_REVIEW_WAVE6.md`)

### HIGH-1 — Secret-salt bundle order and public_ids

- `generator.py`: requires a 32-hex-char (16-byte) secret salt; bundle order is shuffled with `random.Random(SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|bundle_order|split"))`; `public_id = SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|split|index")[:16]`. Salt enters the generator only via `W6G_SALT_HEX` env (or `--salt-hex`, used only by the post-reveal audit); never in public bundle, observer sandbox, or observer argv/env/cwd.
- `run_experiment.py`: draws `os.urandom(16)`, keeps it in orchestrator memory; persists only `SHA-256(raw_salt)` in `commitment/truth_commitment.json` and `protocol_log.json` before observer launch; writes `commitment/salt_reveal.json` with the salt hex only after the official and both audit observers have exited and predictions are copied out. Recorded observer argv/env/cwd/sandbox do not contain the salt (verified).
- `audit_blinding.py` (`run_eval/blinding_audit.json`, SHA-256 `e471dc164891bf7d29c17d65be0660a7df3b74f2f376cc166c296c649f00d5c2`): with revealed salt, 144/144 public-id matches and 144/144 exact truth-record matches; without secret, legacy public-id formula 0/144 matches, legacy public-order exact spec 1/144 (family 47/144), canonical unshuffled exact spec 1/144 (family 48/144) — chance/unknown mapping. Independent verifier reruns this audit and generator replay.
- Salt commitment `2f5f4c0d058cf88cff0ebd12fc27d2a01f0934f3c5aa623d3d42f9839549a3b8`; committed `2027-01-02T04:17:54.260616Z`; salt hex `447ee79f2fc3b5ca84843ff1ac7a6b87` revealed `2027-01-02T04:17:55.578266Z` after all observer end `04:17:55.567480Z`.

### HIGH-2 — S1(iii) recorded failed on both criteria; two-sided AUC added

- `evaluator.py` retains the frozen one-sided `auc_2d_vs_none_le_0.75` check for traceability but explicitly annotates it as a pre-registration design error, adds `auc_2d_vs_none_two_sided_overlap_0.25_0.75`, and emits `repair_addendum.S1_iii_overlap` with `status: "failed"` and `failed_on: ["median_slope_diff_2d_vs_control_gt_0.15", "auc_two_sided_outside_0.25_0.75"]`.
- `independent_verify.py` independently recomputes both criteria and asserts the recorded failed status on both.
- Observed: median slope diff **0.17746838948224353 > 0.15**; two-sided AUC **0.171875** outside `[0.25, 0.75]` (frozen one-sided check true only by design error). README/note no longer claim "8/9 S1 sub-checks pass".

### MEDIUM-1 — Effective sample size / Wilson / P2 wording

- README, lane note, addendum and `evaluation.effective_distinct_structures` state **32 distinct geometry structures** (16 1D + 16 2D), **3 copies** each across Block A/B replicates (Block B repeats graphs with different labels), Wilson 95% CIs are i.i.d.-only/illustrative and not sampling uncertainty over 96 independent trials, and P2 is guaranteed by label-invariance rather than independent block replication.

### MEDIUM-2 — Private mode through all observers; temp-root sandboxes; observer self-probe; scope wording

- `run_experiment.py` creates a fresh temp sandbox root outside `run_eval` (`/tmp/w6g_observer_root_mm2be4pq` this run; removed after run), keeps `private/` at mode `0o0` continuously through official + invariance + label-shuffle observers, and restores it only afterwards (`0o775`).
- Observer processes receive a restricted-path probe target on **stdin** (not argv/env/cwd), attempt the direct open before installing their in-process audit hook, and write `observer_self_report.json` (no path text). All three official/audit observer self-probes and all orchestrator probes returned `PermissionError`.
- README/note/addendum state explicitly: local cooperative code hygiene only, not OS confinement/namespaces/seccomp/container/MAC/separate uid; timestamps/commitment ordering are local wall-clock/filesystem only, no third-party timestamping; labels are public and ignored.

### MEDIUM-3 — Matched feature wording

- README, note, addendum, evaluator `metadata_local_statistics_baseline.description` and `matched_feature_matching` state the matched vector is the **global count/degree vector** `(n_events, n_sources, n_edges, max_level, #in-degree==5, #out-degree==5, n_components)` (plus full degree histograms/cycle rank in construction). Local ancestry/ball statistics (`m2`, `m3`) are **not** matched and are the observer's signal. "All local statistics" / "no local-metadata observer" wording removed.

### MEDIUM-16 (task label MEDIUM-12) — Verifier completeness

- `independent_verify.py`: renamed mislabeled per-block `block_ba` to explicit `block_accuracy` / `block_balanced_accuracy`; recomputes all headline numeric fields (overall/by-block/by-family, geometry, negative control, m2/m3/slope/R² summaries, both AUCs, median diff, naive classifier, metadata baseline, matched-feature groups, all prereg checks incl. two-sided AUC, repair addendum status, effective distinct structures) and compares field-by-field with evaluation (`metric_mismatches=[]`).
- Adds fresh independent permutation/order invariance audit (event-id permutation, event/preds shuffle, bundle example-order shuffle) → identical predictions/features 144/144.
- Required evidence: no partial metrics; verifier 57 checks all true except the two expected S1(iii) failures.

## Old vs new official hashes (same frozen prereg)

| Artifact | Before repair | After repair |
|---|---|---|
| `PREREGISTRATION.md` | `2fb06f40…bdb2cb251` | `2fb06f40…bdb2cb251` (unchanged) |
| `PREREGISTRATION_REPAIR_ADDENDUM.md` | — | `d11529cd5df12ab107bde110e22547e8c4cfd510f3888e58ee3a7f327f934767` |
| `public_fabrics.json` | `823ae0173359c874b62777140e75825eb82fdf6058de969ab4aec7775e518b89` | `96e1f8d4a910b201539da571490bf228a00641c718e29f28e5bd0f37bc669b6f` |
| `truth_private.json` | `2f5fb6aaebc037b7ca58f6df172d3ddcb901a2c736a09dc704c84ca2a2470b21` | `f324bd2905c56e4d0ec3ac2a33d82ad182408df91d1507b6b0f9cafdc13bb77e` |
| `predictions.json` | `2692f7fa4017244f516e379fd453eaaeb04b0dcb70eabcade4027580502d263d` | `048b346dc723d664d4d5c4404782767be3cbe3efd0936651a97dcf075815b70b` |
| `evaluation.json` | `4976af5f8000f34887eba259b65a83d29212d0efda7c6ec42b7fac94e47246f7` | `885ccfe5307994a1fb22ffd7dbc711c2f49100b00ec41824fdf47116090fa7bb` |
| `protocol_log.json` | `27655191efa0de034e84813565cd1dbb4f9a677bf3782002c2696d5c5f061f09` | `1e5a2f14d694781494bb0e85773676ec3d843c2ca42f45eab50f99afae42a8d5` |
| `verification.json` | `eeb439ce5ae89d11ee13465e19ef8381d8085e4340ba5a4a89afafd73bea2550` | `a5da9a71ca760d59569fdb82184f670229c8ee6c3960bbef40efdfab7f509611` |
| `generator.py` | — | `b766829191e311b7c51806f88412670c3465a4bae00566aa7754b01e944321ec` |
| `observer.py` | — | `5dbc266bcd1da2703078e984a33f667f8af5ad9d1383891ea305254011db91c8` |
| `evaluator.py` | — | `f0051bb6d3466d8eb92fdc61c50a728fe2e62b9ecb8eac6895fd2ef7d316a738` |
| `run_experiment.py` | — | `05976fb6ab56b0bee5a55869720a9470ae34a796fac354b9f201a9a037121348` |
| `independent_verify.py` | — | `82f68dcdf6fbba51b4dd8d8b5445607c86d806a0ba74f61937912b4476161fb9` |
| `audit_blinding.py` | — | `d31f35148dd13ec81507283df07200d969b01c6bb17e8ccd7a570e49c26b78f0` |
| `salt_reveal.json` | — | `38c589cfadd8e9019134d354d37419646aeaa51d020736e1448ae5f30f542941` |
| `blinding_audit.json` | — | `e471dc164891bf7d29c17d65be0660a7df3b74f2f376cc166c296c649f00d5c2` |

**Prediction invariance check:** old vs new truth aligned by 144 unique seeds → truth fields identical; predicted dimension and all features identical for **144/144** (0 differences); old vs new evaluation numeric fields (`overall`, `by_block`, `by_family`, `geometry_1d_vs_2d`, `negative_control`, `surprising_diagnostics`, metadata metric numbers) identical. Public order/public_ids and hence public_id keys changed; observer is order/id-invariant.

## New official run counters / timestamps / walls

- Processes (all exit 0): generator PID 780547 (`04:17:53.198801Z`–`04:17:54.257479Z`), observer PID 780558, audit invariance PID 780567, audit label-shuffle PID 780573, evaluator PID 780577, blinding audit PID 780578. Total wall ~2.5 s on the box (single run; no other jobs attributed).
- Counters: 144 examples; 32/32 matched-feature groups identical; 48/48 controls `none`; 48/48 controls naive `2D`; 144/144 invariance; 144/144 label-shuffle; 144/144 blinding reconstruct with salt; 0/144 legacy public-id matches; 57 independent-verifier checks (55 true, 2 expected false = S1(iii) median + two-sided AUC); 7 pytest tests passed.
- Exact phases: truth+salt commitment `04:17:54.260616Z` < observer start `04:17:54.301364Z`; observer end `04:17:54.657967Z`; audit end `04:17:55.567480Z`; salt reveal `04:17:55.578266Z`; prereveal commitment `04:17:55.579218Z` < evaluator start `04:17:55.582261Z`.

## Commands run (verbatim)

```
cd /home/erikg/causal-fabric/experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen
python3 -I run_experiment.py --split dev --outdir /tmp/w6g_dev_run          # exit 0
python3 -I independent_verify.py /tmp/w6g_dev_run                           # exit 0, ok=true
python3 -I run_experiment.py --split eval --outdir run_eval                 # exit 0
python3 -I independent_verify.py run_eval                                   # exit 0, ok=true, 57 checks, metric_mismatches=[]
python3 -m pytest -q                                                        # 7 passed in 7.58s
cd /home/erikg/causal-fabric && git diff --check                            # clean
```

## Misses preserved / current status

- **S1(iii) FAILED on both:** median slope diff `0.17747 > 0.15`; two-sided AUC `0.171875` outside `[0.25, 0.75]` (frozen one-sided `<=0.75` design error). `prereg_all_checked_pass=false`.
- All other P1/P2/P3/P4/P5 checks pass on the frozen bands; P2 equality is a label-invariance consequence, not additional independent evidence.
- P1 parenthetical `(48/48)` typo preserved; observed 96/96; 2D `m2` varies 11/12/13 across examples; P4 double-negative clarification; labels public but ignored.
- Residual risks: finite declared families only; 32 distinct geometry structures with 3 copies (Wilson CIs i.i.d.-only/illustrative); `ctrl_random` is one matched distribution not universal non-geometry; isolation is local cooperative code hygiene, not OS confinement; timestamps local only; secret salt protects the mapping in the protocol-aware sense only if the salt is not leaked before reveal and the generator/orchestrator are trusted (fresh random 128-bit secret; commitment/reveal timestamps local).

## Files changed/created in this repair

- Modified (untracked W6-G files): `generator.py`, `observer.py`, `evaluator.py`, `run_experiment.py`, `independent_verify.py`, `tests/test_w6_g.py`, `README.md`; regenerated `run_eval/` official artifacts; updated `notes/computation_as_spacetime/wave6/W6-G_blinded_unseen.md`.
- Created: `PREREGISTRATION_REPAIR_ADDENDUM.md`, `audit_blinding.py`, `notes/computation_as_spacetime/wave6/W6-G_REPAIR_AFTER_ADVERSARIAL.md`.
- Preserved byte-identically: `PREREGISTRATION.md`.
