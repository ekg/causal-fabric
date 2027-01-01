# Evidence record — Round 2 Program C1

*Run date 2027-01-01 UTC. All files under
`experiments/spontaneous_organization/round2/c_autonomous_discovery/c1_rule_search/`
unless noted. Governing direction: `DIRECTION.md`; Round 2 program C
orientation. No audit loop.*

## 1. Artifact inventory and hashes

Hashes from `data/run_manifest.json` (SHA256):

| artifact | SHA256 |
|---|---|
| `prereg.json` | `05729bf26240e6e1463bc50d91a9f0426dec1f396ddd37c2ad09f542ab751293` |
| `generator.py` | `f8172ff0c1a5f288e7d563cb4d1651cf28159607e6f486d105cd5810877818b3` |
| `observer.py` | `0e9a5861052ea97a7472c253da81123f98165ffb760755b670c261e84c87d16f` |
| `evaluator.py` | `179a3b3132718296b5da7cfca985345561949e26fa0f76b7263a4bdfc5cf3765` |
| `data/public/worlds.json` | `b9d9b209d38b725958f144513b4d8c3bf03607e9040e6cdf184d3101c7fdf6c3` |
| `data/public/calibration.json` | `6657b33060dc208cf611303ef628ee59b20dc42d9e30f765aeaf2c9130390b47` |
| `data/private/hidden.json` | `1ecea9fc7218dacedb5caf81cb4ca6d01bcbd8e3c91955793fb6ca5dbc99a2ea` |
| `data/observer/predictions.json` | `ffd24610f7713a0fd642f65e97d9dd3f63dcaaf584f623a99328cc50de1947d4` |
| `data/observer/commitment.json` | `f2d8945adb5f3a9c1d6a9f464f6ac85857602e71551334c3d6f8ee9b471d84fc` |
| `data/evaluation/evaluation_report.json` | `c2cb494e6bb7b4169f41c7a714d2027cfa7be853ea83983d8bb2ce07a281ff29` |

Other artifacts: `README.md`, `REPORT.md`, `LITERATURE.md`, `claims.tsv`,
`dispositions.md`, `run_all.py`, `tests/test_c1_contract.py`,
`data/run_manifest.json`, `data/public/worlds.json`,
`data/public/calibration.json`, `data/private/hidden.json`,
`data/private/generator_validation.json`,
`data/observer/{predictions,commitment}.json`,
`data/evaluation/{evaluation_report.json,evaluation_summary.txt}`.

## 2. Commands and exact result lines

Run `python3 run_all.py` (from `c1_rule_search/`; ~28.7 s total):

1. `/bin/python3 generator.py` → rc 0, 0.146 s. Writes 360 rules, 36 G36,
   90 query rules, 6 controls, 1656 world cards (1080 train, 576 query),
   syntax violations row-sum 0, swap-equivariance 0; generator computes no
   dynamical outcomes (`dynamical_outcomes_computed_by_generator: false`).
2. `/bin/python3 observer.py --public-dir data/public --out-dir data/observer`
   → rc 0, 1.431 s. Reads public worlds/calibration only; calibration checks both
   `ok: true`; scored 576 query cards; commitment records
   `public_only: true`, `stdlib_only: true`.
3. `/bin/python3 generator.py` again → rc 0, 0.143 s; public worlds,
   calibration and private specification hashes identical.
4. `/bin/python3 observer.py ... --out-dir data/_observer_regen` → rc 0,
   1.425 s; `predictions.json` hash identical (`deterministic_regeneration_match:
   true`).
5. `/bin/python3 evaluator.py --private-file data/private/hidden.json
   --public-file data/public/worlds.json --predictions
   data/observer/predictions.json --out-dir data/evaluation --search-sizes
   4,5,6,7,8` → rc 0, 25.425 s.

Evaluator stdout (`data/evaluation/evaluation_summary.txt`):

```
Round2 C1 evaluator summary
public cards matched: 576
scored worlds: 576 exact worlds: 576
fields matched: 33408/33408 mismatches: 0
control constant0: PASS
control flipboth: PASS
control identity: PASS
control random_reset: PASS
control split_anti: PASS
control voter: PASS
```

`python3 -m pytest -q tests/test_c1_contract.py` → `4 passed in 0.05s`.

## 3. Key exact numbers

- **H360:** 360 rules (all distinct); G36 subset 36; complement-symmetric rules
  24 (G36 6); query held-out 90 rules (G36 7); controls 6.
- **Scoring:** 576 worlds × 58 fields = 33,408 exact fields; 33,408 matched;
  0 mismatches; 576/576 worlds exact.
- **Exact verification counters (`evaluation_report.exact_verification_stats`):**
  complete quotients 2,106; cycle quotients 2,106; complete complement
  lumpability checks 1,038; complete spatial-order-zero orbit checks 13,964.
