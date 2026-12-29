# Stage 4 Report — Monotonicity Restoration and Robust Adaptive Identification

## 1. Monotonicity atlas
`monotonicity.py` computes exact upward-closure failure sets over four bounded semantics and `verifier.recompute_monotonicity` independently recomputes them from raw rules/Stage-2 verifier without importing generator modules. Status labels: necessary = minimal restoring, sufficient = restoring, open = exact bounded failure pairs remain (restoration prevented in that subclass); every restriction carries minimal satisfying/failing witnesses.

| bounded universe | points | failure counts (dc/sv/pv/rp/gen/rr) | restriction statuses (nec/suff/open) |
|---|---:|---|---|
| base deterministic union (Stage2 12 + chain 6 + centralized 2) | 20 (28,034 instances) | 134/134/105/134/134/126 | 6/0/60 over 11 restrictions |
| separated communication/shared bandwidth | 13 (6,978 instances) | 37/37/27/37/37/33 | 0/0/42 over 7 restrictions |
| bounded stochastic (det vs lazy-half) | 2 (128 worlds) | 3/3/3/3/3/3 | 0/0/12 over 2 restrictions |
| async clock-free ring/complete k=2,3 | 4 (1,152 worlds) | 9/9/3/9/9/9 | 1/1/22 over 4 restrictions |

Base restrictions cover ring/chain topology restrictions (`ring_only`, `chain_only`, `ring_or_chain`, `ring_depth_le_1`, `chain_depth_le_1`, `ring_k2_only`), causal-depth and shared-organization bounds (`depth_le_1`, `shared_org_le_0`, `depth_le_1_and_shared_le_0`), components bound (`components_le_2`), and centralized-only. `centralized_only` is minimal restoring (necessary) for all six properties (empty failure set in two centralized points; vacuous for periodic/role where central points have no satisfying instance). Chain role_replaceability uses map-preserving topology automorphisms (same as Stage-2 role semantics); `chain_only` has 18 failure pairs (including intra-chain `chain_k2_d1` satisfying vs failing rules) and `chain_depth_le_1` has 6 failure pairs for role_replaceability, so both remain open; all other base restrictions also remain open with exact failure pairs. There are 0 sufficient base restrictions. Separated bandwidth family tests ring/complete communication-only vs shared-memory-only classes and finds all 7 restrictions open (42 open property-restriction pairs). Stochastic family has failure pairs for all six properties and both restrictions open. Async family yields necessary restoration for periodic_viable via `async_components_le_2`, sufficient via `async_ring_k2_only`, and open for the rest. Minimal witnesses for every failure/restriction are recorded and independently validated.

## 2. Adaptive lab beyond n≤6
36 cases (18 main n=2,3; 18 adversarial: n=4/5/6, four unreachable-state pairs n=2/3..5/6, four explicit n=7/8 witnesses) cover **four structurally distinct hidden classes** computed from raw delta: unique-terminal-scc (20 cases), unique-terminal-scc-unreachable-states (8), multiple-terminal-scc-unreachable (7), multiple-terminal-scc-reachable (1). Four n=7/8 cases are `s4_n7_unique_cycle`, `s4_n7_multiple_reachable`, `s4_n8_unique_unreachable`, `s4_n8_multiple_unreachable`. Raw public/hidden data, per-policy predictions, input transcripts, intervention transcripts, budgets, evals, abstention sets, and manifest hashes are stored.

| policy | unique cases | ambiguous | abstain | in-class wrong | out-of-class wrong | unique cells | compatible cells | abstain cells | input queries | intervention queries |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| passive | 8 | 22 | 0 | 0 | 14 | 185 | 391 | 0 | 0 | 0 |
| deterministic_budget4 | 29 | 0 | 5 | 0 | 10 | 496 | 0 | 80 | 58 | 0 |
| randomized_top3_budget4 | 29 | 0 | 5 | 0 | 10 | 496 | 0 | 80 | 59 | 0 |
| randomized_top2_budget5 | 29 | 0 | 5 | 0 | 6 | 496 | 0 | 80 | 58 | 0 |
| interventional_budget1 | 18 | 11 | 0 | 0 | 35 | 356 | 220 | 0 | 0 | 36 |

All five policies have zero in-class wrong cells. Randomized policies use explicit seeds (202731/202732) and deterministic SHA-256(seed:case:step) candidate-index draws over top-k query candidates; the verifier reconstructs every query sequence and intervention transcript from raw definitions. The intervention policy queries `edge_redirect_unreachable_probe` once per case, filters the n≤3 version space by existence of unreachable states, and records response/witness; verifier recomputes response from raw delta and filters independently.

Four non-identifiability pairs certify equal full traces up to length 6, unreachable state n in machine b, terminal SCC counts [1,2], structural classes [unique-terminal-scc, multiple-terminal-scc-unreachable], and no bounded query resolves the hidden class. Four intervention certificates show baseline inputs cannot reach state n, while reset-start and redirect-edge `(0,0)->n` interventions reach it in b and not in a (a has no state n); all four separate machines and include the explicit 2-vs-3 witness.

## 3. Lean and bridge
`Stage4Monotonicity.lean` compiles rc=0 with only propext/choice/Quot.sound and no forbidden tokens. It proves:
- `restriction_restoration_characterization`, `failure_prevents_monotonicity`, `monotone_filter_of_no_failure`, and concrete `restriction_sufficient_demo`/`restriction_necessary_demo`;
- `randomized_query_nonidentifiability` (conditioned on every seed/coin stream) and concrete `concrete_randomized_transcript_equality` for w1/w2;
- `intervention_probe_separates_witness`, `w2_redirect_reaches_two`, `w2_reset_reaches_two`, with w2 state 2 unreachable and w1 both states reachable;
- `stage2_bridge_classes_length=12`, `stage2_bridge_world_total=18688`, `stage2_bridge_formula=8^k`, `stage2_bridge_coverage` over all topology/k/depth combinations, `concrete_bridge_state_bounds` (2≤2^1, 3≤2^2), and combined `stage4_bridge_certificate`.

The Python verifier independently recomputes the bridge class table, counts, formula, coverage, state bounds from raw Stage-2 enumeration and matches the Lean theorem constants and JSON bridge fields.

## 4. Verification and scope
`verifier.py` (AST-checked to import no Stage-4 generator/observer/core modules) independently recomputes monotonicity point tables/failure pairs/restriction statuses/drop-clause minimality/witnesses and bridge; it validates all adaptive4 derived hidden fields from raw delta/output (trace tables, query outputs, terminal SCC counts, reachable/unreachable states, structural classes), public initial traces, main/adv merge, manifest `files`/`evaluations_sha256`/`raw_file_sha256`, policy query/intervention sequences, randomized draws, budgets, abstentions, evals, pair and intervention certificates. It rejects **58 distinct targeted tamper probes** including secondary fields and visualization metadata; raw hidden tamper with refreshed manifest is rejected by pytest. `check_stage4.py` passes root and `/tmp` with Stage-1–3 checkers green; pytest Stage-4 suite included. Stage-2 boundary SVG remains corrected (18,688 denominator, max bar 402≤560, metadata). Prior artifacts, root claims and manifests preserved; only living-doc manifest hashes refreshed.

Limits: monotonicity study is finite/bounded (20/13/2/4 points; async k≤3; stochastic only two points); open statuses are bounded results, not all-restriction impossibility claims; Lean bridge checks class cardinality/coverage/state bounds rather than re-enumerating every map; adaptive observers use n≤3 version space and deterministic/conditioned randomized strategies; intervention certificates are conditional on the declared Moore interface. No physics/agency/priority claims.
