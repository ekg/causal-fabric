# Stage 3 Report — Multidimensional Tradeoff Atlas and Robust Adaptive Identification

## 1. What was asked
Stage 3 derives a multidimensional necessity/sufficiency and tradeoff characterization over the Stage-2 18,688-world resource-indexed family plus explicitly bounded admissible classes, replaces the scalar `necessary_lower_bound` with per-dimension Pareto frontier data and minimal witnessing, extends the blinded three-team adaptive lab to budgeted variable-depth/multi-step policies on held-out and adversarial families up to n=6, and proves frontier and non-identifiability results in Lean under standard axioms only.

## 2. Tradeoff atlas
`atlas.py` imports the Stage-2 family definitions and recomputes every point from exact worlds; `verifier.py` independently recomputes the atlas from raw definitions without calling `atlas.py` for values. The atlas has **14 resource points**: 12 Stage-2 classes (ring/complete k=2,3,4 × depth 1,2) and 2 bounded centralized classes (1 site, 2 or 4 bits, 0 communication, depth 1, shared_organization 1). It covers **18,688 family worlds + 2 centralized instances = 18,690 classified instances**, 2,287 family re-encoding orbits, and all six properties.

| property | Pareto frontier | necessary points (all instances satisfy) | insufficient | implementation-contingent |
|---|---|---|---|---|
| distinction_closed | centralized_1site_2bit, ring_k2_d1 | centralized_1site_2bit, centralized_1site_4bit | 0 | 12 |
| static_viable | centralized_1site_2bit, ring_k2_d1 | centralized_1site_2bit, centralized_1site_4bit | 0 | 12 |
| periodic_viable | ring_k2_d1 | none | 4 | 10 |
| repairable | centralized_1site_2bit, ring_k2_d1 | centralized_1site_2bit, centralized_1site_4bit | 0 | 12 |
| generative | centralized_1site_2bit, ring_k2_d1 | centralized_1site_2bit, centralized_1site_4bit | 0 | 12 |
| role_replaceability | ring_k2_d1 | none | 2 | 12 |

For every property the frontier has per-dimension minimum/values/argmin classes; the atlas stores the full point table, dominated points, minimal satisfying witness, failing witnesses and explicit `classification` sub-record (`necessary`, `sufficient`, `implementation_contingent`, `resource_bound_sufficient`, `status`). **No scalar `necessary_lower_bound` key exists anywhere in results/atlas.** Every point has `sufficiency_points` false for uniform upward-cone sufficiency because every resource point's upward cone includes both satisfying and failing instances; point-level sufficient (at least one satisfying instance) is recorded separately and is true at 14 points for distinction_closed/static_viable/repairable/generative, 10 points for periodic_viable, and 12 for role_replaceability.

Example frontier data (distinction_closed): min components=1 at centralized_1site_2bit; min memory_bits=2 at centralized_1site_2bit and ring_k2_d1; min communication_degree=0 at centralized_1site_2bit; min causal_depth=1 at both; min shared_organization=0 at ring_k2_d1. Since centralization removes communication/shared-resource requirements, the frontier has two incomparable points and no single dominant resource profile.

## 3. Adaptive lab extension
`adaptive3_core.py`, `adaptive3_observer.py`, and `run_adaptive3_pipeline.py` run four policies over 32 combined cases (18 main n=2–3; 14 adversarial up to n=6 including unreachable-state pairs) with 16 held-out length-6 target queries per case. Observers execute in temp sandboxes containing only public corpora; static audits confirm no local/private imports or hidden access. The evaluator holds hidden state tables/full traces and mediates queries; all raw public/hidden files, predictions, transcripts, budgets and evaluations are persisted under `data/` with manifest SHA-256 hashes.

| policy | queries used | unique cases | compatible-set cases | abstain cases | compatible cells | unique cells | abstain cells | in-class wrong | out-of-class wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| passive | 0 | 8 | 21 | 0 | 341 | 171 | 0 | 0 | 4 |
| stage2_len3_budget3 | 71 | 10 | 17 | 0 | 80 | 432 | 0 | 0 | 36 |
| variable_depth_budget4 | 51 | 27 | 0 | 5 | 0 | 432 | 80 | 0 | 0 |
| multistep_budget5 | 52 | 27 | 0 | 5 | 0 | 432 | 80 | 0 | 0 |

All policies have **zero in-class wrong cells**. **Two policies improve both compatible-set ambiguity (80 → 0 cells) and out-of-class wrong cells (36 → 0)** relative to the Stage-2-style length-3 budget-3 policy. The five abstentions are structurally ambiguous out-of-class cases; abstaining is scored separately from ambiguity.

