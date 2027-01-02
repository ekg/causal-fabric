# W10-H — Independent Blinded Discovery Round 5 lab

Deterministic stdlib separate-process blinded experiment for Wave 10 lane W10-H
(see `notes/computation_as_spacetime/wave10/W10-H_blinded_round5.md`).

**Carrier (new, disjoint from W5 / W6-G / W7-H / W8-H / W9-H):** finite
*turnover-assembly* DAGs on `N = 70 + 2*tail_len` events (`tail_len in {2,3,4}`),
types `{0,1,2,3,4}`, no lanes/layers/lattice/Minkowski embedding.  Four
untyped-isomorphic 5-event turnover arms have distinct typed profiles (repair
motif, wrong old-token type, missing decay sink, wrong template type); two
same-symbol products `f*`,`b*` have identical typed replacement tails; a seeded
irregular background assembly/decay DAG contributes census noise.  The marked
focus `f*` is public.  Truth predicate `repair_continuity(f*)`: a type-2
ancestor `r` with type-2 old token `d` and type-4 template `u` as predecessors,
where `d` has a type-0 decay child `v` **outside** `anc(f*) union {f*}`.

Classes: `C_closed` (repair true; `f*` gets motif arm 0 + decoy arm 1),
`X_swap` (single pairing swap of arms 0 and 2; repair false for `f*`, motif on
`b*`), `D_shuffle` (arm-profile permutation + non-endpoint symbol transposition
breaking the edge-type census; mixed truth), `M_switch` (K=2 random arm-target
pair swaps; preserves all census/walk invariants; mixed truth).  Dev 24 sources
x 4 = 96 fabrics; eval 40 sources x 4 = 160 fabrics (effective sample: 40
seeded skeletons).

## Files

- `PREREGISTRATION.md` — frozen pre-registration with machine-readable
  `W10H_FROZEN_HASHES_BEGIN/END` block (includes `independent_verify.py`).
- `frozen_calibration.json` — dev-fit z-scored nearest-centroid models.
- `generator.py`, `observer.py`, `calibrate.py`, `evaluator.py`,
  `run_experiment.py`, `audit_blinding.py`, `independent_verify.py`.
- `tests/test_w10h.py` — stdlib deterministic tests (`4 passed`).
- `run_eval/` — official unseen eval artifacts (fresh `os.urandom` salt
  `fe2cde54f620a6d5fb50d923463e62cd`, revealed after all observers exited).

## Commands

```bash
# dev calibration (disjoint dev split only)
python3 -I calibrate.py --out frozen_calibration.json

# official unseen eval: fresh 16-byte os.urandom salt, six separate processes
python3 -I run_experiment.py --split eval --outdir run_eval

# independent verifier (frozen before eval)
python3 -I independent_verify.py run_eval

# tests
python3 -m pytest -q          # 4 passed
```

## Frozen observer summary (official eval, 40 paired sources / 160 fabrics)

| Observer | 3-way BA | C/X paired AUC | C/X paired same | C/X BA | truth agree C/X/D/M |
|---|---:|---:|---:|---:|---|
| `untyped` (U) | 0.3333 | 0.500 | 40/40 | 0.500 | 1.000/0.000/0.300/0.600 |
| `census1` (C1) | 0.4333 | 0.500 | 40/40 | 0.500 | 0.675/0.325/0.575/0.725 |
| `motif2` (C2) | 0.4833 | 0.500 | 40/40 | 0.500 | 0.775/0.225/0.525/0.625 |
| `flow` (F) | 0.4083 | 0.500 | 40/40 | 0.500 | 0.725/0.275/0.550/0.625 |
| `anchor` (A) | 0.5750 | 0.500 | 40/40 | 0.500 | 1.000/0.000/0.525/0.225 |
| `ancprot` (P_anc) | 0.5667 | 0.500 | 40/40 | 0.500 | 1.000/0.000/0.500/0.225 |
| `turn` (T_turn) | **0.8583** | **1.000** | 0/40 | **1.000** | **1.000/1.000**/0.700/0.575 |

