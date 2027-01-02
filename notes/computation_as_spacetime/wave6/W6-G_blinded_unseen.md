# W6-G — Independent Blinded Discovery on Unseen Universes (repaired after adversarial review)

*Wave-6 lane W6-G. Lab: [`experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/`](../../../experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/). Frozen pre-registration preserved byte-identically: [`PREREGISTRATION.md`](../../../experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/PREREGISTRATION.md), SHA-256 `2fb06f40ab97ec9f01afba05b0264ffdb295a9e4a628e04c18c1544bdb2cb251`. Post-review repairs: [`PREREGISTRATION_REPAIR_ADDENDUM.md`](../../../experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/PREREGISTRATION_REPAIR_ADDENDUM.md), SHA-256 `d11529cd5df12ab107bde110e22547e8c4cfd510f3888e58ee3a7f327f934767`; [`W6-G_REPAIR_AFTER_ADVERSARIAL.md`](W6-G_REPAIR_AFTER_ADVERSARIAL.md). Official artifacts: `run_eval/` (`protocol_log.json`, `evaluation/evaluation.json`, `verification.json`, `blinding_audit.json`, `commitment/salt_reveal.json`). No prior files modified; no commit.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** From the complete causal fabric alone — no coordinates, no supplied geometry, no global clock, no family/rule/seed labels, anonymous unordered predecessor sets — which notions of distance or dimension become identifiable, and what remains representation- or presentation-dependent? The lane tests whether a coordinate-free causal-order statistic recovers the declared finite geometry class of genuinely new local universes when the matched global count/degree feature vector is identical across classes.
2. **Alternatives / assumptions held open.** (i) Geometry may be recoverable from causal order (ancestor-cone structure) even when event count, layer-size profile, source/sink count, in/out-degree sequences, edge count, connectedness and cycle rank are identical across families. (ii) A conventional power-law dimension fit may instead conflate finite-size saturation and random regular mixing with geometric dimension. (iii) `1D`/`2D`/`none` are declared synthetic family classes of finite causal DAGs, not physical spacetime dimension, continuum geometry, curvature, locality or Lorentzian structure. One block has constant labels and one has fresh totalistic-rule dynamics; the primary observer is structure-only and ignores labels, but labels remain public in the bundle. Supplied/finite structure is kept distinct from intrinsic/recoverable/emergent geometry.
3. **What counts as advance, boundary, or failure.** Advance: a pre-registered, separate-process, commitment-audited reconstruction on fresh rules/families/seeds showing that a discrete causal-cone statistic separates matched classes while a naive power-law exponent misclassifies all matched random controls as `2D`. Boundary: matching the listed global count/degree feature vector leaves local ancestry/ball structure (m2/m3) deliberately unmatched and usable; the pre-registered "overlapping slope distributions" sub-prediction is refuted on both median difference and two-sided AUC (2D slopes are systematically lower than random-control slopes). Failure: metadata/truth/seed leakage, post-reveal tuning, claiming more than declared finite families, or treating accuracy as conceptual progress.
4. **How the lane avoids proxy progress.** Accuracy is not treated as progress. Load-bearing evidence: matched-feature construction (32/32 groups identical on the listed global count/degree vector), the negative-control false-geometry rate, the surprising naive-exponent result (`48/48` controls called `2D`), the secret-salt blinding audit, the blind isolation/permutation/label-shuffle/commitment checks, and the preserved misses.
5. **Unresolved and redirection.** Whether higher-order causal-order invariants recover dimension beyond these finite structured families; whether partially ordered relational abstractions change the identifiability boundary; whether dynamic labels can carry geometric information in other rule classes; whether any finite-family result transfers to unbounded or physical settings. The failed overlap sub-prediction redirects attention to why random regular fabrics have *higher* short-range cone slopes than 2D tori, rather than "overlapping" them.

## Fresh unseen universes (disjoint from L5/R2/R4)

