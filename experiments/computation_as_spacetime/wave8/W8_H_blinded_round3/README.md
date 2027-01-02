# W8-H — Independent Blinded Discovery Round 3: object persistence under intervention vs exact matched-census / untyped-isomorphic replacement

*Experiment: `experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/`. Frozen pre-registration: `PREREGISTRATION.md`, SHA-256 `e8c1e30956b486a33172a531e7a308bddbcf782fa736773e7826064b0265d418`. Frozen calibration: `frozen_calibration.json`, SHA-256 `012d4fc85fd2af0619fc05084e88cc08daeb1b277180bf24119176cf8e80a79f`. Official artifacts in `run_eval/`. No prior-wave file modified; no commit.*

## Question and target hypothesis

From an anonymous finite **typed construction fabric** — event ids randomly permuted, anonymous unordered predecessor sets, emitted types `{0,1,2,3}`, and a publicly marked intervention event `e*` — is **object persistence under intervention** (a pre-damage type-2 token whose causal lineage reaches a post-damage type-2 token through the damaged event) recoverable, and is it determined by the untyped causal order or by the global radius-1 typed census?

**Answer (declared synthetic finite classes).** No for both: the persistent (`P`) and reattached-replacement (`R`) fabrics are **identical on the entire global radius-1 typed census** (counts, level-symbol, degrees, directed edge-type pairs) and are **isomorphic as untyped causal orders via an explicit bijection fixing `e*`** — yet their object-continuity truth differs. A second-order typed motif observer (2-path/star census, no `intervention_id`) recovers `P` vs `R` in ranking (paired AUC 1.0) with one honest threshold miss; the intervention-anchored typed observer recovers both classes perfectly (two-class BA 1.0, truth agreement 1.0 on `P`, `R`, `I`). Untyped and radius-1-census observers are exactly blind (paired AUC 0.5, identical predictions 48/48).

## Fresh unseen carrier (disjoint from W6-G / W7-H / prior lanes)

- **Typed layered construction fabric:** `W=10` lanes × `LEVELS=8` layers (`80` events), `90` edges. Lane 0 (object) and lane 1 (its structurally identical shadow) share the same seeded support parent in every layer, have in-degree 2 and out-degree 1; background lanes 2..9 carry `MERGES=6` seeded extra edges. Per-layer symbol totals are fixed `{0:2, 1:4, 2:2, 3:2}` (global histogram `0:16, 1:32, 2:16, 3:16`). The intervention layer `t* ∈ {2,3,4}` varies by source index; `e* = (lane 0, t*)` is marked publicly and forced to damaged type `3`.
- **`P_persist`:** lane 0 is type `2` except `e*` is `3`; the object lane continues (`d2(e*) = T − t* ∈ {3,4,5}`), continuity true.
- **`R_reattach`:** P's skeleton and symbols with ONE typed 2-switch at layer `t*`: the outgoing edges of `e*` (lane 0, type 3) and `b = (lane 1, t*)` (type 3) are exchanged. Node degrees, node symbols, per-level symbol census, global edge-type census and the **untyped causal order** are preserved: the explicit bijection swapping lanes `0↔1` above `t*` (identity ≤ `t*`, fixing `e*`) maps `E_R` onto `E_P`. Truth: `e*` has no type-2 descendant (`d2 = 0`), continuity false. Exactly 4 edges differ (symmetric-difference fraction `4/92 = 0.043478`).
- **`S_shuffle`** (value-shuffle null): P's skeleton, symbols shuffled within each layer (e* kept at 3); exact symbol/degree census, different edge-type census; mixed continuity truth (32/48).
- **`I_switch`** (random typed-switch null): P's skeleton with 6 random typed 2-switches among edges leaving layer `t*` (equal parent symbol), preserving the full radius-1 census exactly; mixed continuity truth (23/48).
- **Seeds/scale.** `SHA-256("W8H_BLINDED_ROUND3_V1|"+split+"|t"+t*+"|seedXXX")`; dev 30 sources × 4 = 120, eval 48 sources × 4 = 192 (48 per class; primary `{P,R,S}` = 144). **Effective sample:** 192 fabrics from **48 source skeletons** (P/R share skeleton+symbols; P/S share skeleton+symbol multiset; P/I share degrees+radius-1 census); not i.i.d.; Wilson intervals i.i.d.-only/illustrative.