All **63/63** pre-registered evaluator check statuses pass
(`evaluation.json` `n_checks=63`, `n_passed=63`, `prereg_all_checked_pass=true`;
no honest misses). Independently verified: `run_eval/verification.json`
(`ok=true`; `n_checks=63`, `n_verified_checks=20` protocol/extra verifier
predicates, `n_statuses_recomputed=63`; `failures=[]`,
`metric_mismatches=[]`, `status_mismatches=[]`), `run_eval/blinding_audit.json`
(`ok=true`, salt reconstruction 160/160, legacy ids 0/160, order class
agreement 0.2875 chance 0.25, permutation and relabel identical 160/160).
The 63 pre-registered statuses are not 63 independent verifier predicates;
the verifier's own `checks` list has 20 entries.

## Official hashes (SHA-256)

- `PREREGISTRATION.md` `8d457d582929c595ab9793f11a9a1623c977b047c0763405175dc15148b2b2c8`
- `frozen_calibration.json` `52e256b9c4fdf5d2e5298d9359472330c0b6594173ec4e97e44cfe1621e4bfb9`
- `generator.py` `e160e923de709bbc511ffcd81f078167c67261ee13d85f4408c6ce539e4d4bd6`
- `observer.py` `9e76b4304bf5042ab59006917f881510a0b0ad7a1534a70f8b6cdc0cd6670698`
- `calibrate.py` `9557d525b4ac97f247b18feade2d5c0538f6d418336cc14ef9e3c31eaa298303`
- `evaluator.py` `1ceec8aeaea5f88e409af692c970e32dcd39d00e7b81147b481ba5fbf331f426`
- `run_experiment.py` `9d678c6a33e922a65165ebb2490efd470652dfcb6e2b63ce66ca9b476d511309`
- `audit_blinding.py` `6df6ff35e4c62eb70d0aa6715bb11f80527bfef81958614ccd9ca66a3446d6ec`
- `independent_verify.py` `be5db8d52fadf752c03ef1b56c1b5191907c082d411ad4ccebac3b15d66c6e59`
- `run_eval/public/public_fabrics.json` `e3d1ed61b5f56e90fbf1d6d9e1410bdb4bde6eaacd07572e546a68c04ee7b9d0`
- `run_eval/private/truth_private.json` `95f8c836b32039ba45a18b198f87caf5364fe722e9f0ce5f83355162fb9d052b`
- `run_eval/predictions.json` `5cddd0704690545ac00cec929a87cbffbae6fc55f234f94056765f7e3ebeb02a`
- `run_eval/evaluation/evaluation.json` `08078a8d64c30b5bc3c1c50ac2d685c3f1b26d08f61fe225bd88a015ef1aff74`
- `run_eval/verification.json` `0c77b35af705615e666f45f4fea5ec8fa930ad4e52a2bd4dd33c70e00ce10031`
- `run_eval/blinding_audit.json` `5a2ba94b79b07805aca988683366957bd91a749e7da8b6d78c4fc3defbcd180f`
- `run_eval/protocol_log.json` `66931603b90cacb8c0d832a075c48fd16a2da515437ffec209d0d456ea4ff9bd`

**Provenance notes (post-audit).** `run_eval/verification.json` is the restored
official 11:31 snapshot (`verified_utc=2027-01-02T11:31:30.867188Z`,
SHA-256 `0c77b35a…`); the earlier `fe9c74c9…` file was a timestamp-volatile
integration-time rerun caused by invoking `independent_verify.py` on live
`run_eval`, and is not part of the official record. Do not run
`independent_verify.py` directly on live `run_eval` (its report embeds
`verified_utc`); use a copy. `run_eval/protocol_log.json` embeds the absolute
root of the original isolated lane worktree in recorded command/cwd paths;
this is generation provenance only, all recorded hashes are unchanged and
root-independent, and reruns should use the repository-relative commands
above.

## Limits

Finite declared synthetic classes only; matched by construction; nulls are
declared controls, not dynamical trajectories; isolation is local cooperative
code hygiene only with local wall-clock timestamps; generator replay and fresh
observer runs reuse `generator.py`/`observer.py` (independence is
recomputation/metric/status/protocol auditing); effective sample is 40 paired
sources, not 160 i.i.d. trials; no physical, curvature, quantum-gravity,
agency, selection or novelty claim.
