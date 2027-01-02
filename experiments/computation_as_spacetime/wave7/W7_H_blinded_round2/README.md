# W7-H — Independent Blinded Discovery Round 2: causal-order tomography under degree-matched rewiring

*Experiment: `experiments/computation_as_spacetime/wave7/W7_H_blinded_round2/`. Frozen pre-registration: `PREREGISTRATION.md`, SHA-256 `acd07fbbc6f7b759690928922a10992e0cb734dac62a66992da01d7df8b8c268`. Frozen calibration: `frozen_calibration.json`, SHA-256 `f6bfdd24cb758a7c373eab8b1007c6fdc85f05fd38046e9a40e12e264f8dfc8c`. Official artifacts in `run_eval/`. No prior file modified; no commit.*

## Question and target hypothesis

From an anonymous finite causal order alone — event ids randomly permuted, predecessor sets anonymous and unordered, no coordinates/class/seed/size/pair labels — do causal-order invariants and naive metric/power-law estimators distinguish genuine finite Minkowski causal sets from a **non-geometric control that is exactly degree-matched and cover-matched** and also presented as a transitively reduced Hasse DAG?

This targets a sharp W6-G/W5 hypothesis: in W6-G a causal-cone statistic separated matched layered families while a naive power-law exponent failed; here we test whether, on unseen finite causal sets, the Myrheim–Meyer causal-order dimension estimator and naive metric/power-law estimators survive exact degree matching and cover-preserving random rewiring. **Answer: they do not.** The null twins are statistically indistinguishable from their geometric sources on `d_mm`, `ball_exp`, `order_frac`, `m2`/`m3` and the W6-G-style `cone_exp`; the frozen structural observer retains only limited 4-way separability (balanced accuracy 0.75). Full details and honest band misses below.

## Fresh unseen universes (disjoint from W6-G/W5)

All fabrics are finite causal DAGs at `N ∈ {48, 64, 80}`; no W6-G ring/torus/totalistic family, seed or rule is used.

- **`G2`** (declared 1+1D Minkowski causal set): `N` points sampled uniformly in a 1+1D causal diamond (`u,v` uniform; `t=(u+v)/2`, `x=(u-v)/2`), strict causal order `t'-t > |x'-x|`; public fabric = Hasse (cover) DAG.
- **`G3`** (declared 2+1D Minkowski causal set): `N` points uniform in a 2+1D causal diamond (`t` density `∝ min(t,1-t)^2`, uniform spatial disk), order `t'-t > ||x'-x||_2`; public fabric = Hasse DAG.
- **`N2` / `N3`** (non-geometric null twins): from each `G2`/`G3` Hasse DAG, a deterministic Markov chain performs 2-switches that preserve every element's exact in-degree and out-degree and a fixed topological order and **accepts a switch only if the digraph remains transitively reduced (Hasse)**; target 100 accepted swaps. Each twin is verified non-isomorphic to its source by a poset-invariant difference (`order_frac`, `L`, `m2`, `m3`) and has the **exact same** `n_events`, edge count, full in/out/total degree histograms, source/sink counts and max in/out degree as its source. Eval: 48 source–null pairs (24 per geometry class; 8 seeds per class per N), 96 examples, 24 per 4-way class. **Effective sample size:** 96 distinct DAGs but 48 source–null pairs with paired dependence; this is not 96 i.i.d. trials. Wilson intervals are i.i.d.-only/illustrative.

## Frozen observers (all rules in `frozen_calibration.json`, fit on disjoint dev split)

Features: transitive closure; ordering fraction `r`; Myrheim–Meyer `d_mm` = inverse of `r(d)=Γ(d+1)Γ(d/2)/(2Γ(3d/2))`; longest chain `L`; exact-distance ancestor means `m_d` (d=1..5) in the public DAG; W6-G-style `cone_exp`; undirected ball-growth exponent `ball_exp` (OLS of `ln B_r` on `ln r`, r=1..4); mean distance; interval statistics `mean_inter`, `num_diamonds`; assortativity; degree histograms.

- **`O_metric`**: per-N dev geometric `ball_exp` band + midpoint threshold; outside band → `NONE`, else `G2`/`G3`.
- **`O_MM`**: per-N dev geometric `d_mm` band + midpoint threshold; outside band → `NONE`, else `G2`/`G3`.
- **`O_struct`**: per-N z-scored nearest centroid on dev-selected features `["d_mm","log1p_m3","log_L","log1p_num_diamonds_per_N","assort","log1p_mean_inter"]`; predicts `G2/G3/N2/N3`.
- **Metadata baseline**: nearest centroid on matched global count/degree vector; balanced accuracy 0.500 (chance) on eval.

## Separate-process protocol and audits (official eval)

