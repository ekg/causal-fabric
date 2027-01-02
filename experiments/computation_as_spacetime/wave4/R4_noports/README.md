# R4 — Blinded Reconstruction Without Supplied Port Order (Wave 4)

*Experiment: `experiments/computation_as_spacetime/wave4/R4_noports/`. Pre-registration written before evaluation (`PREREGISTRATION.md`, SHA-256 `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd`). No commit.*

## Protocol correction (Wave-6 audit)

An independent audit found that the original Wave-4 `run_experiment.py` imported `generator`, both observers and `evaluator` in one process and generated truth, predicted and evaluated without a separate observer process or pre-reveal commitment. The driver is now a separate-process orchestrator (see `notes/computation_as_spacetime/wave6/R4_PROTOCOL_CORRECTION.md` and `protocol_log.json`):

- `stage_generate.py` runs in a fresh Python subprocess and writes public fabrics only under `PUBLIC/` and truth/mapping only under `PRIVATE/`.
- Each observer runs in its own temporary sandbox containing only a copy of `observer.py` (or `observer_ordered.py`) and public JSON files named by opaque tokens; the stdlib-only `observer_sandbox_runner.py` harness runs from an ephemeral directory outside the sandbox. No truth, private path, generator or example_id metadata is passed. Each writes `predictions.json` inside its sandbox.
- The orchestrator maps opaque tokens back to example_ids, writes the canonical `protocol_artifacts/predictions.json` bundle and persists its SHA-256 commitment to `protocol_artifacts/commitment.json` **before** launching the evaluator.
- `stage_evaluate.py` runs in a fresh subprocess, verifies the predictions SHA-256/size and that the commitment file predates its own process start, and only then reads `PRIVATE/truth.json`, computes the frozen metrics and writes `protocol_artifacts/evaluation_attestation.json`.

The correction changes no dataset, seeds, observer code (`observer.py`, `observer_ordered.py`), generator (`generator.py`), evaluator (`evaluator.py`) or pre-registration (`PREREGISTRATION.md`) — all are byte-identical to Wave 4. `results.json` was regenerated through the separate-process pipeline and is **byte-identical** to the original Wave-4 file (SHA-256 `61b20f05bb0c339cca2b802cb20ab6d54ded29191098d3b003a3924071750d59`), so every result number below is unchanged. `protocol_log.json` records exact stage commands/argv, return codes, timestamps, file hashes, observed sandbox contents, isolation checks and `generate -> predict -> commit -> reveal -> evaluate` order checks.

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

- **Conceptual question.** Wave-2 L5 and Wave-3 R2 supplied an **ordered local predecessor interface** (port slots: left/center/right; self/partner). R4 removes it: each non-initial event's `preds` is serialized as an **anonymous unordered set** (randomly permuted list whose order carries no semantics). What is still reconstructible about effective dependency arity, persistent objects, dimension class and temporal-arrow identifiability — and what *provably cannot* be reconstructed from the supplied encoding?
- **Alternatives / assumptions.** Supplied ordering was a strong interface, not local physics. Ground truth remains rule-level essential arity; R4 adds a rule-symmetry flag (`positional_rule`) and an exact unordered-orbit consistency diagnostic (which symmetric functions of the anonymous predecessor multiset are consistent with every realized transition). The same held-out seeds are also run as an ordered-port reference block with the frozen R2 observer, isolating the effect of removing order. Three rule families + two asynchronous/reversing families; six orbits; larger fabrics (CA `N=16,T=8`, async `N=16,steps=96`, swap up to 208 events); 22 controls. Object features use no port order, so object prediction is a pre-registered invariance control.
- **Advance / boundary / failure.** Advance: a preregistered, larger-n, held-out-seed replication that removes port order, with an exact encoding-level non-identifiability diagnostic, random-guessing baselines and three permutation leak checks. Boundary: symmetric rules are reconstructible from the anonymous multiset (107/107 = 1.0000 on the symmetric-identifiable subset), while 161/380 localized core examples admit **no consistent symmetric function at all** and are reported unresolved (0.0 accuracy, 1.0 unresolved rate); ordered-reference replication localized arity misses its 0.80 band at 0.7684; the predicted ≥50% loss of ordered-`directional` truth is 0.3862. Failure avoided: no threshold tuning, no metadata/text leak, no promotion of object or arrow accuracy as skill where the target is prevalence- or definition-dominated.
- **Avoiding proxy progress.** Accuracy is not treated as progress. The load-bearing results are the exact anonymous-port identifiability boundary, the object-invariance control, the ordered-vs-unordered truth transitions, and the explicit misses.
- **Unresolved.** Whether a partially ordered (poset) port abstraction recovers more than both extremes; richer schedules; object truth still generator-threshold-relative; dimension truth is declared family class and prevalence-dominated.