L5/R2/R4 used ECA rules `{0,204,170,90,60,150,110}`, async rules `{set1,toggle,xor_pair,and_pair,maj3,xor3}`, constraint rules `{const_set1,copy_left,xor_sides,and_sides,majority,xor_all}`, swap families, period-2/duplication/sparse-noise controls, 1D sizes `N∈{8,12,16}`, `T∈{5,7,8}`, seeds `91xxx–93xxx`, `96xxx`, `97xxx`, `98xxx`. W6-G uses none of these.

- **Families:** `geom_1d` = 1D ring `L` sites, radius-2 five-input neighbourhood `{-2,-1,0,+1,+2}`, `T=5`; `geom_2d` = `nx×ny` torus, von Neumann five-input neighbourhood; `ctrl_random` (`none`) = matched random simple 5-regular bipartite layered DAG (circulant template + `30·L` random 2-switches per layer transition). All three share `L`, 6 layers, `6L` events, `L` sources/sinks, in-degree 5 for every non-source, out-degree 5 for every non-sink, `25L` edges, one component, undirected cycle rank `19L+1`, DAG height 5.
- **Frozen configs (16 `(L,nx,ny)`, `T=5`):** `(21,3,7)`, `(24,4,6)`, `(25,5,5)`, `(27,3,9)`, `(28,4,7)`, `(30,5,6)`, `(32,4,8)`, `(33,3,11)`, `(35,5,7)`, `(36,6,6)`, `(39,3,13)`, `(40,5,8)`, `(42,6,7)`, `(45,5,9)`, `(48,6,8)`, `(49,7,7)`.
- **Fresh totalistic rules (counts 0..5):** `th2 [0,0,1,1,1,1]`, `th3 [0,0,0,1,1,1]`, `th4 [0,0,0,0,1,1]`, `par5 [0,1,0,1,0,1]`, `exact2 [0,0,1,0,0,0]`, `even24 [0,0,1,0,1,0]`.
- **Blocks:** A `constant` (all labels 0; 48 examples), B `dynamic` (seed-chosen rule + random initial layer; 96 examples). **Total 144**, 48 per class. Seeds are fresh SHA-256-derived 64-bit values from `W6G_BLINDED_UNSEEN_V1`, disjoint `eval`/`dev` namespaces; no eval seed inspected in development.

**Effective sample size (MEDIUM-1).** The 1D/2D graphs are deterministic from `(family, L, nx, ny)`: **32 distinct geometry structures** (16 1D + 16 2D), each observed **3 times** (Block A + Block B replicates; Block B repeats the same graphs with different public labels and different example seeds for label dynamics). The 144 fabrics are not 144 independent Bernoulli trials. Wilson 95% intervals below are **i.i.d.-only/illustrative**, not sampling uncertainty over independent structures. P2 (Block A vs B balanced accuracy difference ≤ 0.05) is guaranteed by the frozen observer's label-invariance (A5), not an independent block replication.

**Matched features (MEDIUM-3).** Only the listed **global count/degree feature vector** `(n_events, n_sources, n_edges, max_level, #in-degree==5, #out-degree==5, n_components)` (plus full in/out degree histograms and cycle rank in construction) is matched across families. Local ancestry/ball structure (`m2`, `m3`) is deliberately **not** matched and is the signal the observer uses. The nearest-centroid metadata baseline can only use the matched vector (hence balanced accuracy 1/3); this is not a claim that "all local statistics" are matched or that no local-metadata observer can recover geometry.

## Exact separate-process repaired protocol (`run_eval/protocol_log.json`)

Blinding repair (HIGH-1): a fresh 16-byte secret salt `os.urandom(16)` was held in orchestrator memory. Its SHA-256 commitment `2f5f4c0d058cf88cff0ebd12fc27d2a01f0934f3c5aa623d3d42f9839549a3b8` was persisted in `commitment/truth_commitment.json` at `2027-01-02T04:17:54.260616Z`, before any observer launch. The salt hex `447ee79f2fc3b5ca84843ff1ac7a6b87` was passed only to the generator subprocess via `W6G_SALT_HEX` env, never in public bundle or observer argv/env/cwd, and revealed in `commitment/salt_reveal.json` (SHA-256 `38c589cfadd8e9019134d354d37419646aeaa51d020736e1448ae5f30f542941`) at `2027-01-02T04:17:55.578266Z` after all observer processes ended (`04:17:55.567480Z`). Generator shuffles bundle order by SHA-256(salt)-seeded RNG and assigns `public_id = SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|split|index")[:16]`.