Fresh 16-byte `os.urandom` salt (`b73a8c2018b295a5ab3617ab059b70e9`, SHA-256 `11b08307f70c97ca350e24b008eac6bb73c85a8716acbf796334ae8738c48c77`); the true pre-observer commitment is `run_eval/commitment/truth_commitment.json`, written `2027-01-02T05:05:56.821261Z` before observer start `05:05:56.837336Z` (contains the salt hash only—no salt). Official observer, permutation audit and public-id-relabel audit ran in separate temp sandboxes outside `run_eval`, private truth mode `0o0`, `python3 -I`, minimal env, relative argv, stdin-supplied restricted-path probes all `PermissionError`; salt revealed `05:05:59.482235Z` after all observers ended. **Naming clarification:** the file named `run_eval/commitment/prereveal_commitment.json` was written `05:05:59.483519Z`, i.e. after the salt reveal and before evaluator start `05:05:59.484872Z`; it is a **post-salt-reveal/pre-evaluator prediction commitment** (prediction/public/truth hashes and salt/truth commitment hashes), not a pre-salt commitment and not a leak. The filename and `format` string `w7h_prereveal_commitment_v1` are retained unchanged so the official hashed artifacts are not altered. Evaluator and blinding audit followed. Isolation is local cooperative code hygiene only (not OS confinement; timestamps local).

- Processes (all exit 0, distinct PIDs): generator `857038`, observer `857441`, audit permutation `857453`, audit public-id relabel `857465`, evaluator `857480`, blinding audit `857484`.
- Permutation invariance 96/96; public-id-relabel invariance 96/96; schema/leak scan clean; observer imports `{json,math,os,sys}`; blinding with salt 96/96 public ids and 96/96 exact truth records; without secret legacy public-id matches 0/96, exact legacy-order spec matches 1/96, canonical-order 0/96 (chance/unknown).
- Independent verifier `run_eval/verification.json`: **79 checks, `ok=true`, `failures=[]`, `metric_mismatches=[]`**; recomputed features/metrics and fresh permutation/relabel observer runs. The verifier **reuses `generator.py`** for deterministic replay, so its independence is recomputation/observer/protocol auditing only, **not** independent generator reconstruction.

## Official eval results (n=96, 48 pairs)

| Result | Observed |
|---|---:|
| `O_MM` geometric 2-class accuracy (G2 vs G3) | **43/48 = 0.8958** (band misses; see honest misses) |
| `O_MM` median `d_mm` G2 / G3 | **1.9665 / 3.0211** (declared 2 / 3) |
| `O_metric` geometric 2-class accuracy | **38/48 = 0.7917** (band misses) |
| `O_metric` null false-geometry rate (N2/N3) | 39/48 = **0.8125** (N2 0.7083, N3 0.9167) |
| `O_MM` null false-geometry rate (N2/N3) | 45/48 = **0.9375** (N2 1.0000, N3 0.8750) |
| Paired median `d_mm` shift (null − source) | **−0.00097** (abs median 0.0356) |
| `d_mm` source-vs-null AUC (G2 / G3) | **0.4479 / 0.5286** |
| `m3` source-vs-null AUC (G2 / G3) | **0.4505 / 0.5391** |
| `ball_exp` source-vs-null AUC (G2 / G3) | **0.4410 / 0.4688** |
| Paired median `ball_exp` shift (null − source) | **+0.0108** (abs median 0.0108) |
| `O_metric` / `O_MM` paired same-prediction rate | **0.8125 / 0.9792** |
| Median `ball_exp` G2 vs G3 at N=48/64/80 | 1.533 > 1.416; 1.691 > 1.534; 1.799 > 1.637 (inverted vs declared dim 2<3) |
| `O_struct` 4-way accuracy / balanced accuracy | **0.7500 / 0.7500**; recalls G2 0.833, G3 0.667, N2 0.792, N3 0.708 |
| Metadata baseline 4-way balanced accuracy | **0.5000** (chance) |
| Exact degree-matched pairs / non-isomorphism certificates | **48/48 / 48/48** |
| Median edge symmetric-difference fraction | **0.8210** |
| Paired `d_mm` null < source | 24/48 = 0.500 (no systematic direction) |
| Paired `m3` null > source | 27/48 = 0.5625 |
| Diagnostics: G2 `L` null<source; G2 / G3 `assort` null<source; `mean_inter` null<source | 0.9583; 1.0000 / 0.9167; 1.0000 (all diagnostic bands pass) |

**Primary hypothesis verdicts.** H3 (Myrheim–Meyer/local-ancestry blindness), H5 (limited structural separability), H6 (matched-control/protocol audits) **pass**; all secondary diagnostics pass. **Honest misses:** H1 and H4's `O_MM` geometric 2-class accuracy threshold (0.95) failed at **43/48 = 0.8958** because the dev min–max `d_mm` anomaly band rejected/relabeled 5 genuine geometric examples; H2's `O_metric` geometric accuracy threshold (0.85) failed at **38/48 = 0.7917** for the same anomaly-band reason. These misses are preserved unchanged: `prereg_all_checked_pass=false`; the surviving positive result is that both estimators are blind to degree-matched cover-preserving rewiring (`d_mm` and `ball_exp` source-vs-null AUCs in `[0.44, 0.53]`), and the surviving negative boundary is that 4-way separation by the frozen structural observer is only modest (BA 0.75), far from complete identifiability.

