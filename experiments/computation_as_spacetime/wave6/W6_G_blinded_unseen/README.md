# W6-G — Independent Blinded Discovery on Unseen Universes (repaired after adversarial review)

*Experiment: `experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/`. Frozen pre-registration preserved byte-identically: `PREREGISTRATION.md`, SHA-256 `2fb06f40ab97ec9f01afba05b0264ffdb295a9e4a628e04c18c1544bdb2cb251`. Post-review protocol/reporting repairs are recorded in `PREREGISTRATION_REPAIR_ADDENDUM.md` (SHA-256 `d11529cd5df12ab107bde110e22547e8c4cfd510f3888e58ee3a7f327f934767`). Official artifacts in `run_eval/`. No commit made; no prior file modified.*

## Question and scope

From an anonymous finite causal fabric — event ids randomly permuted, predecessor lists anonymous unordered sets, no family/rule/seed/coordinates/timestamps — can a structure-only isolated observer recover the declared geometry class (`1D`, `2D`, `none`) of genuinely new local universes when the listed global count/degree feature vector is exactly matched across classes? The lane also pre-registers a surprising prediction: a discrete causal-cone statistic (`m2`, mean exact-distance-2 ancestor count) separates all classes, while a conventional log-log cone-volume exponent is fooled into labeling matched random 5-regular layered fabrics as `2D`.

Declared finite families only (16 configs, `L∈{21..49}`, `T=5`, 144 eval fabrics). `1D`/`2D`/`none` are synthetic family classes of causal DAGs; no physical-spacetime, dimension, curvature, Lorentzian, quantum or agency claim is made. No novelty claim.

## Fresh universes (disjoint from L5/R2/R4)

Prior blinded lanes used ECA rules `{0,204,170,90,60,150,110}`, async rules `{set1,toggle,xor_pair,and_pair,maj3,xor3}`, constraint rules `{const_set1,copy_left,xor_sides,and_sides,majority,xor_all}`, swap families `ca_reversible`/`async_swap`, period-2/duplication/sparse-noise controls, sizes `N∈{8,12,16}`, `T∈{5,7,8}`, seeds `91xxx–93xxx`, `96xxx–98xxx`.

W6-G uses:

- `geom_1d`: 1D ring `L` sites, radius-2 five-input neighbourhood `{-2,-1,0,+1,+2}`, `T=5`.
- `geom_2d`: `nx×ny` torus (5-input von Neumann neighbourhood), `T=5`.
- `ctrl_random` (`none`): matched random simple 5-regular bipartite layered DAG (circulant template + `30·L` random 2-switches per layer transition), same `L,T`, in-degree 5 / out-degree 5, edge count, components and layer counts.
- Six fresh totalistic rules on counts `0..5`: `th2 [0,0,1,1,1,1]`, `th3 [0,0,0,1,1,1]`, `th4 [0,0,0,0,1,1]`, `par5 [0,1,0,1,0,1]`, `exact2 [0,0,1,0,0,0]`, `even24 [0,0,1,0,1,0]`.
- Frozen 16 configs `(L,nx,ny)`: `(21,3,7)`, `(24,4,6)`, `(25,5,5)`, `(27,3,9)`, `(28,4,7)`, `(30,5,6)`, `(32,4,8)`, `(33,3,11)`, `(35,5,7)`, `(36,6,6)`, `(39,3,13)`, `(40,5,8)`, `(42,6,7)`, `(45,5,9)`, `(48,6,8)`, `(49,7,7)`.
- Blocks: **A `constant`** (all labels 0; 16×3×1 = 48) and **B `dynamic`** (random initial layer + seed-chosen totalistic rule; 16×3×2 = 96). Total **144** eval examples, 48 per class.
- Seeds are fresh SHA-256-derived 64-bit values from domain `W6G_BLINDED_UNSEEN_V1`; `eval` and `dev` namespaces are disjoint, and no eval seed is inspected during development.

**Effective sample size (MEDIUM-1).** The 1D and 2D graphs are deterministic from `(family, L, nx, ny)`: there are **32 distinct geometry structures** (16 1D + 16 2D), each appearing **three times** across the Block A/B replicates and relabellings. Block B repeats the same graphs with different public labels. The 144 examples are therefore not 144 independent Bernoulli trials; Wilson 95% intervals shown below are **i.i.d.-only/illustrative**, not sampling uncertainty over independent structures. P2 (Block A vs B balanced accuracy difference ≤ 0.05) is guaranteed by the frozen observer's label-invariance (A5), not an independent block replication.