## Frozen observers (`frozen_calibration.json`; fit on disjoint dev)

z-scored nearest-centroid over `{P,R,S}`; score `dist(R) − dist(P)`. Feature blocks: `U` untyped causal order (16); `C1` radius-1 typed census (64); `C2` 2-path + star typed motifs (128); `T` intervention-anchored typed provenance (38). Observers: `untyped` (U), `census1` (C1, also matched-census baseline), `motif2` (C2), `typed` (T).

## Official eval results (48 pairs, 192 fabrics)

| Result | Observed |
|---|---:|
| P continuity true / R continuity true | **48/48 / 0/48** |
| P `d2 = T−t*`; R `d2 = 0` | 48/48; 48/48; values P {3,4,5}, R {0} |
| P/R identical on n,m,level,symbol,degree,edge-type census | **48/48** |
| Explicit untyped isomorphism φ (`E_R → E_P`, fixes e*) | **48/48** |
| Typed invariant `typed_2to2` differs P vs R | **48/48** (median 37 vs 26) |
| P/I identical on full C1 census | **48/48** |
| P/S symbol+level+degree equal; edge-type differs | 48/48; 48/48 |
| P−R count of `2→3→2` 2-paths = 1 | **48/48** |
| `untyped` 3-way BA; P-vs-R/S/I BA; paired AUC P>R | 0.333; 0.500/0.500/0.500; **0.500** |
| `census1` 3-way BA; P-vs-R/S/I BA | 0.646 (recalls P .958, R 0, S .979); 0.500/0.969/0.500 |
| `census1` paired AUC P>R / P>I | **0.500 / 0.500** (same prediction 48/48, 48/48) |
| `motif2` 3-way BA; paired AUC P>R; P-vs-R BA | 0.833; **1.000**; **0.7917** (honest miss) |
| `motif2` P-vs-S/I BA; paired AUC P>S / P>I | 0.885 / 0.677; 0.688 / 0.781 |
| `typed` 3-way BA (recalls P/R/S) | **0.965** (1.000 / 1.000 / 0.896) |
| `typed` P-vs-R / S / I BA; paired AUC P>R / P>S | **1.000 / 1.000 / 0.760**; **1.000 / 1.000** |
| `typed` paired same-prediction P vs R | **0/48** |
| `typed` truth agreement P / R / I | **48/48 / 48/48 / 48/48** |
| Tail: `untyped`, `census1` three-way BA | 0.333 ≤ 0.40; 0.646 ≤ 0.75 |
| Continuity rates S / I (mixed truth) | 32/48 = 0.667 / 23/48 = 0.479 |
| `I` continuity-destruction rate (`d2=0`) | 25/48 = 0.521 (band [0.35,0.65]) |
| Edge symmetric-difference median | 4/92 = 0.043478 (4 edges, 48/48) |

**Primary verdicts:** 46/47 pre-registered checks pass; `prereg_all_checked_pass=false`. **Honest miss (preserved, no post-reveal repair):** `h5_motif2_PR_ba_ge_0.80` — `motif2` nearest-centroid two-class BA on P vs R is **0.7917 < 0.80** (dev 0.85), even though its paired ranking AUC is 1.0 and three-way BA 0.833; the nearest-centroid midpoint threshold misclassifies 20/96 pair-subset examples. All other H1–H9 checks pass (including `h5_motif2_PR_paired_auc_ge_0.95`, `h5_motif2_p2_232_diff_exact`, `h5_motif2_3way_ba_in_band`).

## Separate-process protocol and audits (official eval)

Fresh 16-byte `os.urandom` salt `7b8d4fc203228ddf9cfebfd325a60875` (SHA-256 `63c85d58966e6d83493f90213d819288145044657b5156cb6afefe7882abefd9`); true pre-observer commitment `run_eval/commitment/truth_commitment.json` written `2027-01-02T06:27:44.106116Z` (salt hash only) before observer start `06:27:44.154380Z`; official observer, permutation audit and public-id-relabel audit ran in separate temp sandboxes outside `run_eval`, private truth mode `0o0`, `python3 -I`, minimal env, relative argv, stdin restricted-path probes all `PermissionError`; salt revealed `06:27:45.273807Z` after all observers ended `06:27:45.223657Z`; pre-reveal prediction commitment persisted `06:27:45.278322Z` before evaluator start `06:27:45.279576Z`; evaluator `06:27:45.488981Z`; blinding audit `06:27:45.629128Z`. All six processes exit 0 with distinct PIDs (`976228, 976235, 976241, 976249, 976252, 976256`). Isolation is **local cooperative code hygiene only** (not OS confinement; timestamps local).

