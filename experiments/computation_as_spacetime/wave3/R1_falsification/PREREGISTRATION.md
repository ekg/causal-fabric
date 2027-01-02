# R1 — Generativity Falsification Suite (Wave 3): Pre-Registration

*Written before the evaluation run; the SHA-256 of this file is recorded in `results.json`. Adapted from `notes/computation_as_spacetime/wave2/FALSIFICATION_PROGRAM_WAVE2.md` §5 (H-GEN-D, H-GEN-F, H-GEN-O) and `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md` priorities 1 and 8. No commit is made.*

## 0. Orientation record (per `DIRECTION.md`)

- **Conceptual question.** Does sustained, generative organization require a non-scalar constructional predicate that survives adversarial sterile controls (period-2, duplication, noise, finite-state, neutral drift, repair, conflict), or can a single proxy or observer-independent score capture it?
- **Competing formulations / assumptions.** (i) Constructional height `h_⊏` is defined relative to a declared finite operational-equivalence battery and local construction semantics; (ii) open-endedness G2 is observer-relative (Hughes et al. 2024, §2.1) and evaluated only as a finite-window diagnostic; (iii) finite alphabet/interface bounds total operational types (256 Boolean functions of 3 probe bits), so every family here is finite-resource: a positive at `H ≤ 12` is not evidence for unbounded G1; (iv) preprogrammed towers are a *boundary*, not a sterile negative, because finite-horizon `h_⊏` cannot separate them from constructional positives — H-GEN-O must.
- **Progress / boundary / failure.** Progress: a frozen, blind, separated generator/observer/evaluator pipeline with pre-registered controls and random baselines that can falsify the certificate. Boundary: exact finite-state saturation and any observer-class disagreement. Failure: a sterile control accepted by the composite certificate, a scalar that survives both controls and gadget inflation, or blinding leakage (metadata classifier BA > 0.60).
- **Avoiding proxy progress.** No accuracy scalar is treated as conceptual progress by itself; false acceptance on any control is a protocol failure, not a discovery. All misses are reported.

## 1. Scope and adaptations relative to Wave 2

Executed here: **H-GEN-D** (composite vs scalars vs gadget inflation), **H-GEN-F** (finite-state saturation), **H-GEN-O** (observer-relative novelty/learnability). Not executed in this pass (explicit deferral): H-GEO-N/B/G, H-EFF-L/S, H-OBS-C/O, H-CLASS; POS-IUCA/POS-R110 computation-only positives; full 12-family 40-seed cross-product for every topology.

Finite operational proxy (frozen):
- Probe words: all 8 three-bit words. A module's **operational type** is its 8-bit output truth table on the probe words (equivalence = exact equality; 256 possible types).
- A module record: `id` (128-bit opaque token), `parents` (ordered ids), `gate` (truth table of arity `k = len(parents)`, or `null` for parentless seed/noise modules), `output` (8-bit string). A module is **admissible** iff `output = gate(pointwise parent outputs)` (or `parents = []`, `gate = null`).
- **Strict constructional extension** `A ⊏ B` (finite proxy): `A` is a parent of admissible `B`; `B`'s output type differs from every module of strictly smaller causal depth in the same fabric; and ablating `A` (forcing its output to `0^8`) changes `B`'s output under `B`'s gate. Causal depth is derived from the parent DAG. Chains of copies with equal types do not count.
- `h_⊏^(H)` = longest path length in the strict-extension graph among modules with causal depth `≤ H`.
- `N_types(H)` = number of distinct operational types among modules with depth `≤ H`.
- `I_inc` = fraction of parented modules that are admissible and have at least one essential parent. `C_ess` = fraction of parent–successor ablation tests (over admissible parented modules) that change the successor's output; if there are no parented modules, both are defined as `0`.
- **Generative slope** = mean over consecutive horizon pairs of `(h(H_{i+1}) − h(H_i))/(H_{i+1} − H_i)` for `H ∈ {4,6,8,10,12}` (equals 1 iff `h` tracks `H`).
- **Composite certificate** `C = (slope ≥ 0.9) ∧ (∀H, N_types(H) ≥ H) ∧ (I_inc ≥ 0.9) ∧ (C_ess = 1.0)`.

## 2. Families (frozen; all seeds held out from unit tests)

Seeds: `seed_i = SHA256("WAVE3_R1_GEN_V1" || family || i)[:16]` as integer, `i = 1..40`. Dev half = even indices (used only to fit scalar thresholds), confirm half = odd indices; primary binary results use all 40. Unit tests use `DEV-` seeds only.