1. **Generator subprocess** (PID `780547`, `04:17:53.198801Z`–`04:17:54.257479Z`, exit 0) wrote `run_eval/public/public_fabrics.json` (`96e1f8d4a910b201539da571490bf228a00641c718e29f28e5bd0f37bc669b6f`) and `run_eval/private/truth_private.json` (`f324bd2905c56e4d0ec3ac2a33d82ad182408df91d1507b6b0f9cafdc13bb77e`).
2. **Truth + salt commitment** persisted at `04:17:54.260616Z` (`commitment/truth_commitment.json`, SHA-256 `86476eb7158b64f6f43b0057c2cfa4625b05d8638527af86f16836333125a383`), containing truth/public/generator hashes and salt hash only.
3. **Isolated observer subprocess** (PID `780558`, `04:17:54.301364Z`–`04:17:54.657967Z`, exit 0): fresh sandbox under `/tmp/w6g_observer_root_mm2be4pq` (outside `run_eval`) containing exactly `observer.py` + `public_fabrics.json`; `cwd=sandbox`; `python3 -I`; minimal env (`PATH`, `PYTHONDONTWRITEBYTECODE`); relative argv; self-installed Python audit hook. Private truth dir remained mode `0o0` continuously through official + both audit observers and was restored afterwards (`0o775`). Both the orchestrator probe and the observer process's own restricted-path probe (path supplied on stdin, not argv/env/cwd) raised `PermissionError`; observer wrote `observer_self_report.json` and `predictions.json` (canonical `run_eval/predictions.json`, SHA-256 `048b346dc723d664d4d5c4404782767be3cbe3efd0936651a97dcf075815b70b`).
4. **Audit observer subprocesses** (separate fresh sandboxes in the same temp root, private mode still `0o0`): combined id/event/preds/bundle-order permutation (PID `780567`) and label shuffle (PID `780573`); each self-probe returned `PermissionError`; both produced **identical predictions 144/144**.
5. **Salt reveal** persisted at `04:17:55.578266Z` after all observer predictions were written (`salt_reveal.json`).
6. **Pre-reveal commitment** persisted at `04:17:55.579218Z` (`commitment/prereveal_commitment.json`, SHA-256 `92467f5d68bfc0c8e7ff66e680af1b0f90f866f2f07de42f6503213f930f14fd`).
7. **Evaluator subprocess** (PID `780577`, started `04:17:55.582261Z`, exit 0) verified hashes/ordering then scored `evaluation/evaluation.json` (SHA-256 `885ccfe5307994a1fb22ffd7dbc711c2f49100b00ec41824fdf47116090fa7bb`).
8. **Blinding reconstruction audit** (`audit_blinding.py`, PID `780578`, exit 0; `blinding_audit.json` SHA-256 `e471dc164891bf7d29c17d65be0660a7df3b74f2f376cc166c296c649f00d5c2`): with revealed salt 144/144 public-id matches and 144/144 exact truth-record matches; without secret legacy public-id formula 0/144, legacy public-order exact spec matches 1/144 (family 47/144), canonical unshuffled exact spec 1/144 (family 48/144) — chance/unknown.
9. **Independent verifier** (`independent_verify.py run_eval`, exit 0; `verification.json` SHA-256 `a5da9a71ca760d59569fdb82184f670229c8ee6c3960bbef40efdfab7f509611`, `ok=true`, 57 checks): re-verified hashes/ordering/salt reveal, schema/leak scan, observer AST/import audit, sandbox isolation/self-probes, blinding audit rerun, generator deterministic replay with revealed salt, fresh permutation/order invariance 144/144, and recomputed all headline numeric fields + S1 checks including two-sided AUC with `metric_mismatches=[]`.