## Frozen R4 design (evaluated once; protocol re-executed 2027-01-02 without changing results)

- **Held-out seeds:** structured masters `98001–98004`; controls `98101–98114`, `98201–98212`; disjoint from R2 (`96xxx/97xxx`) and L5 (`91xxx–93xxx`).
- **Larger fabrics / richer orbits:** CA `N=16,T=8` (144 events); async/constraint `N=16,steps=96` (112 events); async swap 208 events. Six orbits: `uniform, single, two, three, sparse, alternating`.
- **Families (21 rules):** CA {0,204,170,90,60,150,110}; async {set1,toggle,xor_pair,and_pair,maj3,xor3}; constraint {const_set1,copy_left,xor_sides,and_sides,majority,xor_all}; reversing {reversible pair-swap CA, asynchronous pair-swap}.
- **Blocks:** main `noports` 504 structured + 22 controls = **526**; ordered-port reference **504** (same structured seeds, ordered `preds`, frozen R2 observer). **All 1030.**
- **Public schema v2:** `{"format": "unlabelled_local_fabric_v2_anonymous", "events": [{"id", "label", "preds"}]}`; ids and per-event `preds` lists randomly permuted; no family/rule/seed/orbit/rank/port/truth field.
- **Observer:** order-free — forms every key from `(degree, sorted pred labels)` or `(degree, sorted succ labels)`; symmetric-function arity estimator; object/dimension/arrow decision lists parallel to R2.

## Primary results (main noports n=526; localized core n=380)

| Target | Main noports accuracy (Wilson 95% CI) | Localized core n=380 |
|---|---:|---:|
| Effective arity | 0.2909 [0.2537, 0.3311] | **0.3553** [0.3088, 0.4046] |
| Object present | 0.8821 (balanced 0.8789) [0.8518, 0.9070] | 0.8421 [0.8020, 0.8753] |
| Dimension | 0.8270 [0.7923, 0.8569] | 0.7947 [0.7513, 0.8323] |
| Arrow | 0.9943 [0.9834, 0.9981] | 0.9921 [0.9770, 0.9973] |

### What is reconstructible and what provably is not (P1, P2, P10)

- **Symmetric-identifiable arity:** 107/107 = **1.0000** [0.9653, 1.0000] (P1 pass). Symmetric rules (const, rule 150, set1, maj3, xor3, majority, xor_all) survive anonymous ports; symmetric-class localized arity 0.8187 (n=160).
- **No consistent symmetric function exists:** **161/380 = 0.4237** of localized core examples (all positional rules whose realized multiset transitions conflict). Observer arity accuracy **0.0**, unresolved rate **1.0000** (P2 pass). Positional-class localized arity 0.0182 (n=220).
- **Positional–consistent overlap:** 220 localized examples use a positional rule, but only 161 are realized-inconsistent; 59 remain consistent with some symmetric function on the realized orbit — non-identifiability is **orbit-dependent**, not merely rule-syntactic.
- **Encoding non-identifiability (P10):** ordered-`directional` truth lost to `none`/`ambiguous` = **129/334 = 0.3862** of localized core; full localized transition table `directional→directional` 205, `directional→none` 129, `ambiguous→ambiguous` 14, `ambiguous→none` 32. Unordered arrow truth counts: `directional` 205, `ambiguous` 14, `none` 161.

## Ordered-port reference and direct comparison (504 structured, same seeds)