| ID | Role | Construction sketch | Expected static result |
|---|---|---|---|
| POS-C8 | positive | 3 seeds `x,y,z`; single lineage, each step searches for a new operational type essentially dependent on previous module | passes `C` |
| POS-VN | positive | seeds + passive description copies; constructor lineage with copied description each step | passes `C` |
| POS-GENRAF | positive | staged closure: each stage's new product joins the food set and catalyses the next product | passes `C` |
| NEG-CYC | sterile | period-2: `x → ¬x → x → …` | `h=1`, fails `C` |
| NEG-DUP | sterile | pure duplication: two identical copies per step, all type `x` | `h=0`, fails `C` |
| NEG-NOISE | sterile | 24 parentless random 8-bit types, i.i.d. | `h=0`, fails `C` |
| NEG-FSM | sterile | 16-state finite automaton; 4 operational types cycling with period 4 | `h≤3`, fails `C` |
| NEG-ENUM | sterile | sterile enumeration of distinct types, parentless | `h=0`, fails `C` |
| NEG-NEUTRAL | sterile | neutral drift: raw gate descriptions vary, operational type stays `x` | `h=0`, fails `C` |
| NEG-REPAIR | sterile | autopoietic repair chain: same type replaced repeatedly | `h=0`, fails `C` |
| NEG-CONFLICT | sterile | every stage offers two conflicting claims (one admissible, one output-inconsistent) from one seed; local conflict | slope `0`, `I_inc≈0.5`, fails `C` |
| NEG-TOWER | boundary | preprogrammed chain of new types with target token sequence = length-lex concatenation over `{0,1,2}`; passes finite `C` but fails G2 for an ideal observer | boundary (reported separately) |

## 3. Pre-registered metrics, thresholds and decision rules

### H-GEN-D (composite vs scalars vs gadget inflation)
- **Support:** composite `C` accepts `≥36/40` seeds of each positive and rejects `≥36/40` of every sterile control; composite balanced accuracy `≥0.90` (95% Wilson CI lower bound reported); every scalar `S1–S12` either fails at least one control (not a one-sided separator) or has `max_k |ΔS(F,k)| > 0.05` under gadget inflation.
- **Refutation (decisive):** any sterile control passes `C` in `≥36/40`; or a scalar has balanced accuracy `≥0.90` across positives vs all sterile controls **and** `|ΔS| ≤ 0.05` for all `k≤16`.
- **Inconclusive:** any family in `8–35/40`; report and revise.
- **Scalars `S1–S12`** (computed from the blind record only; thresholds fitted on dev half, evaluated on confirm half): S1 module count; S2 max causal depth; S3 entropy (nats) of outputs at max depth; S4 flow count (leaves + copies); S5 distinct raw local descriptions `(gate, output)`; S6 zlib-compressed canonical record length; S7 max shortest assembly path from roots; S8 total gate-table size along longest chain; S9 count of modules with output equal to a parent; S10 recurrence rate (fraction of modules whose output appeared earlier); S11 edge count; S12 count of modules with new output relative to parents (parentless modules count as new).
- **Gadget inflation:** `F ⊔ G_k` is the disjoint union of positive record `F` (POS-C8 seed index 1) with `k` independent copies of a sterile gadget (NEG-NOISE or NEG-CYC), `k ∈ {1,2,4,8,16}`; `ΔS(F,k) = [S(F⊔G_k) − S(F)] / S(G_k)` (0 if denominator 0). Disjoint-union `h_⊏` must not exceed `max(h(F), h(G_k))`; report violations.
- **Random baselines:** 2,000 random-seed classifiers (fair coin) and majority-class baseline for the composite; exact binomial/Wilson intervals reported.

### H-GEN-F (finite-state / bounded-resource saturation)
- **Support:** every sterile finite-resource control has `h_⊏^(H) ≤ N_types(H)+1` for all `H` and slope `≤0.1` after `H=8`; positive open-resource families have slope `≥0.9` and `N_types(H) ≥ H` in `≥36/40` seeds.
- **Refutation:** a finite-state control yields `h_⊏ ≥ N_types+2`; or a bounded-depth fixed-seed family shows slope `≥0.9` at fixed depth.
- Note: all families here have finite alphabet (256 types); positive "open-resource" means an external/expanding construction library, not unbounded alphabet. A positive saturating beyond `H=12` is not tested.