Four unreachable-state pairs (n=2/3, 3/4, 4/5, 5/6) carry explicit certificates: identical full traces up to length 6 from the start, machine b has unreachable state n, differing terminal SCC counts including unreachable states, and no bounded query resolves the hidden structural class (`no_bounded_query_resolves_class=true` all four).

## 4. Lean formalization
`Stage3Tradeoff.lean` compiles with `lake env lean` rc=0 and reports only `propext`, `choice`, `Quot.sound` axioms (no `sorryAx`/forbidden tokens). It proves:
- finite Pareto minimality equivalence and existence of a minimal satisfying point below every satisfying point (`paretoMinimal_iff_no_strict_smaller`, `exists_paretoMinimal_below`);
- the lower-bound/frontier characterization `LowerBound P prop L ↔ FrontierLowerBound P prop L` (`frontier_lower_bound_characterization`);
- finite bounded-class necessity/sufficiency characterizations (`necessaryAt_iff_no_failing`, `upwardSufficient_iff_no_failing_above`, `upwardSufficient_implies_sufficient`);
- a concrete five-point bounded class with two incomparable Pareto-minimal points, a dominated failing point, lower-bound and classification witnesses (`demo_pareto_frontier_has_two_incomparable_points`, `demo_lower_bound_rA`, `demo_rB_not_lower_bound`, `demo_frontier_lower_bound_equivalence`, `demo_classification`);
- general adaptive-query non-identifiability: if two machines agree on all words up to length k, every deterministic adaptive strategy with any finite budget querying only words of length ≤k produces identical transcripts (`adaptive_query_nonidentifiability`), plus concrete 2-state toggle vs 3-state unreachable-absorbing witness (`concrete_nonidentifiability`, `concrete_adaptive_transcript_equality`, `w_traces_equal_all_words`).

## 5. Verification and corrections
`verifier.py` independently recomputes atlas points/frontiers/witnesses/classification/visual metadata and, from raw public/hidden/prediction/transcript/budget files, every policy version space, prediction status, compatible-model count, recomputed query-selection sequence, query legality/budget, evaluation cell and pair certificate; it also recomputes hidden trace tables, query outputs, terminal-SCC counts and hidden classes from the raw `delta`/`output` machine tables and validates the real `files`/`evaluations_sha256`/`raw_file_sha256` fields of the adaptive manifest. It rejects **55/55 distinct targeted tamper probes**, including previously unchecked secondary fields (frontier rows, classifications, point counts, witness slots, budgets, policy summaries, nested Stage-2 baseline/improved/zero/pair summary fields, actual manifest hashes and file mappings), raw file manifests, pair blocks, scalar lower-bound insertion, observer audits, and boundary/Stage-3 visualization metadata. A dedicated contract test copies the raw data directory, tampers a hidden derived terminal-SCC count and refreshes the adaptive raw manifest hash, and confirms `verify_package` still rejects via `hidden_derived` validation against the raw `delta`/`output` tables. `check_stage3.py` is ROOT-based and passes from both repository root and `/tmp`; it verifies manifests, exact numbers, all earlier checkers, Lean compile/axioms, claims, allowed paths, root `claims.tsv` byte identity, and required docs/discoveries/visualizations.

Requested boundary correction: `notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg` now uses denominator 18,688 (not old 5,606), all six bars fit (max width 402 <= 560, viewBox 950×560) and embeds `<metadata>{"denominator":18688,"max_bar_width":560,"corrected":true,"source_stage":2}</metadata>`; `stage2/visualize.py` was corrected to a ROOT-based output path and dynamic denominator, and Stage-2 manifest refreshed. Stage-3 figures (`tradeoff_frontiers.svg`, `adaptive_policy_comparison.svg`, `nonidentifiability_pairs.svg`) embed deterministic metadata verified independently.

## 6. Limits and open questions
The atlas is finite and scoped to the 14 declared resource points; resource classes with higher depth, asymmetric topologies, shared memory bandwidth, stochastic rules, asynchronous/clock-free causalities, and broader role notions are not enumerated. Point sufficiency is existential, not universal upward sufficiency (which is false everywhere here). Adaptive observers have version space n≤3; out-of-class abstention is not a completeness theorem. Lean formalizes abstract finite frontier/demo classes and deterministic adaptive transcripts, not the full 18,688-instance Python enumeration or randomized strategies. Pair certificates are conditional on the declared Moore trace/intervener interface. No physical spacetime, biological agency, priority, or universal optimality claims are made. Full-text theorem-label debt from the Stage-1/2 source ledger remains explicit.