- **Prevalence, n=6 (`iid_uniform`/`all0`):**
  - `K_6` iid: active-heterogeneous 284 (nonuniform 263, uniform-stationary 21),
    frozen-only 76; `K_6` all0: active-heterogeneous 262 (253/9), frozen-only
    98. Complete expected spatial order exactly `0/1` everywhere.
  - `C_6` iid: active-hetero pos/neg/zero 112/98/53; frozen-only 97 (31
    frozen-positive, 66 frozen-zero); nonuniform-active 242.
  - `C_6` all0: active pos/neg/zero 110/102/29; frozen-only 119 (26 frozen-
    positive, 93 frozen-zero); nonuniform-active 232.
  - Odd-cycle n=5,7 iid: active pos/neg/zero 131/98/55; frozen-only 76
    (10 pos, 66 zero). Complete all0 odd n=5,7: active 266/frozen 94 vs
    262/98 even n=4,6,8.
  - G36 n=6 `K_6` iid: active-hetero 23 (20 nonuniform, 3 uniform), frozen 13;
    `C_6` iid: active pos/neg/zero 7/4/9, frozen 7 pos/9 zero.
  - `active_homogeneous_positive` count = 0 in every n=4..8 fabric/init row.
- **Selected exact control profiles n=6 complete (see
  `control_exact_profiles` in report for all):**
  - identity iid: active 0, frozen heterogeneous 31/32, frozen homogeneous
    1/32, spatial 0, disagreement 1/2, TV 0; identity all0: frozen homogeneous
    1/1, TV 31/32.
  - random_reset iid: sink count 1, active-heterogeneous 1/1, TV 0, spatial 0,
    disagreement 1/2; same all0.
  - voter iid: sink count 1, frozen homogeneous 1/1, TV 31/32, disagreement 0.
  - split_anti cycle n=6: frozen heterogeneous 1/1, spatial 2/5; cycle n=5:
    active heterogeneous 1/1, spatial 1/5, macro-frozen 1/1; complete n=6:
    active heterogeneous 1/1, spatial 0, disagreement 5/9.
- **Representative discovered rule `H360:e0=1:e1=2:mix=1`:** n=6 complete
  active heterogeneous 1/1, spatial 0, expected disagreement `3499/8732`,
  heterogeneity mass `7533/8732`, TV `32979/69856`; cycle active
  heterogeneous 1/1, spatial `28803/1160243`, disagreement `70540/165749`,
  heterogeneity mass `143458/165749`, TV `2575765/5303968`.
- **Static frozen spatial example `H360:e0=0:e1=1:mix=2`:** cycle n=6 iid
  frozen-only, frozen heterogeneous 37/48, frozen homogeneous 11/48, expected
  spatial `7/144`, disagreement `53/144`, TV `23/32`; from all0 frozen
  homogeneous 1/1, spatial 0.

## 4. Literature primary-source evidence

Detailed citations/quotes/page numbers are in `LITERATURE.md`. Sources read:
Angluin et al. TR-1281/YALEU-DCS/TR-1281 (population protocols; §3.1 pp. 3–4,
Lemma 1 p. 4, Thm 2 p. 6, Thm 3 p. 6), Yamashita–Kameda TPDS 7(1):69–89 (1996),
DOI 10.1109/71.481599 (Def. 1 p. 6, Cor. 1 p. 9, Def. 2 p. 9, Prop. 3 p. 9,
Lemma 3 p. 10), Kemeny–Snell Ch. 6 §6.3 (Def. 6.3.1 p. 124, Thm 6.3.2 p. 124,
Thm 6.3.4 p. 126), Aldous–Fill Ch. 14 §14.4 (Prop. 14.19, §14.4.2 birth-death
rates), Langton Physica D 42:12–37 (1990), DOI 10.1016/0167-2789(90)90064-V,
Beauquier–Gradinariu–Johnen Distributed Computing 20(1):75–93 (2007), and
Kauffman 1969 metadata only ([A]). No novelty claim is made for pair-dynamics
phenomena; the exhaustive H360 prevalence + role-separated held-out prediction
run is not located in the reviewed literature.

## 5. Role separation and residual risks

Public leak check: no `rule_id`, `H360`, `control`, or `hidden` tokens in
`data/public/worlds.json`; public cards contain only `id`, `n`, `interaction`,
`event_law`, `alphabet`, `local_kernel`, `split` (`train`/`query`). Observer
imports only stdlib (`__future__, argparse, collections, fractions, hashlib,
itertools, json, math, pathlib, sys, typing`), forbidden hits empty. Prediction
commitment hash matches before evaluator produced truth.

Residual risks: single-worker mechanically role-separated (not independent
three-team human replication); supplied `K_n`/`C_n` interaction sets; finite
n≤8; binary Q={0,1} H360 pair kernels only; no decay/repair/role memory
or generated connectivity; no physical/quantum/gravity/agency claim.