## Matched features (MEDIUM-3)

The matched feature vector is the **global count/degree vector** `(n_events, n_sources, n_edges, max_level, #in-degree==5, #out-degree==5, n_components)`; the generator also matches full in/out degree histograms and undirected cycle rank by construction. These are **not "all local statistics"**. Local ancestry/ball structure (`m2`, `m3`) is deliberately not matched and is the observer's signal. The metadata baseline is nearest-centroid on this matched global count/degree vector only, so its balanced accuracy 1/3 is expected and does not establish any universal "no local-statistics observer" claim.

## Separate-process protocol (official repaired run)

Blinding repair (HIGH-1): the orchestrator drew a fresh 16-byte secret salt `os.urandom(16)` and kept it in memory. Its SHA-256 commitment `2f5f4c0d058cf88cff0ebd12fc27d2a01f0934f3c5aa623d3d42f9839549a3b8` was written to `run_eval/commitment/truth_commitment.json` at `2027-01-02T04:17:54.260616Z`, before any observer launch. The salt hex (`447ee79f2fc3b5ca84843ff1ac7a6b87`) was passed only to the generator subprocess via `W6G_SALT_HEX` env and was revealed in `run_eval/commitment/salt_reveal.json` at `2027-01-02T04:17:55.578266Z`, after the official and both audit observer processes had exited (`2027-01-02T04:17:55.567480Z`). The generator shuffles bundle order with a SHA-256(salt)-seeded RNG and assigns `public_id = SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|split|index")[:16]`.

1. `generator` subprocess (PID 780547, `04:17:53.198801Z`–`04:17:54.257479Z`, exit 0) wrote `run_eval/public/public_fabrics.json` (`96e1f8d4a910b201539da571490bf228a00641c718e29f28e5bd0f37bc669b6f`) and `run_eval/private/truth_private.json` (`f324bd2905c56e4d0ec3ac2a33d82ad182408df91d1507b6b0f9cafdc13bb77e`).
2. Orchestrator persisted `run_eval/commitment/truth_commitment.json` (truth/public/generator hashes + salt commitment hash only) before observer launch.
3. Isolated `observer` subprocess (PID 780558, exit 0) ran in a fresh temp sandbox under `/tmp/w6g_observer_root_mm2be4pq` **outside** `run_eval`, containing only `observer.py` + `public_fabrics.json`; `cwd=sandbox`, `python3 -I`, minimal env, relative argv. The private truth directory stayed mode `0o0` continuously through the official and both audit observers; the orchestrator probe and the observer process's own stdin-supplied restricted-path probe both raised `PermissionError` (`observer_self_report.json`). Observer wrote `predictions.json` (`048b346dc723d664d4d5c4404782767be3cbe3efd0936651a97dcf075815b70b`).
4. Two audit observers ran in separate fresh sandboxes in the same temp root while private mode remained `0o0`: combined id/event/preds/bundle-order permutation (PID 780567) and label-shuffle (PID 780573); both produced identical predictions 144/144. Their own restricted-path probes also raised `PermissionError`.
5. Salt reveal persisted after all observers (`salt_reveal.json`, SHA-256 `38c589cfadd8e9019134d354d37419646aeaa51d020736e1448ae5f30f542941`).
6. Pre-reveal commitment persisted at `2027-01-02T04:17:55.579218Z` before evaluator start; evaluator subprocess (PID 780577, started `04:17:55.582261Z`, exit 0) re-verified hashes/timestamp ordering and scored predictions vs private truth (`evaluation/evaluation.json`, SHA-256 `885ccfe5307994a1fb22ffd7dbc711c2f49100b00ec41824fdf47116090fa7bb`).
7. Post-observer `audit_blinding.py` subprocess (PID 780578, exit 0) audited salt-based reconstruction (`blinding_audit.json`, SHA-256 `e471dc164891bf7d29c17d65be0660a7df3b74f2f376cc166c296c649f00d5c2`): with revealed salt 144/144 public-id matches and 144/144 exact truth-record matches; without the secret the legacy public-id formula matches 0/144, legacy public-order exact spec matches 1/144 (family 47/144), canonical unshuffled exact spec matches 1/144 (family 48/144) — indistinguishable from chance / unknown mapping.
8. `independent_verify.py` independently re-verified hashes, salt commitment/reveal ordering, public schema/leaks, observer AST/import audit, sandbox isolation/self-probes, blinding reconstruction audit, deterministic generator replay with revealed salt, fresh permutation/order invariance, and recomputed all headline numeric fields + S1 checks including two-sided AUC (`run_eval/verification.json`, `ok=true`, SHA-256 `a5da9a71ca760d59569fdb82184f670229c8ee6c3960bbef40efdfab7f509611`).
9. `run_eval/protocol_log.json` (SHA-256 `1e5a2f14d694781494bb0e85773676ec3d843c2ca42f45eab50f99afae42a8d5`) records every command, PID, timestamp, hash, isolation assertion and audit result; the temp sandbox root was removed after the run.

