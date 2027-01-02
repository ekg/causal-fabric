# R4 — Blinded Reconstruction Without Supplied Port Order (Wave 4)

*Experiment: `experiments/computation_as_spacetime/wave4/R4_noports/`. Pre-registration frozen before evaluation (`PREREGISTRATION.md`, SHA-256 `8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd`). No commit.*

## Orientation record (per `DIRECTION.md`)

- **Question.** Wave-2 L5 and Wave-3 R2 supplied an ordered local predecessor interface (`preds` slot order = left/center/right; self/partner). What is still reconstructible about effective dependency arity, persistent objects, dimension class and temporal-arrow identifiability when predecessor ports are **anonymous and unordered** — and what *provably cannot* be reconstructed from the supplied encoding?
- **Alternatives / assumptions.** Ordered ports were a strong supplied interface, not local physics. Rule-level essential arity remains ground truth; R4 adds a `positional_rule` flag (generating function is not invariant under role permutations) and an exact **unordered-orbit consistency** diagnostic: which symmetric functions of the anonymous predecessor multiset (input = count of 1s) are consistent with every realized transition. Same held-out seeds are also run as an ordered-port reference block with the frozen R2 observer. Three core families + two asynchronous/reversing families; six orbits; larger fabrics; 22 controls. Object features use no port order → pre-registered invariance control.
- **Advance / boundary / failure.** Advance: preregistered larger-n held-out-seed replication removing port order, exact encoding-level non-identifiability, random-guessing baselines, three permutation leak checks. Boundary: symmetric rules survive anonymous ports (107/107 = 1.0000 on symmetric-identifiable subset); 161/380 localized core examples admit **no consistent symmetric function at all** (0.0 arity accuracy, 1.0 unresolved); ordered-reference replication misses its 0.80 band at 0.7684; predicted ≥50% loss of ordered-`directional` truth is 0.3862. Failure avoided: no tuning, no metadata/text leak, no skill claim for definition-/prevalence-dominated arrow, object or dimension.
- **Avoiding proxy progress.** Accuracy is not treated as progress; the load-bearing results are the anonymous-port identifiability boundary, the object-invariance control, the ordered→unordered truth-destruction table, and the two honest misses.
- **Unresolved.** Partial-order port abstractions; richer asynchronous schedules; generator-threshold object truth; declared-class dimension truth; whether arrow identifiability is even the right representation-invariant target once ports are anonymous.

## Frozen R4 design (evaluated once)

- **Held-out seeds:** structured masters `98001–98004`; controls `98101–98114`, `98201–98212`; disjoint from R2 (`96xxx/97xxx`) and L5 (`91xxx–93xxx`).
- **Larger fabrics / richer orbits:** CA `N=16,T=8` (144 events); async/constraint `N=16,steps=96` (112 events); async pair-swap 208 events. Orbits: `uniform, single, two, three, sparse, alternating`.
- **Families (21 rules):** CA {0,204,170,90,60,150,110}; async {set1,toggle,xor_pair,and_pair,maj3,xor3}; constraint {const_set1,copy_left,xor_sides,and_sides,majority,xor_all}; reversing {reversible pair-swap CA, asynchronous pair-swap}.
- **Blocks:** main `noports` 504 structured + 22 controls = **526**; ordered-port reference **504** (same structured seeds, ordered `preds`, frozen R2 observer). **All 1030.**
- **Public schema v2:** `{"format": "unlabelled_local_fabric_v2_anonymous", "events": [{"id", "label", "preds"}]}`; ids and every `preds` list independently randomly permuted; no family/rule/seed/orbit/rank/port-role/truth field. Observer forms every key from `(degree, sorted pred labels)` or `(degree, sorted succ labels)`; symmetric-function arity estimator; object/dimension/arrow decision lists parallel to R2.

## Primary results (main noports n=526; localized core n=380)