| Metric | noports | ordered reference |
|---|---:|---:|
| Overall arity | 0.2909 | 0.6905 |
| Localized-core arity | 0.3553 | **0.7684** [0.7234, 0.8080] |
| Localized dimension | 0.7947 | 1.0000 [0.9900, 1.0000] |
| Localized arrow | 0.9921 | 0.9553 [0.9295, 0.9719] |
| Object localized | 0.8421 | 0.8421 |

- Ordered identifiability split (localized core): `orbit_identifiable` **180/180 = 1.0000**; `underdetermined` **112/200 = 0.5600**; pooled 0.7684.
- Prediction agreement noports vs ordered observer on all 504 structured: object **1.0000** (order-free invariant, P4 pass), dimension 0.8194, arrow 0.5992, arity 0.5377.

## Pre-registered predictions: passes and misses

**Passed:** P1 (1.0000 ≥ 0.80); P2 (0.0 ≤ 0.15, unresolved 1.0 ≥ 0.85); P4 (object agreement 1.0000; localized object 0.8421 ≥ 0.70); P5 (symmetric-consistent localized dimension 1.0000 ≥ 0.80; overall noports dimension reported without skill claim); P6 main band (localized arrow 0.9921 ≥ 0.85); P7 baselines (symmetric-identifiable arity 1.0000 vs label-prior 95% [0.5140, 0.6636], uniform [0.1308, 0.2804], p=0.001, majority 0.7009; localized object 0.8421 vs majority 0.6737, label-prior [0.4947, 0.5895], p=0.001); P8 blinding (0 forbidden metadata, 0 text leaks, id/event-order/preds-order invariance 1.0000, label-shuffle arity 0.0 ≤ 0.35); P9 controls (period-2 6/6 all; duplication object/dim/arrow 4/4, arity 0/4; noise false arity 0/12, dimension `none` 12/12, arrow `none` 12/12, object false positives 2/12, false directional calls 0).

**Misses (honest, bands unchanged):**
1. **P3 ordered-reference replication:** predicted localized-core arity ≥ 0.80; observed **0.7684** (0.7234–0.8080) on the new larger-n/6-orbit seeds. The split explains it: identifiable 180/180 = 1.0, while the underdetermined stratum grew to 200 examples and scores 0.56. This is a stratum-composition/sample-boundary miss, not a code regression (R2 seeds gave 0.8026).
2. **P6 sub-prediction (ordered-directional loss):** predicted ≥ 0.50 of ordered-`directional` truth would stop being `directional`; observed **129/334 = 0.3862**. Cause: many positionally-encoded rules happen to produce multiset-deterministic transitions on the realized orbit (their slot dependence is not witnessed by that orbit), so ordered directionality is preserved. Rule syntax alone overstates what is lost.
3. **Prevalence-confounded diagnostics (reported, not claimed as success):** label-shuffle object accuracy **0.7211** with the same label-count-preserving confound as R2; dimension truth is declared family class (majority 1.0 on core) and noports dimension drops to 0.6455 on positional rules and 0.5155 on symmetric-inconsistent examples because multiset forward determinism collapses.

## Negative controls (noports block, 22)

- **Period-2 (6):** arity 6/6, object 6/6, dimension `0+1` 6/6, arrow `ambiguous` 6/6.
- **Duplication (4):** object/dimension/arrow 4/4; arity 0/4 — true all-1 labels are constant, rule-level arity unidentifiable (unchanged constant-label boundary).
- **Random noise (12):** arity unresolved 12/12 (0 false nonzero claims), dimension `none` 12/12, arrow `none` 12/12, object absent 10/12 (2 false positives), false directional calls 0.

## Blinding / metadata checks

- Forbidden metadata violations: **0/1030**; forbidden-text leaks: **0** (48 forbidden keys/rule tokens scanned in main noports public fabric).
- ID-permutation invariance: **1030/1030 = 1.0000**; event-list order invariance: **1.0000**; **preds-order invariance (new): 526/526 = 1.0000** (main noports).
- Label-shuffle diagnostic (380 localized core): arity **0.0000**; object 0.7211; dimension 0.0026; arrow 0.4263.