Observer logic (frozen): topological levels; exact-distance ancestor sets `A_d(v)` for `d=1..5`; `m2 = mean |A_2|`; `C_d = Σ mean |A_j|`; OLS slope `cone_exponent` of `ln C_d` on `ln d`; decision `m2 ≤ 10.0 → 1D`, `10.0 < m2 ≤ 13.5 → 2D`, else `none`. Labels are ignored by the frozen observer.

**Isolation scope (MEDIUM-2).** This is **local cooperative code hygiene only**: separate Python processes, `python3 -I`, sanitized env, fresh sandbox directories, and a self-installed open audit hook in the cooperative frozen observer. It is **not OS confinement** (no namespaces, seccomp, container, MAC, or separate uid). Timestamps and commitment ordering are local wall-clock/filesystem evidence only, with **no third-party timestamping/transparency log**. Labels remain public in the bundle and are ignored by the frozen observer; A5 certifies its label-invariance, not that labels are hidden.

## Results (official repaired eval run, n=144; predictions/features identical to pre-repair run)

Re-running with the fresh salt changed only bundle order/public_ids/truth public_id keys; aligning old and new truth by the 144 unique seeds gives **0 differences** in predicted dimension and all features, and the old and new evaluation numeric fields are identical (apart from added repair fields/descriptions).

| Metric | Observed |
|---|---:|
| 3-way accuracy / balanced accuracy | **1.0000 / 1.0000** (144/144; Wilson 95% [0.9740, 1.0000], i.i.d.-only/illustrative) |
| 1D-vs-2D accuracy | **96/96 = 1.0000** |
| Negative control recall (`none`) | **48/48 = 1.0000** (Wilson 95% [0.9259, 1.0000], i.i.d.-only/illustrative); false geometry **0/48 = 0.0** |
| Block A / Block B balanced accuracy | 1.0000 / 1.0000 (P2 guaranteed by label-invariance) |
| Matched global count/degree nearest-centroid baseline balanced accuracy | 0.3333 (32/32 groups with identical matched features) |
| `m2` 1D / 2D / control | exactly 9.0 / ∈{11,12,13} (mean 12.31) / mean 19.29, min 16.32 |
| `m3` 1D / 2D / control | exactly 13.0 / mean 20.94 (17–25) / mean 33.91 |
| `cone_exponent` median 1D / 2D / control | 1.5912 / 1.8526 / 2.0300 |
| Naive power-law rule (`slope ≤ 1.65 → 1D else 2D`) on controls | **48/48 assigned 2D = 1.0000** |
| Slope AUC (2D vs control) | **0.171875** (2D slopes systematically below control slopes; not overlapping) |
| Slope AUC (1D vs 2D) | 0.0 |

Pre-registered P1, P2, P3, P4, P5 blind audits pass. **S1(iii) fails on both criteria** (see below); `prereg_all_checked_pass=false`. The repaired evaluation adds a two-sided overlap check `0.25 ≤ AUC ≤ 0.75`, which fails (`0.171875`); the frozen one-sided `AUC ≤ 0.75` check is retained for traceability but was a pre-registration design error (it passes extreme anti-overlap). We do **not** claim "8/9 S1 sub-checks pass" or treat the one-sided AUC as support for overlap. The surviving surprising result is the naive-classifier false-positive rate (**48/48 controls called `2D`**).

### Honest misses / corrections (bands unchanged after reveal)