## Files and commands

Lab files: `PREREGISTRATION.md` (frozen), `frozen_calibration.json`, `generator.py`, `observer.py`, `calibrate.py`, `evaluator.py`, `run_experiment.py`, `audit_blinding.py`, `independent_verify.py`, `tests/test_w7h.py`, `README.md`; official outputs under `run_eval/` (`public/`, `private/`, `commitment/`, `evaluation/`, `audits/`, `predictions.json`, `protocol_log.json`, `blinding_audit.json`, `verification.json`).

Commands run:

```
cd experiments/computation_as_spacetime/wave7/W7_H_blinded_round2
python3 -I calibrate.py --out frozen_calibration.json          # dev calibration, exit 0 (~42 s)
python3 -I run_experiment.py --split dev --outdir /tmp/w7h_dev_run   # separate-process dev plumbing, exit 0
python3 -I independent_verify.py /tmp/w7h_dev_run              # returned ok=false on one audit-list bug (observer forbidden-string list flagged output class labels); fixed before official run
python3 -I run_experiment.py --split eval --outdir run_eval    # official eval, exit 0 (~31 s)
python3 -I independent_verify.py run_eval                      # exit 0, ok=true, 79 checks, metric_mismatches=[]
python3 -m pytest -q                                           # 6 passed (~56 s)
```

## Key hashes

`PREREGISTRATION.md` `acd07fbbc6f7b759690928922a10992e0cb734dac62a66992da01d7df8b8c268`; `frozen_calibration.json` `f6bfdd24cb758a7c373eab8b1007c6fdc85f05fd38046e9a40e12e264f8dfc8c`; public `f82db5aaa4d2a85d74a0aee0ed99cea47e92dafde3b6a60f5f61bb8cd100b0a9`; truth `edd060763df614567b6ca23842e0ad992c076ed7a678ae4e93c7e1b9e5795d4c`; predictions `cf716a2f2e79404c5919937ad242e9bcd789eaa8f998a78f2078231839b4fc00`; evaluation `847e3c01b3500232fe88f667db2b1d5c7d0b23af2ca24ce3d8f64695a701ed2e`; protocol log `ce7d30884aa0ea6d147d4179a6446a8f6944e9db0a64003a2e85d602f9158e1c`; blinding audit `951e1d0a4bb8142d5eb38dab1f017ae971b064a20424c6699b5dc634cf2ad222`; `truth_commitment.json` `3787e6ef5bcc19584a9a95cd7c63ae56c31f3bbac09602364a498ae37b3ea1f8`; `prereveal_commitment.json` `8fcc2bb0ec06c70f327c98dc03aeab448afc400435c21d551f3e8493aae45dde`; salt reveal `9e0d1b4758442f5dbbd19e73e8ea3f7d9ce33c48f92127814b7e66764937b6b3`. Verification `run_eval/verification.json`: original bytes `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c` (`verified_utc=2027-01-02T05:06:35.752782Z`); timestamp-only rewritten bytes `657c0242868f3f354c0662a83a7814797f6a8373574e43821c43ab81a708d7f7` (`verified_utc=2027-01-02T05:11:10.210864Z`); both `ok=true`, 79 checks, `failures=[]`, `metric_mismatches=[]`. The file in the tree at this correction pass hashes `5727d180…`; the adversarial/verification pass observed `657c0242…` after a verifier run; no official `run_eval` file was modified in this pass.

## Reporting nit

`run_eval/evaluation/evaluation.json` stores the pre-registration *path* in its `preregistration_sha256` reporting field (evaluator metadata typo) rather than the hash; the actual frozen pre-registration hash `acd07fbbc6f7b759690928922a10992e0cb734dac62a66992da01d7df8b8c268` is verified and recorded in `run_eval/protocol_log.json`, `run_eval/commitment/truth_commitment.json`, `run_eval/commitment/prereveal_commitment.json` and the evaluator's commitment verification. Naming nit: `truth_commitment.json` is the true pre-observer commitment; `prereveal_commitment.json` is the post-salt-reveal/pre-evaluator prediction commitment, not a leak. No protocol, threshold or result was changed.

## Limits

Finite declared classes only (`N ∈ {48,64,80}`, 48 eval pairs); `G2`/`G3` are synthetic finite causal-set classes, not physical spacetime dimension; `N2`/`N3` are degree- and cover-preserving random rewiring controls, not a proof that no Minkowski embedding exists; sprinklings are deterministic PRNG draws, not continuum limits; no unbounded-family, physical, quantum-gravity, curvature, agency, selection or novelty claim. Isolation is local cooperative code hygiene only; timestamps are local. Evidence labels in the lane note follow `manuscript_causal_fabric.md`.