| Target | Main noports accuracy (Wilson 95% CI) | Localized core n=380 |
|---|---:|---:|
| Effective arity | 0.2909 [0.2537, 0.3311] | **0.3553** [0.3088, 0.4046] |
| Object present | 0.8821 (balanced 0.8789) [0.8518, 0.9070] | 0.8421 [0.8020, 0.8753] |
| Dimension | 0.8270 [0.7923, 0.8569] | 0.7947 [0.7513, 0.8323] |
| Arrow | 0.9943 [0.9834, 0.9981] | 0.9921 [0.9770, 0.9973] |

### What is reconstructible vs what truly cannot be reconstructed from the encoding

1. **Symmetric-identifiable arity:** 107/107 = **1.0000** [0.9653, 1.0000] (P1 pass). Symmetric rules (rule 0, rule 150, set1, maj3, xor3, const_set1, majority, xor_all) are recoverable from the anonymous multiset; symmetric-class localized arity 0.8187 (n=160).
2. **No consistent symmetric function exists:** **161/380 = 0.4237** localized core examples (positional rules whose realized multiset transitions conflict). Observer arity accuracy **0.0000**, unresolved rate **1.0000** (P2 pass). Positional-class localized arity 0.0182 (n=220).
3. **Orbit-dependence of the boundary:** 220 localized examples use a positional rule, but only 161 are realized-inconsistent; 59 remain consistent with some symmetric function on the realized orbit. Rule syntax overstates the encoding-level boundary.
4. **Ordered directionality destruction (P10):** of 334 localized core examples whose ordered truth is `directional`, **129 = 0.3862** become `none` under anonymous read-out; 205 stay `directional`. Full localized transition table: `directional→directional` 205, `directional→none` 129, `ambiguous→ambiguous` 14, `ambiguous→none` 32. Unordered arrow truth counts: `directional` 205, `ambiguous` 14, `none` 161 (ordered: `directional` 334, `ambiguous` 46).

## Ordered-port reference comparison (504 structured, same seeds)

| Metric | noports | ordered reference |
|---|---:|---:|
| Overall arity | 0.2909 | 0.6905 |
| Localized-core arity | 0.3553 | **0.7684** [0.7234, 0.8080] |
| Localized dimension | 0.7947 | 1.0000 [0.9900, 1.0000] |
| Localized arrow | 0.9921 | 0.9553 [0.9295, 0.9719] |
| Object localized | 0.8421 | 0.8421 |

- Ordered identifiability split (localized core): `orbit_identifiable` **180/180 = 1.0000**; `underdetermined` **112/200 = 0.5600**.
- Prediction agreement on all 504 structured: object **1.0000** (order-free invariant), dimension 0.8194, arrow 0.5992, arity 0.5377.
- Noports dimension by class: symmetric-consistent 1.0000 (n=219), symmetric-inconsistent 0.5155 (n=161), positional rules 0.6455 (n=220) — multiset forward determinism collapses on positional rules. Reference dimension 1.0000 on every stratum.

## Pre-registered predictions: passes and misses

**Passed:** P1; P2; P4 (object agreement 1.0000; localized object 0.8421 ≥ 0.70); P5 (symmetric-consistent localized dimension 1.0000 ≥ 0.80); P6 main band (localized arrow 0.9921 ≥ 0.85); P7 baselines (symmetric-identifiable arity 1.0000 vs label-prior 95% [0.5140, 0.6636], uniform [0.1308, 0.2804], p=0.001; localized object 0.8421 vs majority 0.6737, label-prior [0.4947, 0.5895], p=0.001); P8 blinding (0 forbidden metadata, 0 text leaks, id/event-order/preds-order invariance 1.0000, label-shuffle arity 0.0 ≤ 0.35); P9 controls.