1. **S1(iii) failed on both criteria (HIGH-2 repair):** predicted overlap: median `cone_exponent` difference ≤ 0.15 and AUC near 0.5. Observed: median difference **0.17747 > 0.15** (1.8526 vs 2.0300) and two-sided AUC **0.171875** far outside `[0.25, 0.75]` (strong evidence *against* overlap). The frozen one-sided `AUC ≤ 0.75` check passes only because it is non-informative; this is recorded as a pre-registration design error. Reported as failed, not repaired post hoc.
2. **Frozen-prereg drafting error (not a band miss):** PREREG P1 parenthetically wrote `(48/48)` for 1D-vs-2D while the eval geometry stratum has 96 examples (48 per class across both blocks); observed **96/96**. The `=1.000` band and threshold are unchanged; only the parenthetical count was mistyped. Preserved in the frozen prereg.
3. **Additional frozen-prereg errata recorded in addendum (MEDIUM-15):** 2D `m2` varies 11/12/13 across examples (constant within each example, not zero across-example variance); labels are public in the bundle and only ignored by the frozen observer; P4's double negative reads controls predicted `none` ≥ 43/48 and controls predicted `1D` ≤ 1.
4. Development plumbing (disjoint `dev` seeds) showed the same slope-difference miss before the official run; no threshold was changed after seeing eval or dev outcomes.

## Blind audit criteria A1–A6 (all passed; repaired protocol)

- **A1:** 0 forbidden metadata keys/tokens in 144 public fabrics; ids permutation/preds/schema valid; salt absent from public bundle.
- **A2:** sandbox before launch exactly `["observer.py","public_fabrics.json"]`; imports = `{json,math,os,sys}`; no forbidden strings; audit hook present; argv relative only; private truth dir mode `0o0` through official+audit observers; orchestrator and observer-process restricted-path probes all `PermissionError`; sandbox root outside `run_eval`, removed after run; private mode restored.
- **A3:** salt commitment and truth commitment before observer; salt reveal after all observers; prereveal commitment after observer+audits and before evaluator start; evaluator verified all hashes and ordering.
- **A4:** combined id/event/preds-order/bundle-order permutation audit predictions identical 144/144; independent verifier repeated a fresh permutation/order audit identical 144/144.
- **A5:** label-shuffle audit predictions identical 144/144 (observer label-invariant).
- **A6:** matched-global-count/degree baseline balanced accuracy 0.3333 ≤ 0.60; 32/32 groups identical on the matched feature vector.

## Files and commands

Lab files: `PREREGISTRATION.md` (unchanged), `PREREGISTRATION_REPAIR_ADDENDUM.md`, `generator.py`, `observer.py`, `evaluator.py`, `run_experiment.py`, `independent_verify.py`, `audit_blinding.py`, `tests/test_w6_g.py`, `README.md`; official run outputs in `run_eval/`.

Commands run (deterministic stdlib-only code; walls are local, nothing else running on the box attributed):

- `python3 -I run_experiment.py --split dev --outdir /tmp/w6g_dev_run` → exit 0 (plumbing; disjoint dev seeds)
- `python3 -I independent_verify.py /tmp/w6g_dev_run` → exit 0, `ok=true`
- `python3 -I run_experiment.py --split eval --outdir run_eval` → exit 0, wrote repaired official `run_eval/`
- `python3 -I independent_verify.py run_eval` → exit 0, `ok=true`, 57 checks; only false checks are the two expected S1(iii) criteria (`slope_median_diff_le_0.15`, `slope_auc_2d_vs_none_two_sided_overlap_0.25_0.75`), `metric_mismatches=[]`
- `python3 -m pytest -q` → 7 passed in 7.58s

## Limits

- Evidence is only for the 16 declared finite configurations × 3 families × 2 blocks (144 fabrics, 32 distinct geometry structures × 3 copies), `L≤49`, `T=5`; no unbounded-family or physical-spacetime extrapolation.
- `m2` is a causal-DAG statistic, not a continuum metric dimension; R² of cone-volume power laws is high (0.989–0.9997) for all classes, so power-law fit quality does not identify dimension.
- `ctrl_random` is a matched distributional negative-control class, not a universal "non-geometry"; thresholds were fixed from exact structural separation of the declared 1D/2D classes.
- The perfect 144/144 is a construction-level identifiability result on declared finite families, not general discovery skill; the load-bearing evidence is the matched-feature construction, the naive-exponent false-positive result, and the audited protocol.
- Isolation is local cooperative code hygiene, not OS confinement; timestamps are local only; labels are public and ignored; Wilson intervals are i.i.d.-only/illustrative on 32 distinct structures.
