# W11-G — Blinded Round 6: self-maintenance in locally generated catalytic-rewrite worlds

Wave-11 lane W11-G. Lab for an independent, separate-process, pre-reveal-commitment blinded experiment on unseen constructive local worlds. The lane note is [`notes/computation_as_spacetime/wave11/W11-G_blinded_round6.md`](../../../../notes/computation_as_spacetime/wave11/W11-G_blinded_round6.md).

## Question

In an anonymous finite *catalytic-rewrite history* — event ids randomly permuted, anonymous unordered predecessor sets, emitted token types `{0,...,5}`, publicly marked focus `f*` — can an observer detect **self-maintenance through repair**: a damaged maintainer token (type 3) is restored to a type-2 maintainer by a repair event that consumes a type-4 template, where the template is *endogenous* (shares a strict type-2 common ancestor with the damaged token) rather than a foreign template from another maintainer lineage?

This targets the W11 constructive phenomenon in locally generated worlds: distinctions and roles maintained through local consumptive reactions, without a supplied clock, site lattice, lane/layer structure or external template oracle.

## Carrier and classes (new relative to W5–W10)

- Core local rewrite history: founder `o` (type 5) → three maintainers `p_i` (type 2); each `p_i` branches to damaged token `d_i` (type 3) and template `t_i` (type 4); repair `r_i` consumes `{d_i, t_{pi(i)}}` → type-2 maintainer; product `q_i` and identical typed maintenance tail. A seeded background rewrite history (22–30 events) is causally isolated.
- `C`: identity pairing `pi=id`; `f*=q_0` is self-maintained (template `t_0` shares maintainer ancestor `p_0` with `d_0`).
- `X`: one template transposition `(0 1)`; `f*`'s repair uses foreign template `t_1`; only common strict ancestor is founder `o` (type 5) → false.
- `S`: identity pairing + seeded core symbol transposition; preserves symbol histogram and degrees, breaks edge-type census; mixed truth.
- `M`: seeded uniform random permutation of the three templates; preserves symbol histogram, degrees, radius-1 typed census, second-order motifs and all-length typed walks vs C; mixed truth (`pi(0)=0` iff true, nominal 1/3).

Truth predicate: exists `r` in `anc(f*) union {f*}` with `sym[r]=2`, exactly two preds `d,t` with `sym[d]=3, sym[t]=4`, and a common strict ancestor `a` of `d,t` with `sym[a]=2`.

## Frozen observers and pre-registration

Feature blocks in `observer.py`: `U` (untyped order, 16), `C1` (radius-1 typed census, 58), `C2` (2-path + predecessor-pair + successor-pair motifs, 648), `F` (typed walk flow lengths 1..6, 222), `P_anc` (focused ancestor provenance, 25), `P_prov` (focused relational common-ancestor provenance, 34). Nearest-centroid models over `{C,X,S}` fit on disjoint dev seeds only and frozen in `frozen_calibration.json`.

`PREREGISTRATION.md` freezes all hypotheses, bands and the SHA-256 of every implementation file (including `independent_verify.py`) before the official eval run. See `PREREGISTRATION.md` for the full protocol and the `W11G_FROZEN_HASHES_BEGIN/END` block.

## Official artifacts (under `run_eval/`)

- `public/public_fabrics.json`, `private/truth_private.json`
- `commitment/truth_commitment.json` (persisted before observers; salt hash only), `commitment/salt_reveal.json`, `commitment/prereveal_commitment.json`
- `predictions.json`, `observer_self_report.json`
- `audits/permutation/`, `audits/public_id_relabel/`
- `protocol_log.json`, `blinding_audit.json`, `evaluation/evaluation.json`, `verification.json`

`run_eval/evaluation/evaluation.json`: 55 pre-registered checks; **54 pass, 1 honest miss** (`h3_census1_cx_exact_blind`, `census1` C/X two-class BA = 0.4375 outside the pre-registered `[0.45,0.55]` band, while paired same predictions 40/40 and paired AUC exactly 0.500); `prereg_all_checked_pass=false` preserved without post-reveal tuning. `run_eval/verification.json` is the output of the frozen preregistered verifier (`ok=true`, `n_checks=31`, `n_verified_checks=31`, `n_statuses_recomputed=55`, `evaluator_failures=["h3_census1_cx_exact_blind"]`, no `failures` key; `metric_mismatches=[]`, `status_mismatches=[]`). Verifier `ok=true` means protocol/status recomputation succeeded; it does not mean all 55 preregistered conditions passed. Effective independent units are 40 sources (160 derived worlds, not 160 i.i.d.). The `failures` field with `["h3_census1_cx_exact_blind"]` and `prereg_all_checked_pass=false` belongs to `run_eval/evaluation/evaluation.json` (54/55 checks pass). `run_eval/blinding_audit.json` `ok=true` (12/12 checks).

## Commands actually run

From this directory:

```
python3 -I calibrate.py --out frozen_calibration.json
python3 -m pytest -q
python3 -I run_experiment.py --split dev --outdir /tmp/w11g_dev_run --salt-hex 00112233445566778899aabbccddeeff
python3 -I independent_verify.py /tmp/w11g_dev_run
python3 -I run_experiment.py --split eval --outdir run_eval
python3 -I independent_verify.py run_eval
```

Do not rerun `independent_verify.py` against live `run_eval` unless intending to change `verification.json`'s `verified_utc`/hash; use a copy for audit-fix checks. Do not edit frozen implementation files after the official eval; update `PREREGISTRATION.md` hashes would invalidate the frozen commitment.

## Limits

Finite declared locally generated classes only (40 sources × 4 = 160 eval worlds; `tail_len in {1,2,3}`; background 22–30 events). C/X and C/M are matched by construction; exact results concern this declared carrier only. C/X are **not** untyped-isomorphic (ancestor/merge cone sizes differ; the untyped observer is not blind). 1-WL blindness is established for this declared contrast only, not as a general claim. Effective sample is 40 sources, not 160 i.i.d. trials. Isolation is local cooperative code hygiene, not OS confinement; timestamps are local wall-clock/filesystem. No physical, quantum-gravity, curvature, dimension, agency, selection or novelty claim is made.