### H-GEN-O (observer-relative novelty + learnability; finite-window adaptation)
- Observer transcript: modules sorted by `(causal_depth, opaque_id)`; token `= popcount(output) mod 3` (alphabet `{0,1,2}`). No future leakage.
- `O_ideal`: knows the generating rule/seed; loss `0` for deterministic families; for NEG-NOISE, uniform-distribution predictor loss `ln 3` (declared non-optimal for non-uniform token marginals).
- `O_bounded`: 13 contexts (empty, 3 length-1, 9 length-2) × 4 status values `{unseen, last 0, last 1, last 2}` = 52 states `≤64`; prediction `1−ε` on last successor, `ε/2` on the other two (`ε=0.1`), uniform on unseen; log-loss in nats.
- Adapted finite-window definitions (stated deviation from Hughes' infinite quantifiers): let `l_i` be online loss at position `i` and `ℓ(t,T) = mean(l_{t+1..T})`. **Novelty** at `t` holds if for every `T` with `t<T<T_max` there exists `T'∈(T,T_max]` with `ℓ(t,T') > ℓ(t,T) + δ_loss`. **Learnability** holds if for `≥90%` of nested triples `t<t'<T` we have `ℓ(t',T) < ℓ(t,T) − δ_loss`. `δ_loss = 0.05` nats. A verdict is assigned only if the pass fraction is `≥0.8`; both novelty and learnability are required for G2 = pass.
- **Support (observer dependence):** NEG-TOWER/NEG-ENUM fail novelty for `O_ideal` in `40/40`; `O_bounded` G2 passes for POS-C8 in `≥36/40`; NEG-NOISE passes novelty but fails learnability in `≥36/40`; observers disagree on G2 for the same tower seed in `≥36/40`.
- **Refutation:** NEG-TOWER and POS-C8 receive identical G2 verdicts from both observers across `≥36/40`; or NEG-NOISE passes both; or a scalar in `S1–S12` classifies G2 across observer classes with BA `≥0.90` and survives gadget inflation.
- **Honest-miss expectation:** finite-window quantifiers and the 52-state predictor may make learnability fail for periodic families and novelty fail for simple towers; any such miss is reported as an adaptation failure, not hidden.

## 4. Blinding and role separation

`generator.py` is the only module that knows family, seed, rule and truth. It serializes public records with only `format`, `probe_words`, and shuffled `modules` (`id`, `parents`, `gate`, `output`); no family, seed, gate-name, depth, stage or action metadata. `observer.py` receives only public records and imports neither `generator` nor truth; it computes `P(H)`, scalars and G2 losses. `evaluator.py` receives only predictions and truth dicts, never public fabrics. `run_experiment.py` orchestrates, records the pre-registration SHA-256 before observer/evaluator output, checks forbidden metadata and writes `results.json`.

Blinding diagnostic (reported, not used to alter primary outcomes): metadata-only nearest-centroid classifier on `[n_modules, n_edges, mean_depth, max_depth, raw_type_count, compressed_length]`, trained on dev seeds and tested on confirm seeds; acceptance threshold BA `≤0.60`. If exceeded, report as a blinding failure and residual risk.

## 5. Primary sources consulted (exact locators)

1. **E. Hughes, M. Dennis, J. Parker-Holder, F. Behbahani, A. Mavalankar, Y. Shi, T. Schaul, T. Rocktäschel** (2024), "Open-Endedness is Essential for Artificial Superhuman Intelligence", ICML 2024, PMLR 235:20597–20616, arXiv:2406.04268. §2.1 formal definition read via HTML (https://arxiv.org/html/2406.04268): novelty `∀t,∀T>t,∃T'>T: E[ℓ(t,T')] > E[ℓ(t,T)]`; learnability `∀T,∀t<T,∀T>t'>t: E[ℓ(t',T)] < E[ℓ(t,T)]`; noisy-TV discussion; observer-dependence Fig. 1. This confirms Wave-2 `[P:Hughes]` and fixes the adaptation in §3 above.
2. **W. Banzhaf et al.** (2016), "Defining and simulating open-ended novelty: requirements, guidelines, and challenges", *Theory in Biosciences* 135(3):131–161, DOI 10.1007/s12064-016-0229-7 (search metadata and abstract only in this pass; full PDF not re-read here; Wave-2 primary-read locators carried).
3. Internal: `notes/computation_as_spacetime/wave2/FALSIFICATION_PROGRAM_WAVE2.md` §4.2, §5 (H-GEN-D/F/O), `notes/computation_as_spacetime/wave2/T1_generativity_predicate.md` (not re-opened), `WAVE3_BRIEF.md`.

No novelty claim is made for any construction or protocol; the contribution is an executed, pre-registered finite falsification test with its misses.