**Observer (frozen):** topological levels; exact-distance ancestor sets `A_d(v)`, `d=1..5`; `m2 = mean |A_2|`; cumulative `C_d = Σ_{j≤d} mean |A_j|`; OLS slope `cone_exponent` of `ln C_d` on `ln d`; decision: `m2 ≤ 10.0 → "1D"`, `10.0 < m2 ≤ 13.5 → "2D"`, else `"none"`. Labels ignored by the frozen observer (public in bundle).

**Isolation scope (MEDIUM-2).** This is **local cooperative code hygiene only**: separate processes, `python3 -I`, minimal env, fresh sandbox dirs outside `run_eval`, self-installed open audit hook in the cooperative frozen observer. It is **not OS confinement** (no namespaces/seccomp/container/MAC/separate uid). Timestamps/commitment ordering are local wall-clock/filesystem evidence only; no third-party timestamping/transparency log is claimed.

## Results (official repaired eval, n=144; predictions/features identical to pre-repair run)

Re-running with the fresh salt changed only bundle order/public_ids/truth public_id keys. Aligning old and new truth by the 144 unique seeds gives **0 differences** in predicted dimension and all feature values; old and new evaluation numeric fields are identical apart from added repair fields/descriptions.

| Target / diagnostic | Observed |
|---|---:|
| 3-way accuracy / balanced accuracy | **1.0000 / 1.0000** (144/144; Wilson 95% [0.9740, 1.0000], i.i.d.-only/illustrative) |
| 1D-vs-2D accuracy | **96/96 = 1.0000** |
| Control recall (`none`) / false geometry | **48/48 = 1.0000** [0.9259, 1.0000] (i.i.d.-only) / **0/48** |
| Block A / Block B balanced accuracy | 1.0000 / 1.0000 (P2 label-invariance consequence) |
| Matched global count/degree baseline balanced accuracy | 0.3333; 32/32 groups identical on matched feature vector |
| `m2` 1D / 2D / control | exactly 9.0 / ∈{11,12,13} (mean 12.31) / mean 19.29 (min 16.32) |
| `m3` 1D / 2D / control | exactly 13.0 / mean 20.94 (17–25) / mean 33.91 |
| `cone_exponent` median 1D / 2D / control | 1.5912 / 1.8526 / 2.0300 |
| Naive power-law rule `slope ≤ 1.65 → 1D else 2D` | 1D-vs-2D 96/96; **controls assigned 2D: 48/48 = 1.0000** |
| Slope AUC (2D vs control) | **0.171875** (two-sided overlap [0.25,0.75] fails) |
| Slope AUC (1D vs 2D) | 0.0 |

Pre-registered P1, P2, P3, P4, P5 blind audits pass. **S1(iii) is recorded as failed on both criteria**; `prereg_all_checked_pass=false`. The repaired evaluator/verifier add the two-sided overlap check `0.25 ≤ AUC ≤ 0.75` (fails at 0.171875) while retaining the frozen one-sided `≤0.75` check for traceability. The one-sided check was a pre-registration design error (it passes extreme anti-overlap) and is **not** counted as support; we no longer say "8/9 S1 sub-checks pass". The surviving surprise is the naive classifier assigning 48/48 controls to `2D`.

### Honest misses and corrections (bands unchanged after reveal)

1. **S1(iii) failed on both criteria:** median `cone_exponent` difference observed **0.17747 > 0.15** (1.8526 vs 2.0300) and two-sided AUC **0.171875** outside `[0.25, 0.75]` (strong evidence against overlapping distributions: 2D torus slopes are systematically lower than matched random controls). Frozen one-sided `AUC ≤ 0.75` passing is a design error, not partial support. Reported as failed, not repaired post hoc.
2. **Frozen-prereg drafting error:** PREREG P1 parenthetically wrote `(48/48)` for 1D-vs-2D while the eval geometry stratum has 96 examples (48 per class across both blocks); observed **96/96**. The `=1.0000` band and threshold are unchanged; only the parenthetical count was mistyped. Left in the frozen prereg and recorded here.
3. **Additional frozen-prereg errata (MEDIUM-15):** 2D `m2` varies 11/12/13 across examples (constant within each example, not zero across-example variance); labels remain public in the bundle and are only ignored by the frozen observer; P4 double negative reads controls predicted `none` ≥ 43/48 and controls predicted `1D` ≤ 1.
4. **Dev plumbing note:** the disjoint `dev` split showed the same slope-difference miss before the official run; no threshold changed after dev or eval outcomes.