**Misses (honest, bands unchanged):**
1. **P3 ordered-reference replication:** predicted localized arity ≥ 0.80; observed **0.7684** (95% CI 0.7234–0.8080) on the new larger-n/6-orbit seeds. Split explains: identifiable 180/180 = 1.0, underdetermined 112/200 = 0.56 with the underdetermined stratum grown to 200. A stratum-composition/sample-boundary miss, not a regression (R2 seeds: 0.8026).
2. **P6 sub-prediction (ordered-directional loss):** predicted ≥ 0.50; observed **129/334 = 0.3862**. Many positional rules happen to be multiset-deterministic on the realized orbit (slot dependence not witnessed).
3. **Prevalence-confounded diagnostics:** label-shuffle object accuracy **0.7211** (same label-count confound as R2, not evidence objects survive label destruction); dimension truth is declared family class and noports overall dimension 0.8270 is prevalence-inflated (symmetric-consistent 1.0 vs symmetric-inconsistent 0.5155).

## Random-guessing baselines and controls

Per Petersen (2025, PMLR 286:3465–3479, Sec. 6 p. 3470 simulation protocol; no transfer of the Sec. 3 exact hypergeometric result), `results.json` reports analytic uniform chance, majority class and B=1000 uniform/label-prior permutation draws with one-sided empirical p-values for overall, localized-core, symmetric-identifiable and control strata. Localized arity 0.3553 exceeds label-prior [0.1000, 0.1553] (p=0.001) and majority 0.3158 but is not near skill-level overall; the load-bearing comparison is symmetric-identifiable arity 1.0 vs baselines. Arrow target is computed from the same multiset determinism the observer computes, so its 0.9921 is threshold calibration, not independent skill.

Controls (noports, 22): period-2 6/6 all targets; duplication object/dim/arrow 4/4, arity 0/4 (constant-label boundary); noise arity unresolved 12/12 (false arity claims 0), dimension `none` 12/12, arrow `none` 12/12, object false positives 2/12; false directional calls 0 across all controls. Swap families: arity 0.0 (both positional), object 1.0, dimension 0.8125, arrow 1.0.

## Blinding / leak checks

Forbidden metadata violations **0/1030**; forbidden-text leaks **0** (48 keys/rule tokens scanned); id-permutation invariance **1030/1030 = 1.0000**; event-list order invariance **1.0000**; **preds-order invariance 526/526 = 1.0000** (new, load-bearing); label-shuffle (380 localized core): arity 0.0, object 0.7211, dimension 0.0026, arrow 0.4263.

## Evidence / validation

- `python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py` → exit 0 (~12 s), deterministic `results.json`, prereg SHA-256 `8db1118c…`.
- `python3 -m pytest -q experiments/computation_as_spacetime/wave4/R4_noports/tests/test_r4_noports.py` → **8 passed** (schema/no text leaks, observer blindness and id/event-order/preds-order invariance, determinism, anonymous-port arity boundary semantics, control truths, dataset counts/held-out seeds/larger n, results/prereg integrity).
- Primary source: A. H. Petersen (2025), UAI 2025, PMLR **286**:3465–3479, https://proceedings.mlr.press/v286/petersen25a.html. Negative-control protocol from Sec. 6 p. 3470 (B-repetition simulation with one-sided empirical p-values); Sec. 3 pp. 3467–3468 exact skeleton result not transferred. No novelty claim.
- Legacy audits: L5 `results.json` SHA-256 `d4101af8…`; R2 `results.json` SHA-256 `4bdfb7bb…`; both retained with original status/misses.

## Residual risks

1. Unordered ports are an extreme encoding: all slot roles destroyed; partially ordered/relational port abstractions untested.
2. Arrow truth under anonymous ports is definitionally the observer's multiset-determinism target; near-1 arrow accuracy is calibration, not recovery skill. Substantive arrow evidence is the 38.62% ordered-directional destruction and 0.5992 ordered-vs-noports prediction agreement.
3. Non-identifiability is orbit-dependent (161/380 realized-inconsistent vs 220 positional-rule examples); the rule-syntactic class overstates the encoding boundary.
4. Object truth shares prevalence thresholds with the observer heuristic; label-shuffle object is confounded. Dimension truth is declared family class, not recovered dimension.
5. Finite laboratory (1030 examples, 4 replicate seeds); no claim beyond declared rules/fabrics, no physical-spacetime or dimensional claim.