- **Blinding audit** (`run_eval/blinding_audit.json`, `ok=true`): with salt 192/192 public ids and 192/192 exact truth specs reconstructed; without secret legacy public-id matches 0/192, canonical-order class agreement 0.21875 (chance 0.25), exact spec matches 0/192; salt absent from public bundle and observer surfaces; schema/leak scan clean; permutation invariance 192/192; relabel invariance 192/192.
- **Independent verifier** (`run_eval/verification.json`, `ok=true`, **43 checks**, `failures=[]`, `metric_mismatches=[]`): **post-hoc verification output** of the post-eval fixed verifier, not output of the preregistered verifier. It recomputed hashes/ordering/schema/AST; salt reconstruction; deterministic generator replay (reuses `generator.py` — not an independent generator reconstruction); fresh permutation and relabel observer runs 192/192; independent C1/diagnostic recomputation; independent exact construction checks; independent headline metric and check-status recomputation.

**Verifier correction note (post-eval, verifier-only):** `PREREGISTRATION.md` line 67 records the preregistered `independent_verify.py` hash `362d53a1d17324e2967fe8f04a3092038f39c77ad0add9081cb7d352c68844c7`; after the official run two verifier-only bugs were corrected (fresh observer probe target passed as a relative path, and `all()` truthiness on non-empty status strings instead of comparing to `"pass"`), giving post-eval fixed hash `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`. No official `run_eval` public/truth/predictions/evaluation/blinding/commitment file was modified; `verification.json` was regenerated with the correction and is `ok=true` (43 checks, 0 failures, `metric_mismatches=[]`) but must be cited as **post-hoc**, not preregistered. The honest miss and generator-replay limitation stand; reason and behavioral diff are archived in `VERIFIER_HASH_DEVIATION.md`.

## Files and commands

Lab files: `PREREGISTRATION.md`, `frozen_calibration.json`, `generator.py`, `observer.py`, `calibrate.py`, `evaluator.py`, `run_experiment.py`, `audit_blinding.py`, `independent_verify.py`, `VERIFIER_HASH_DEVIATION.md`, `tests/test_w8h.py`, `README.md`; official outputs under `run_eval/` (`public/`, `private/`, `commitment/`, `evaluation/`, `audits/`, `predictions.json`, `observer_self_report.json`, `protocol_log.json`, `blinding_audit.json`, `verification.json`).

Chosen estimates of boundary-content vs proxy: load-bearing evidence is the exact untyped-isomorphic + radius-1-census-identical pair with different continuity truth, the explicit `2→3→2` second-order signal, the frozen-observer confusion structure, and the preserved honest miss. Counts of checks/tests/processes are audit evidence only. No theorem or lane count is claimed as progress.

## Key hashes

`PREREGISTRATION.md` `e8c1e309…65d418`; `frozen_calibration.json` `012d4fc8…e0a79f`; public `80628ddd…af916f2`; truth `9fb51fc4…f07fa854`; predictions `bdb3a402…0471df67`; evaluation `957c21de…5a0f4e39`; protocol log `7ad0f136…4942b419`; blinding audit `ba737518…bfcf17`; verification (post-hoc fixed verifier) `824276c3…a286e0`; `independent_verify.py` prereg-listed `362d53a1…8844c7`, current/post-eval `7d6f539b…ce8712`; `truth_commitment.json` `ccf159c0…1cfe99c8`; `salt_reveal.json` `9fb7b9e4…0fd4b2dc`; `prereveal_commitment.json` `ca046c46…262a33c`.

## Limits

Finite declared synthetic classes only (48 source skeletons × 4 derived fabrics, `W=10`, `LEVELS=8`, `t* ∈ {2,3,4}`); `P/R` are matched by construction; `R`, `S`, `I` are declared controls, not dynamical universes (`S`/`I` have mixed continuity truth); no proof that `R`/`S`/`I` are not realizable by some local rule; Wilson intervals i.i.d.-only; isolation is local cooperative code hygiene, timestamps local; generator replay reuses `generator.py`; no physical, curvature, quantum-gravity, agency, selection or novelty claim. Evidence labels in the lane note follow `manuscript_causal_fabric.md`.