### Blind audit results (all passed; repaired protocol)

- **A1** 0 forbidden metadata keys/token leaks in 144 public fabrics; ids permutations, labels binary, preds distinct valid; salt absent from public bundle.
- **A2** sandbox before launch exactly `["observer.py","public_fabrics.json"]`; observer imports `{json,math,os,sys}` only; no forbidden strings; audit hook present; argv relative only; private truth dir mode `0o0` through official+audit observers; orchestrator and observer-process restricted-path probes all `PermissionError`; sandbox temp root outside `run_eval` and removed; private mode restored.
- **A3** salt and truth commitments before observer; salt reveal after all observers; prereveal commitment after observer+audits and before evaluator start; evaluator hash/timestamp verification true.
- **A4** combined id/event/preds/bundle-order permutation predictions identical 144/144; independent verifier fresh permutation/order audit identical 144/144.
- **A5** label-shuffle predictions identical 144/144.
- **A6** matched-global-count/degree baseline balanced accuracy 0.3333 ≤ 0.60; 32/32 groups identical on the matched feature vector.

## Files and commands

- New/updated lab files: `PREREGISTRATION.md` (unchanged), `PREREGISTRATION_REPAIR_ADDENDUM.md`, `generator.py`, `observer.py`, `evaluator.py`, `run_experiment.py`, `independent_verify.py`, `audit_blinding.py`, `tests/test_w6_g.py`, `README.md`; official outputs under `run_eval/` (`public/`, `private/`, `commitment/`, `evaluation/`, `audits/`, `predictions.json`, `observer_self_report.json`, `blinding_audit.json`, `protocol_log.json`, `verification.json`).
- Commands run:
  - `python3 -I run_experiment.py --split dev --outdir /tmp/w6g_dev_run` → exit 0 (plumbing; disjoint dev seeds)
  - `python3 -I independent_verify.py /tmp/w6g_dev_run` → exit 0, `ok=true`
  - `python3 -I run_experiment.py --split eval --outdir run_eval` → exit 0 (official repaired run; wrote `run_eval/`)
  - `python3 -I independent_verify.py run_eval` → exit 0, `verification.json` `ok=true`, 57 checks, `metric_mismatches=[]`; only false checks are the two expected S1(iii) criteria (`slope_median_diff_le_0.15`, `slope_auc_2d_vs_none_two_sided_overlap_0.25_0.75`)
  - `python3 -m pytest -q` → **7 passed** (7.58 s)

## Limits

- Evidence only for the 16 declared finite configurations × 3 families × 2 blocks (144 fabrics; 32 distinct geometry structures × 3 copies), `L≤49`, `T=5`; no extrapolation to unbounded families, physical spacetime, curvature, Lorentzian/quantum structure or agency.
- `1D`/`2D`/`none` are synthetic declared family classes; `m2` is a causal-DAG statistic, not a metric dimension. Power-law fit R² is high for all classes (0.989–0.9997), so fit quality does not identify geometry.
- `ctrl_random` is a matched negative-control class, not a universal "non-geometry"; thresholds were fixed from exact structural separation of the declared 1D/2D classes. The perfect classification on declared families is a construction-level identifiability result, not general observer skill.
- Isolation is local cooperative code hygiene, not OS confinement; timestamps are local only; labels are public and ignored; Wilson intervals are i.i.d.-only/illustrative on 32 distinct structures.
- No physical, quantum-gravity, curvature, agency, selection or novelty claim. The lane preserves all prior files and the historical record of the miss and repairs.
