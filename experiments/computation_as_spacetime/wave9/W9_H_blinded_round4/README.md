# W9-H — Independent Blinded Discovery Round 4: joint construction from two incomparable resource origins vs matched pairing swap and all-order flow blindness

*Experiment: `experiments/computation_as_spacetime/wave9/W9_H_blinded_round4/`. Frozen pre-registration: `PREREGISTRATION.md`, SHA-256 `f5887018f33ee3645c8182e848ac22271dc4b54fe0b7ef7f555bb8d56d23cbb6` (contains the exact frozen `independent_verify.py` hash `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68` before evaluation). Frozen calibration: `frozen_calibration.json`, SHA-256 `304f6e0280d6f613af0cb481c9dafe5c458120639a675e150f71567233928544`. Official artifacts in `run_eval/`. No prior-wave file modified; no commit.*

## Question and target hypothesis

From an anonymous finite **typed turnover production fabric** — event ids randomly permuted, anonymous unordered predecessor sets, emitted types `{0,...,5}`, and a publicly marked focus product `f*` — is **semantic joint construction** of `f*` from two incomparable prior resource origins of distinct types (one type-1 origin and one type-2 origin in `f*`'s causal past) recoverable? What can unrooted global statistics (untyped causal order, radius-1 typed census, second-order typed motifs, all-order typed walk flow census, shared-vocabulary 1-WL colour refinement) tell, and what can focused local anchors of bounded depth tell, compared with focused long-range provenance? This targets the sharp W9-A/W9 question: joint construction from >=2 incomparable prior resources in a non-monotone production carrier (token consumption, type-0 waste destruction, replacement chains), versus aggregate typed flow and shallow anchoring.

**Answer (declared synthetic finite classes).** In the declared carrier, `J_joint` and `Q_pair` (one pairing swap of two resource arms at the product layer) have the same `n, m`, degree vectors, symbol/level/edge-type censuses, an explicit untyped causal-order isomorphism fixing `f*`, identical 2-path and star-or typed motif censuses, and **identical full typed walk counts at every possible length 0..9** — yet opposite joint-construction truth at the marked focus (`J` true 40/40, `Q` false 40/40). Shared-vocabulary 1-WL distinguishes them (40/40; first iteration 3 on 27 pairs, 4 on 13 pairs), certifying that the unpointed typed graphs are non-isomorphic. The frozen observer hierarchy: `untyped`, `census1`, `motif2`, `flow` and `anchor2` are all exactly blind on J vs Q (paired same predictions 40/40, paired AUC 0.500, two-class BA 0.500); `anchor4` recovers for `t* in {3,4}` (paired AUC 1.000) but is exactly blind at `t*=5` (paired same 13/13, AUC 0.500); `prov` recovers J/Q exactly (paired AUC 1.000, two-class BA 1.000, truth agreement J/Q 40/40 each). The random typed-switch null `I` preserves all-order typed walk/motif censuses vs J 40/40 while carrying mixed truth. Three pre-registered checks miss honestly (68/71 pass, `prereg_all_checked_pass=false`), preserved unchanged below.

## Fresh unseen carrier (disjoint from W5 / W6-G / W7-H / W8-H)

- **Carrier:** typed turnover production fabric, `W=14` lanes x `LEVELS=9` layers (`126` events), types `{0,1,2,3,4,5}`, edges only level `t -> t+1`. Core: four resource arms (lanes 0..3, levels `0..t*-1`) with pairwise distinct typed profiles — arm 0 `[1,3...,1]`, arm 1 `[1,5...,1]`, arm 2 `[2,3...,2]`, arm 3 `[1,3...,2]` (decoy: type-2 endpoint, type-1 origin); each arm emits a type-0 waste token at a seeded decay level `d in {1..t*-2}` (lanes 6..9, level `d+1`, no successor: non-monotone token destruction); two type-4 products `f*=(lane 4, t*)` and shadow `b=(lane 5, t*)`, each followed by an identical alternating replacement chain `4,5,4,5,...` to level 8 (persistence through replacement); a seeded background turnover environment (20% base-continuation death, 4 seeded merges per level transition, seeded types) is causally isolated from the core and contributes global census noise. `t* in {3,4,5}` is selected by source index (`t* = 3 + idx mod 3`).
- **`J_joint`:** `f*` receives arms 0 and 2 (type-1 and type-2 origins); `b` receives arms 1 and 3. Truth: joint true.
- **`Q_pair`:** J's skeleton and symbols with ONE pairing swap of arms 2 and 3: `f*` receives arms 0 and 3 (both type-1 origins; the type-2 origin is present but paired to `b`); `b` receives arms 1 and 2. Truth: joint false.
- **`S_shuffle`:** J's skeleton with symbols permuted among the four arm events at each arm level `0..t*-1` (retry until edge-type census differs). Preserves symbol/level/degree census and degree-by-symbol sums; breaks typed profiles and edge-type census; joint truth 21/40.
- **`I_switch`:** J's skeleton and symbols with `K=3` random typed pairing switches among the four product-input edges (same-symbol parent pair arm0/arm1 or arm2/arm3; targets `f*`/`b` both type 4). Preserves every symbol and degree, full radius-1 typed census, 2-path/star census and full typed walk census; joint truth 32/40 (joint-false 8/40).
- **Seeds/scale.** `SHA-256("W9H_BLINDED_ROUND4_V1|"+split+"|t"+t*+"|seedXXX")[:16]`; dev 24 sources x 4 = 96, eval 40 sources x 4 = 160 (40 per class; primary `{J,Q,S}` = 120). **Effective sample:** 160 fabrics deterministically derived from **40 source skeletons**; J/Q share skeleton+symbols; J/S share skeleton and arm-level symbol multiset; J/I share skeleton, symbols, untyped graph and all-order typed walk census. Not 160 i.i.d. trials; Wilson intervals i.i.d.-only; independent units are 40 sources.

## Frozen observers (`frozen_calibration.json`; fit on disjoint dev)

z-scored nearest-centroid over dev `{J,Q,S}`; score `dist(Q) - dist(J)`. Feature blocks: `U` untyped causal order (16); `C1` radius-1 typed census (112); `C2` 2-path + star-or typed motifs (432); `F` global typed walk flow `(length 1..5, start sym, end sym)` + totals (185); `A2`/`A4` focused causal-depth ancestor/descendant symbol histograms depth 1..2 / 1..4 (31 / 59); `P` focused provenance: focus symbol/degrees, parent/child/ancestor/descendant/source-ancestor symbol histograms, counts, incomparable distinct-symbol source-ancestor pairs, longest chain to focus, replacement-persistence indicator (39). Observers: `untyped` (U), `census1` (C1), `motif2` (C2), `flow` (F), `anchor2` (A2), `anchor4` (A4), `prov` (P).

## Official eval results (40 pairs, 160 fabrics, 120 primary)

| Result | Observed |
|---|---:|
| J joint true / Q joint true | **40/40 / 0/40** |
| persist true J/Q | 40/40 / 40/40 |
| J/Q identical degree vectors, n,m, level/symbol/edge-type census | **40/40** |
| Explicit untyped isomorphism tau (arms 2<->3 + waste, fixing f*) | **40/40** |
| J/Q identical 2-path / star-or typed motif censuses | **40/40 / 40/40** |
| J/Q identical full typed walk counts lengths 0..9 | **40/40** |
| Shared-vocabulary 1-WL distinguishes J/Q | **40/40** (iter 3: 27, iter 4: 13) |
| Anchor depth `t*-1` identical / depth `t*` differs | **40/40 / 40/40** |
| Exactly 4 edges differ J/Q; median symmetric-difference fraction | 40/40; **0.033333** |
| S preserves symbol/level/degree census / breaks edge-type census | 40/40 / 40/40 |
| I preserves radius-1 / p2+star / full walk census vs J | **40/40 / 40/40 / 40/40** |
| Observer U/C1/C2/F feature blocks identical J vs I | **40/40** |
| Joint truth rates S / I | 21/40 = 0.525 / 32/40 = 0.80 (I joint-false 8/40 = 0.20) |

**Frozen observers (eval).**

| Observer | 3-way BA (J/Q/S recalls) | J-vs-Q BA / S BA / I BA | J-vs-Q paired AUC / S / I | J-vs-Q paired same | truth J / Q / I |
|---|---:|---:|---:|---:|---:|
| `untyped` | 0.333 (1.00 / 0.00 / 0.00) | 0.500 / 0.500 / 0.500 | **0.500** / 0.500 / 0.500 | **40/40** | 1.00 / 0.00 / 0.80 |
| `census1` | 0.433 (0.55 / 0.00 / 0.75) | 0.500 / 0.650 / 0.500 | **0.500** / 0.500 / 0.500 | **40/40** | 0.55 / 0.45 / 0.50 |
| `motif2` | 0.567 (0.825 / 0.00 / 0.875) | 0.500 / 0.850 / 0.500 | **0.500** / 0.500 / 0.500 | **40/40** | 0.825 / 0.175 / 0.675 |
| `flow` | 0.492 (0.70 / 0.00 / 0.775) | 0.500 / 0.7375 / 0.500 | **0.500** / 0.500 / 0.500 | **40/40** | 0.70 / 0.30 / 0.60 |
| `anchor2` | 0.475 (1.00 / 0.00 / 0.425) | 0.500 / 0.7125 / 0.900 | **0.500** / 0.500 / 0.500 | **40/40** | 1.00 / 0.00 / 0.00 |
| `anchor4` | 0.783 (0.675 / 1.00 / 0.675) | **0.8375** / 0.775 / 0.8375 | **0.8375** / 0.6625 / 0.5125 | 13/40 | 0.675 / 1.00 / 0.20 |
| `prov` | **0.767** (1.00 / 1.00 / 0.30) | **1.000** / 0.7875 / 0.8625 | **1.000** / 0.700 / 0.450 | **0/40** | **1.00 / 1.00 / 0.475** |

Per `t*` J/Q for `anchor4`: `t*=3` (n=14) acc J/Q 1.00/1.00, AUC 1.000, BA 1.000; `t*=4` (n=13) 1.00/1.00, AUC 1.000, BA 1.000; `t*=5` (n=13) 0.00/1.00, paired same 13/13, AUC 0.500, BA 0.500.

**Primary verdicts.** 68/71 pre-registered checks pass; `prereg_all_checked_pass=false`. **Three honest misses (preserved, no post-reveal repair):**
1. `h6_I_joint_false_rate_band` — I joint-false rate **8/40 = 0.20 < 0.30** (band `[0.30,0.70]`). The declared parity mechanism has theoretical false probability 0.5 under uniform group picks; the deterministic SHA-256-derived seeds drew 8/40 odd sym2 toggles (two-sided exact binomial p ≈ 1.8e-4 under an i.i.d. parity assumption; 40 deterministic seeds are not i.i.d. trials). Not re-seeded.
2. `h6_prov_I_truth_agreement_band` — `prov` truth agreement on I **19/40 = 0.475 < 0.55** (band `[0.55,0.85]`). The 39-feature nearest-centroid provenance observer is not equivalent to the source-origin predicate: on truth-true I cases produced by sym1-only switches, `f*` attaches to arm 1 whose intermediate symbols are type 5 (absent in J's `f*` past), shifting the vector away from the J centroid.
3. `s4b_prov_I_truth_band` — risky prediction S4b, same observed **0.475**.

All other H1–H8 and S1–S4 checks pass, including S1 (all-order flow blindness), S2 (anchor-depth threshold), S3 (1-WL recovery), S4a (`prov` 3-way BA 0.7667 in `[0.72,0.92]`), S4c (`anchor4` overall J/Q BA 0.8375 in `[0.72,0.92]`).

## Separate-process protocol, commitments, frozen verifier, audits (official eval)

Fresh 16-byte `os.urandom` salt `d2d44b94ad2d6eb09463ffdd0cee0e02` (SHA-256 `6c83454f6ac90607095c3bbc9ec4810dbe32f70f6bafc0a0c9044832e883d14f`); true pre-observer commitment `run_eval/commitment/truth_commitment.json` written `2027-01-02T07:45:08.755588Z` (salt hash + preregistered verifier hash only) before observer start `07:45:08.819990Z`; official observer, permutation audit and public-id-relabel audit each ran in a fresh temp sandbox outside `run_eval` with exactly `{observer.py, frozen_calibration.json, public_fabrics.json}`, `python3 -I`, minimal env, relative argv, private truth dir mode `0o0` through all observers; orchestrator and all three observer restricted-path probes returned `PermissionError`; salt revealed `07:45:10.689524Z` after all observers ended `07:45:10.561179Z`; pre-reveal prediction commitment persisted `07:45:10.698138Z` before evaluator start `07:45:10.752532Z`; evaluator end `07:45:11.276087Z`; blinding audit end `07:45:11.516293Z`. All six processes exit 0 with distinct PIDs (`1103214` generator, `1103224` observer, `1103233` permutation audit, `1103247` relabel audit, `1103255` evaluator, `1103262` blinding audit). Isolation is **local cooperative code hygiene only** (not OS confinement); timestamps are local wall-clock/filesystem only.

- **Frozen-before-evaluation verifier discipline.** `PREREGISTRATION.md` contains a machine-readable `W9H_FROZEN_HASHES` block fixing the SHA-256 of all implementation files **including `independent_verify.py`** (`8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68`) before the official eval. `run_experiment.py` aborted-refuses unless every hash matches; `truth_commitment.json`, `prereveal_commitment.json`, `protocol_log.json` and `evaluation.json` record the verifier hash; `independent_verify.py` checks its own hash equals the preregistered and committed hash. No frozen file was edited after the official eval started; unlike W8-H, there is **no post-eval verifier change** and `run_eval/verification.json` is the output of the preregistered verifier.
- **Blinding audit** (`run_eval/blinding_audit.json`, SHA-256 `720ba66e…bb234c7d`, `ok=true`, 10 checks): with salt 160/160 public ids and 160/160 truth specs reconstructed; without secret legacy public-id matches 0/160, canonical-order class agreement 0.21875 (chance 0.25), exact spec matches 1/160; salt absent from public bundle and observer surfaces; schema/leak scan clean; permutation invariance 160/160; relabel invariance 160/160.
- **Independent verifier** (`run_eval/verification.json`, SHA-256 `f7a30a6a…d10dd168`, `ok=true`, **38 checks**, `failures=[]`, `metric_mismatches=[]`): independently re-verified frozen hashes (including its own prereg hash), commitment/reveal ordering, salt reconstruction, schema/AST audits, deterministic generator replay (reuses `generator.py` — not an independent generator reconstruction), fresh permutation and relabel observer runs 160/160, independent C1/provenance diagnostics, exact construction checks (untyped iso, p2/star/full walks, 1-WL, anchors), all 71 evaluator check statuses and headline metrics.

## Files and commands

Lab files: `PREREGISTRATION.md`, `frozen_calibration.json`, `generator.py`, `observer.py`, `calibrate.py`, `evaluator.py`, `run_experiment.py`, `audit_blinding.py`, `independent_verify.py`, `tests/test_w9h.py`, `README.md`; official outputs under `run_eval/` (`public/`, `private/`, `commitment/`, `evaluation/`, `audits/`, `predictions.json`, `observer_self_report.json`, `protocol_log.json`, `blinding_audit.json`, `verification.json`).

Commands actually run (see the lane note for the full list): `python3 -I calibrate.py --out frozen_calibration.json`; dev protocol `python3 -I run_experiment.py --split dev --outdir /tmp/w9h_dev_run --salt-hex 00112233445566778899aabbccddeeff` and `python3 -I independent_verify.py /tmp/w9h_dev_run`; `python3 -m pytest -q` (**5 passed**); official `python3 -I run_experiment.py --split eval --outdir run_eval` (fresh `os.urandom` salt); `python3 -I independent_verify.py run_eval` (`ok=true`, 38 checks); post-eval `python3 -m pytest -q` (**5 passed**). No commit; no staged files.

## Key hashes

`PREREGISTRATION.md` `f5887018…6d23cbb6`; `frozen_calibration.json` `304f6e02…33928544`; public `cc4afbe7…0469bdcf`; truth `5441f0d1…1699aa00`; predictions `d84f6fed…00adb89a`; evaluation `64d34e46…4c13ec6a`; protocol log `570098c3…4bb65166`; blinding audit `720ba66e…bb234c7d`; verification `f7a30a6a…d10dd168`; `truth_commitment.json` `f131227c…22179681`; `salt_reveal.json` `8eefe668…3f7c9a45`; `prereveal_commitment.json` `56533bd8…98f73dd2`. Frozen implementation hashes: generator `c90b4936…b405d5e4`; observer `a1ce53ed…4f5eab71`; calibrate `def7eec4…9df329bf`; evaluator `a0ee1d56…4dff030a`; run_experiment `9ce0c211…9c1abac2`; audit_blinding `82249ea8…a412dcc7`; independent_verify `8b7b0d84…0ba60a68`.

## Limits

Finite declared synthetic classes only (40 source skeletons x 4 derived fabrics, `W=14`, `LEVELS=9`, `t* in {3,4,5}`); core/background are causally isolated by construction; `J/Q` are matched by construction; `S`/`I` are declared controls, not dynamical universes (S joint 21/40, I joint 32/40; no claim that `Q`/`S`/`I` lack a local-rule realization); effective sample is 40 sources, not 160 i.i.d.; Wilson intervals i.i.d.-only; isolation is local cooperative code hygiene, timestamps local; deterministic replay reuses `generator.py`/`observer.py`; no physical, curvature, quantum-gravity, agency, selection or novelty claim. Evidence labels in the lane note follow `manuscript_causal_fabric.md`.