## Random-guessing baselines (Petersen 2025 Sec. 6 protocol)

`results.json` reports analytic uniform chance, majority class and B=1000 uniform-guess and label-prior permutation draws with one-sided empirical p-values for overall, localized-core, symmetric-identifiable and control strata. Key: symmetric-identifiable arity 1.0000 vs label-prior [0.5140, 0.6636] and uniform [0.1308, 0.2804] (p=0.0005–0.001); localized object 0.8421 vs majority 0.6737 and label-prior [0.4947, 0.5895] (p=0.001); localized arity 0.3553 vs label-prior [0.1000, 0.1553] (p=0.001), majority 0.3158. Arrow target is computed from the same multiset-determinism definition the observer uses, so its 0.9921 accuracy measures threshold calibration, not independent skill; the substantive arrow evidence is the truth-destruction table above. Dimension is prevalence-dominated and claimed without skill.

## Evidence and validation

- `python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py` → exit 0 (~17 s), writes deterministic `results.json` (byte-identical to the original Wave-4 output, SHA-256 `61b20f05…`), `protocol_log.json`, and `protocol_artifacts/{predictions.json,commitment.json,evaluation_attestation.json}`. Pre-registration SHA-256 `8db1118c…` unchanged.
- `protocol_log.json` records four distinct subprocess PIDs (generator `682885`, main observer `682974`, ordered observer `683033`, evaluator `683106`), all return code 0; all stage order checks true; commitment file (SHA-256 `02e55a73…`) commits to predictions bundle SHA-256 `f51f0650…`, persisted at `2027-01-02T02:51:42.997465Z` before evaluator process start `2027-01-02T02:51:43.038413Z`; evaluator hash verification true before truth read.
- `python3 -m pytest -q experiments/computation_as_spacetime/wave4/R4_noports/tests/` → **14 passed** (8 original coverage tests plus 6 protocol tests: distinct subprocess PIDs/order, observer sandboxes contain only the observer copy + public JSON and audit no truth/private files, commitment existed before evaluator start and evaluator verified it, tampered predictions rejected before truth read, sandbox-builder excludes private truth, observer/runner imports stdlib-only).
- Primary source consulted for negative-control protocol: A. H. Petersen (2025), UAI 2025, PMLR **286**:3465–3479, https://proceedings.mlr.press/v286/petersen25a.html (Sec. 6 p. 3470 simulation-based negative controls with B repetitions and one-sided empirical p-values; Sec. 3 pp. 3467–3468 exact hypergeometric result applies to skeleton estimation and is not transferred here). No novelty claim.
- Legacy audits in `results.json`: L5 (`results.json` SHA-256 `d4101af8…`) and R2 (`results.json` SHA-256 `4bdfb7bb…`) retained with original status and misses.

## Residual risks / limits

1. The unordered encoding is an extreme: it destroys all slot roles, not just labels. A partially ordered/relational port abstraction is untested.
2. Arrow truth under anonymous ports is defined from the same multiset determinism the observer computes; arrow accuracy is near-1 by construction and should not be read as recovery skill. The informative quantity is the 38.62% destruction of ordered directionality (and 0.5992 prediction agreement with the ordered observer).
3. Non-identifiability is orbit-dependent (161/380 realized-inconsistent vs 220 positional-rule examples): the rule-syntactic class overstates the encoding-level boundary.
4. Object truth and observer share prevalence thresholds; label-shuffle object is confounded (0.7211). Dimension truth is declared family class.
5. Finite laboratory (1030 examples; 4 replicate seeds); no claim beyond declared rules/fabrics, no physical-spacetime or dimensional claim.
6. Protocol isolation is process/directory/argv hygiene on one machine, not OS-level confinement: a deliberately malicious observer process could still attempt to read absolute paths, but no private path or metadata is passed to it and its sandbox contents are inventoried and schema-checked before and inside the observer process. The SHA-256 commitment is a local pre-reveal record, not a third-party timestamp. Because data, predictions and metrics are unchanged (byte-identical `results.json`), this correction is a protocol/reproducibility fix, not a new scientific discovery; the W6-G unseen-universe lane remains separate.
