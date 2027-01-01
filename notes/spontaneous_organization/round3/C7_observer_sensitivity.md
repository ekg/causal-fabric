# C7 — Observer sensitivity, impoverished observers, and leakage attacks on Round 2 finite worlds (Round 3, Program C)

*research-worker, 2027-01-01 UTC. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md); Round 3 orientation: [`orientation.md`](orientation.md). Source worlds: Round 2 C2 `c2_blinded_observer_evaluator/data/` (180 existing finite worlds; read-only). Additive; no Round 2 file modified. Workspace: `experiments/spontaneous_organization/round3/c_discovery/observer_sensitivity/`.*

**Evidence labels:** `[exact finite]` (exact enumeration/computation on the 132 query worlds), `[procedure]` (algorithm/definition comparison), `[negative]` (failed recovery or refuted stronger claim), `[boundary]` (scope limit or hard case), `[literature]` (primary source read; no novelty claim). Counts of tests, hashes, or checks are validation scaffolding, not progress measures.

## Orientation record (required by `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks what sustained, generative organization requires of a causal fabric and treats **observer equivalence** as central: the same observations may admit different realizations, and discovery claims must not depend on a privileged measurement procedure, feature set, or metadata channel. Round 2 Program C discovered (or failed to discover) organization from public transition data under specific definitions and features. C7 asks: **are the Round 2 discovery conclusions stable under alternative exact measurement procedures, alternative features, impoverished/partial observers, and leakage attacks on the same existing finite worlds?**
2. **Alternatives, competing formulations, assumptions.** Apparent stability can be an artifact of (i) one SCC implementation, (ii) one terminal-class/core/union definition, (iii) one feature set or learned model class, (iv) full observation horizon/action/site/initial-state access, (v) ID/file ordering or metadata decoys, (vi) duplicate public tables across train/query, or (vii) descriptor/provenance leakage. C7 declares these explicitly and tests them on C2's 180 finite binary worlds (`n=5..8`, supplied vertex-transitive fabrics, deterministic total one-site events), without assuming a global clock, metric, lattice, dimension, generated topology, or physical lift.
3. **What counts as advance, boundary, failure.** Advance is an exact sensitivity map: which Round 2 conclusions are algorithm/relabeling/decoy invariant, and which flip or degrade under declared observer restrictions. Boundary results include exact accuracy tables for impoverished observers, the 3 hard worlds shared by surface-1-NN and weight-projection failures, and provenance-leakage ceilings. Failure would be claiming a definition-free organization label, presenting leaked metadata as discovery, or claiming stability where an impoverished observer recovers the target. Negative results (e.g. surface features nearly but not exactly determine targets; action labels irrelevant to terminal-class measurement) count as results.
4. **Avoiding count/checklist progress.** The conceptual content is the stability boundary, not the number of variants, tests or tamper probes. We report exact matches/flips because they delimit which observer assumptions carry the Round 2 conclusions; we do not treat CAS/verification counts as discovery.
5. **What remains unresolved / redirection.** C7 audits only C2's existing transition-table worlds; C1's pair-kernel cards and C4's trajectory worlds are not re-observed (open cross-check). Also open: larger alphabets/topologies, generated connectivity, stochastic worlds, infinite/asymptotic limits, independent-team replication, and whether surface-feature near-determination persists out of the C2 factorial design.

## Summary (<=200 words)

On Round 2 C2's existing 180 finite worlds (132 query), all four exact SCC/terminal procedures agree with the committed C2 primary profile (1848/1848 fields; 0 mismatches), and full-site, full-depth, and action-union controls are exact (1848/1848). C2's definition/horizon/coarse-graining/core-threshold flips and 5-descriptor conflicts (2/2/4) reproduce exactly. Impoverished observers degrade target-dependently: horizon 0 gives persistent 87/132, generative 110/132, class 81/132; action prefix gives 103/126/103; site prefix k=4 gives 123/130/114; initial-oblivious keeps structure/persistent exact but generative/class only 89/132; weight projection 117/129/126. Action-blind union is exact, so terminal-class labels do not need action names. A richer 18-surface-feature 1-NN reaches 129/132 persistent, 132/132 generative, 129/132 class (5-descriptor 1-NN: 107/115/90), refuting any strong claim that surface features cannot predict outcomes; three worlds (`w0000`,`w0085`,`w0164`) are the shared residual with weight-core projection. Decoy metadata (static/true/wrong), ID salts, order reversal and state/action/site relabeling leave predictions unchanged; token scan is clean; sandbox reproduces commitment. Public descriptors leak provenance partially (some attributes exact), and 10 query worlds duplicate train tables; no public labels exist. C1/C4 not re-tested.

## 1. Source data and public-only protocol

- **Source:** `experiments/spontaneous_organization/round2/c_autonomous_discovery/c2_blinded_observer_evaluator/data/` — `train.json` (48 worlds), `queries.json` (132), `measurement_schema.json`, private `truth.json` (180 truth records). Public SHA-256: `queries a7019f94...e13c8`, `train b8dc5a66...e0a0a`, `schema 2c17cc4b...03ff`; private truth `c3cd3b1b...cd763`.
- **Observer purity:** `c7_observers.py` is pure (no file access/imports beyond stdlib `collections, fractions, hashlib, itertools, json, sys, typing`); `observer_cli.py` reads only its supplied queries JSON. `run_all.py` commits `data/pure_predictions.json` SHA-256 `ce2c703f83c791c74af30d66d88d4051400a4c2ba8fa8797fd7a5f61e4d82343` before reading private truth. An isolated `python3 -I` sandbox containing only `c7_observers.py`, `observer_cli.py`, `queries.json` reproduces the same SHA-256 (with and without static decoy metadata; inventory contains no private files). Phase log: `public_inputs_hashed -> observer_commitment_written -> sandbox_reproduction_before_truth -> private_truth_revealed`.
- **Methods:** four exact terminal-SCC procedures; primary C2 definitions plus 9 persistence/7 generativity variants and new variants; horizon `h=0..6` and max-depth; action-union, action-prefix, single-action; site-prefix `k=1,2,4,n`, all size-2 site subsets; active-count weight projection; initial-oblivious; graph-only; learned surface baselines (train labels as public training signal, query labels scoring only); decoy/ID/order/relabel/duplicate/token/source/sandbox leakage probes.

## 2. Exact procedures and controls `[exact finite]`

Primary observer compared to committed C2 truth on `13` scored fields plus `initial_active`: **1848/1848 field matches, 0 mismatches, 132/132 worlds exact** (C2 reported 1716/1716 on its 13 fields; the extra 132 are `initial_active`).

| exact procedure | worlds equal to primary | field mismatches |
|---|---:|---:|
| Tarjan (1972) recursive SCC | 132/132 | 0 |
| Kosaraju–Sharir iterative SCC | 132/132 | 0 |
| Boolean-closure (Warshall bitsets) mutual reachability | 132/132 | 0 |
| Reachability-characterization terminal classes (no generic SCC code) | 132/132 | 0 |

Controls: full-site projection `k=n` **1848/1848**; horizon at per-world `max_depth` **0 mismatches**; action-union observer (merge all action edges, forget labels) **1848/1848 exact**. Thus the primary terminal-SCC profile is algorithm-, state/action/site-relabeling- and action-label-invariant on these worlds; it is not an artifact of one SCC implementation or action naming.

## 3. Definition and feature sensitivity `[procedure]`

- **Exact reproduction of C2's committed sensitivity** (verified against `sensitivity_report.json`): the 9 persistence variants (`core_any` 0, `core_at_least_2` 0, `core_at_least_half` 6, `union_support_any` 12, `recurrent_activity_any` 12, `singleton_terminal_active` 0, `multistate_terminal_active` 77, `core_singleton_terminal` 0, `core_multistate_terminal` 65 flips), the 7 generativity variants (activity/union variants 6 flips; core variants 0), core-threshold sweep `t=0..8` (true counts `132,65,65,65,56,40,33,27,13`; flips vs `t=1` `67,0,0,0,9,25,32,38,52`), horizon `h=0..3` flips (persistent `45,17,17,17`; generative `22,0,0,0`; class `51,17,17,17`), and coarse weight counts (activity mismatch 3; persistent mismatch 15; lumped absorbing zero 70 worlds).
- **New variants (exact flips vs primary):** `persistent_majority_core_any` 0 (equivalent here); `persistent_intersection_all_terminal_core` 39 true→false; `persistent_two_core_terminal_classes` 26 true→false; `persistent_reachable_cycle_active_any` 29 false→true; `generative_reachable_max_gt_initial` 6 false→true; `generative_reachable_max_ge_initial_2` 6; `generative_union_support_gt_initial` 6.
- **Interpretation:** the primary label is a declared measurement choice, exactly as C2 concluded; no alternative definition is forced by the public tables. New variants show the flips are not confined to C2's original list (e.g. 39/132 worlds lose persistence if core is required to persist across all terminal classes; 29/132 gain if any reachable cyclic active state counts as recurrent).

## 4. Impoverished and partial observers `[exact finite]`

**Bounded observation horizon** (states reachable within `h` steps; edges leaving the window dropped):

| h | worlds truncated | persistent acc | generative acc | class acc |
|---:|---:|---:|---:|---:|
| 0 | 74 | 87/132 | 110/132 | 81/132 |
| 1 | 68 | 115/132 | 132/132 | 115/132 |
| 2 | 64 | 115/132 | 132/132 | 115/132 |
| 3 | 59 | 115/132 | 132/132 | 115/132 |
| 4 | 50 | 117/132 | 132/132 | 115/132 |
| 5 | 47 | 118/132 | 132/132 | 115/132 |
| 6 | 39 | 120/132 | 132/132 | 116/132 |
| max depth | 0 | 132/132 | 132/132 | 132/132 |

**Action access:** action-prefix `k=1,2,3` all give persistent 103/132, generative 126/132, class 103/132; single-action any-match is 103/126/103 worlds (action counts 5/6/7/8 actions for 12/12/54/54 worlds). Action-union `k=all` is exact 132/132. Thus losing *all* action labels does not change terminal-class targets, while losing actions (restricting to a subset) degrades class/persistence by 29/132 and generative by 6/132; action labels are not needed for the profile but full action coverage is.

**Site access:** observing only the first `k` sites and inducing the possible-transition projection graph gives persistent 101/113/123, generative 124/124/130, class 92/104/114 for `k=1,2,4`; full `k=n` is exact 1848/1848. Action-wise strong lumpability holds in 84/132 worlds for `k=1,2,4` (the same set; includes all 58 all-self-loop worlds). Over all 2946 size-2 site subsets, some subset matches persistent in 113 worlds, generative in 124, class in 104; all subsets match class in 98; none are action-wise lumpable in the remaining 48 worlds. Partial site observation is not a substitute for full state for any target.

**State/initial access:** active-count projection (merge states by Hamming weight) gives recurrent activity 129/132, persistent-has-positive 117/132 (15 flips, matching C2), persistent all-positive-terminal-core 129/132 (3 flips), generative 126/132 (6 flips); 70 worlds have a lumped absorbing zero. Initial-index-oblivious observer (full table/states, default `initial_active=0`) keeps all 1188/1188 structural fields (9 fields) and persistent 132/132 exact, but generative and class both 89/132 (43 false→true / static→generative flips). Graph-only observer (transition graph, no site bits/initial state) is exact on the four graph-structural fields 528/528; active/core/class targets are undefined without state information.

## 5. Surface-feature baselines and the three hard worlds `[exact finite][negative]`

Trained on 48 public train worlds, scored on 132 query worlds:

| model (public features) | persistent correct | generative correct | class correct |
|---|---:|---:|---:|
| train majority | 67/132 | 110/132 | 55/132 |
| 5-descriptor majority lookup | 68/132 | 110/132 | 53/132 |
| 1-NN on 5 C2 descriptors | 107/132 | 115/132 | 90/132 |
| 1-NN on 18 public surface features | **129/132** | **132/132** | **129/132** |
| 1-NN 18 features, tied-neighbour majority | 129/132 | 132/132 | 129/132 |
| depth-2 threshold tree on 18 features | 115/132 | 110/132 | 100/132 |
| best single-feature stump on 18 features | 107/132 | 110/132 | 95/132 |
| oracle descriptor-group majority (ceiling) | 126/132 | 126/132 | 120/132 |

- 5-descriptor groups: 43 query groups, 16 train groups, conflicting groups `2/2/4`; descriptor lookup matches C2's L12 exactly. The weak C2 conclusion "public descriptors alone do not determine outcomes" stands (ceiling <132; conflicts >0).
- **Sensitivity:** the strong claim that surface features cannot predict the targets is **not stable**. With 18 public surface features (self-loop counts, distinct-successor counts, active fractions, etc., all computable from the public table without SCCs) 1-NN reaches 129/132 persistent, 132/132 generative, 129/132 class; 106 query worlds have a nearest-neighbour tie and tied-majority gives the same accuracy. Thus exact terminal analysis remains the only *exact* procedure, but a rich surface observer is a near-perfect predictor on this factorial corpus; C2's 107/108/100 surface tree understates surface information.
- **Three hard worlds:** `w0000`, `w0085`, `w0164` are exactly the three 18-feature 1-NN persistent/class errors and exactly the three errors of the weight-projection all-positive-terminal-core observer. The other 12 of C2's 15 coarse persistent mismatches are recovered by surface features. These three worlds are where coarse weight classes merge positive terminal states with transient states of the same weight that can fall to 0; they are a boundary for both surface and weight observers.

## 6. Leakage, ordering, relabeling and duplicate probes `[exact finite]`

| probe | result |
|---|---|
| Public provenance-token scan (23 private tokens over raw train/queries/schema bytes) | 0 hits; 0 world-key violations (exactly 6 generic keys) |
| Decoy metadata: static / true / wrong injected in all 132 worlds | full observer bundle byte-identical in all three modes; 0 differing worlds |
| ID salt + file-order reversal | 132/132 world bundles identical after ID strip; order/ID blind |
| State-index / action-order / site-coordinate relabeling | 132/132 worlds equal, 0/1848 field mismatches each |
| Exact duplicate public tables | 30 duplicate groups (136 worlds); 4 cross-split groups; all truth-consistent; 10 query worlds have a cross-split train duplicate |
| Public initial state | infers `initial_kind` 132/132 (it is literally in the public state list) |
| ID-number / file-position stumps (trained on train) | persistent 65/67 vs majority 67; generative 108/109 vs 110; class 50/55 vs 55 — no gain |
| Isolated public-only sandbox | bundle SHA-256 equals commitment, with and without static decoys; no private files present |
| Static AST source audit | allowed imports only; `c7_observers.py` has no file-I/O calls; no non-docstring private/provenance literals in either observer file |

**Provenance leakage ceilings** (oracle group-majority over 43 query descriptor groups / train-descriptor lookup accuracy): `initial_kind` 132/132 (lookup 70), `n_sites` 132/132 (18), `heldout_size` 132/132 (24), `heldout_rule` 111/132 (72), `heldout_fabric` 103/132 (96), `fabric` 70/132 (48), `rule_family` 67/132 (12). So blinding is procedural and outcome-side; the public tables and descriptors do leak partial provenance (and `initial_kind` exactly), which matters if provenance correlates with labels in other corpora.

**Duplicate caveat:** public files contain no labels, so exact duplicates create provenance ambiguity rather than public answer leakage. If train labels were released, the 10 query worlds with train duplicates could have their truth profiles copied exactly; C2's duplicate groups are truth-consistent.

## 7. Stability verdict for Round 2 C2 discovery conclusions

| Round 2 C2 conclusion | C7 status |
|---|---|
| Public-only exact observer recovers all primary targets on 132/132 query worlds | **Stable**; 1848/1848 fields, four independent exact procedures agree, full-site/full-depth/action-union controls exact |
| Measurement definitions are declared choices; flips under alternative persistence/generativity/horizon/coarse-graining/initial conditions | **Stable**; all overlapping flips and core-threshold sweep reproduce C2 exactly; new variants add exact flips |
| 5 public descriptors do not determine outcomes (conflicts 2/2/4; lookup/ceiling below exact) | **Stable** for 5 descriptors |
| Surface features/weak trees are insufficient predictors | **Not stable in strong form**; 18 public surface features + 1-NN reaches 129/132/132/129; exactness still requires terminal analysis, but near-determination is a serious boundary |
| Leakage checks pass: no label/provenance tokens, metadata/ID/order/relabel invariance, double-split truth consistency | **Stable**; sandbox/commitment/decoy/ID/relabel all clean; descriptors leak partial provenance and duplicates would transfer if train labels were public |
| Structural graph quantities are representation-invariant | **Stable**; graph-only observer exact 528/528 structural fields |
| Observers need action labels/state initial index for terminal-class target | **Boundary:** action labels not needed (union exact); initial index needed for generative/class (43 flips) but not for persistent/structural; partial site/horizon access degrades target-dependently |

C1's H360 pair-kernel search and C4's trajectory study are **not** re-observed here; their primary negative discovery conclusions (no cumulative/self-maintenance organization; C4 H1 fail) are untouched by C7 and require their own observer-sensitivity run before any stability claim.

## 8. Literature and prior-art evidence `[literature]`

Primary sources read (no novelty claim for any component):

- Kapoor, S., & Narayanan, A. (2023), "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns* 4(9):100804, doi:10.1016/j.patter.2023.100804; arXiv:2207.07048 (`https://arxiv.org/html/2207.07048v1`). Read HTML main text and §2.4 taxonomy: L1.4 duplicates, L2 illegitimate features/proxies, L3.2 train–test nonindependence; Table 1 survey across 17 fields/329 papers. Used to label our decoy/duplicate/provenance checks; we do not claim coverage of all eight leakage types.
- Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012), "Leakage in data mining: Formulation, detection, and avoidance," *ACM TKDD* 6(4), Article 15, doi:10.1145/2382577.2382579; PDF (`https://www.cs.umb.edu/~ding/history/470_670_fall_2011/papers/cs670_Tran_PreferredPaper_LeakingInDataMining.pdf`) read abstract and §§3–5 (learn–predict separation §4.1; ID-correlation EDA warning §5; pp. 560–562 in PDF text). Grounds our distinction between legitimate public features and outcome/provenance leakage.
- Klein, J. R., & Roodman, A. (2005), "Blind Analysis in Nuclear and Particle Physics," *Annual Review of Nuclear and Particle Science* 55:141–163, doi:10.1146/annurev.nucl.55.090704.151521; SLAC-PUB-12051 (`https://www.slac.stanford.edu/pubs/slacpubs/12000/slac-pub-12051.pdf`, 30 pp.). Read abstract p. 1, four blind methodologies p. 9, hidden signal box §3.1 p. 12; caveat p. 10 that blind analysis addresses experimenter bias, not instrumentation/systematic errors. Our commitment/reveal order is procedural blinding, not a claim of eliminating all bias.
- Simonsohn, U., Simmons, J. P., & Nelson, L. D. (2020), "Specification curve analysis," *Nature Human Behaviour* 4:1208–1214, doi:10.1038/s41562-020-0912-z; PDF (`https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/33-Simonsohn-Simmons-Nelson-2020.pdf`, 9 pp.). Read p. 1 abstract/three steps and p. 2 on curated/selective specification samples. Grounds reporting all declared measurement variants rather than one.
- Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016), "Increasing transparency through a multiverse analysis," *Perspectives on Psychological Science* 11(5):702–712, doi:10.1177/1745691616658637; PDF (`https://stat.columbia.edu/~gelman/research/published/multiverse_published.pdf`, 11 pp.). Read pp. 702–703 (multiverse goals; garden of forking paths; processing choices). Grounds the definition/horizon/coarse-graining multiverse table.
- Kemeny, J. G., & Snell, J. L. (1976), *Finite Markov Chains*, Springer; Chapter 6 §6.3, Definition 6.3.1 and Theorem 6.3.2, p. 124 (chapter PDF `https://math.pku.edu.cn/teachers/yaoy/Fall2011/Kemeny-Snell_Chapter6.3-4.pdf`): partition lumpability iff for every block pair the row-sum probabilities are equal for all states in a block. Buchholz, P. (1994), "Exact and ordinary lumpability in finite Markov chains," *Journal of Applied Probability* 31(1):59–75, doi:10.1017/S0021900200107338 (Cambridge abstract; note correct DOI differs from the initially searched 10.1017/S0021900200106092): exact/ordinary lumpability and near-lumpability bounds. Grounds our action-wise strong-lumpability check for site projections.
- Yamashita, M., & Kameda, T. (1996), "Computing on anonymous networks, Part I: Characterizing the solvable cases," *IEEE Transactions on Parallel and Distributed Systems* 7(1):69–89, doi:10.1109/71.481599; PDF (`https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf`, 43 pp.). Read abstract, §1–§3 (views/similarity relation; Lemma 3 finite truncation; symmetricity; Theorem 1 leader election iff σ(G)=1; Theorem 2 edge election). Motivates treating bounded views/partial observation as a genuine access restriction; no theorem is imported as a claim about our finite deterministic transition tables.
- Algorithm sources for exact procedure variants: Tarjan, R. E. (1972), "Depth-first search and linear graph algorithms," *SIAM J. Comput.* 1(2):146–160, doi:10.1137/0201010 (PDF pp. 146ff; abstract and §4 SCC algorithm read); Sharir, M. (1981), "A strong-connectivity algorithm and its applications in data flow analysis," *Computers & Mathematics with Applications* 7(1):67–72, doi:10.1016/0898-1221(81)90008-0 (abstract read); Warshall, S. (1962), "A theorem on Boolean matrices," *JACM* 9(1):11–12, doi:10.1145/321105.321107 (PDF read; Boolean transitive closure theorem).
- Geirhos, R., et al. (2020), "Shortcut learning in deep neural networks," *Nature Machine Intelligence* 2:665–673, doi:10.1038/s42256-020-00257-z; arXiv:2004.07780 (abstract read only): shortcuts are rules performing well on standard benchmarks but failing transfer. Motivates treating near-perfect surface-feature 1-NN as a shortcut/sensitivity boundary, not as leakage.

## 9. Scope, limits, residual risks

- **Finite only:** C2's 180 worlds, binary sites, `n<=8`, deterministic total one-site events, supplied vertex-transitive fabrics; no asymptotic/infinite/generated-connectivity claim; no damage/repair/cumulative-organization claim.
- **Single-worker procedural blinding:** commit/reveal order and sandbox are mechanically enforced in this workspace, but this is not independent three-team replication; the worker saw Round 2 results before designing C7 (post-hoc, not preregistered).
- **Scope gap:** C1 and C4 were not re-observed; our stability verdict applies to C2's finite-world discovery conclusions and to the observer methodology tested here. C4's H1/H2/H4 failure and C1's H360 negative remain as recorded in Round 2.
- **Feature-model choice:** the 18-feature set was declared in C7 after reading properties of 1-NN/descriptor baselines; it includes legitimate public-table statistics (no SCC/terminal computation, no query labels). Other feature sets or classifiers may approach exact differently; the 129/132 result is a sensitivity warning, not a universal claim.
- **Hard cases:** only three worlds (`w0000`,`w0085`,`w0164`) resist both 18-feature 1-NN and weight-core projection; all conclusions are finite-corpus facts. 106/132 worlds have a 1-NN tie; tie-majority matches the declared first-index tie, but other tie rules could vary.
- **Leakage limits:** token scan and AST audit are syntactic; provenance ceilings use oracle group-majority (diagnostic upper bound), not a deployed attacker. Duplicates would become label leaks only if train labels were released; public initial state necessarily reveals `initial_kind` by construction.
- **No physical/quantum/gravity/agency/evolutionary-selection claim** is made; C7 is an observer/measurement robustness audit of finite organizational profiles.

## 10. Artifacts and exact reproduction

Workspace (`experiments/spontaneous_organization/round3/c_discovery/observer_sensitivity/`):
`c7_observers.py` (pure public-only observation variants), `observer_cli.py` (isolated public-only CLI), `c7_eval.py` (scoring, baselines, leakage probes), `run_all.py` (phase-ordered pipeline), `verify_c7.py` (independent verification), `tests/test_c7.py` (10 tests), `PROTOCOL.md`, `README.md`, `data/{commitment.json,pure_predictions.json,validation.json,verification.json,headlines.json}`.

```bash
cd experiments/spontaneous_organization/round3/c_discovery/observer_sensitivity
python3 run_all.py          # validation_pass true; bundle SHA ce2c703f...d82343
python3 verify_c7.py        # status PASS, 16/16 checks
python3 -m pytest -q tests/test_c7.py   # 10 passed
```

Verification checks: V01 bundle hash, V02 recomputation, V03 primary truth exact, V04/V05/V06/V07/V07b/V07c C2 sensitivity/descriptor/core-sweep/action-union, V08 procedure invariance, V09 full-site/full-depth controls, V10 structural observers, V11 leakage invariants, V12 sandbox, V13 phase/public hashes, V14 validation pass. No Round 2 files were modified; `git status` shows only additions under the C7 workspace and this note (plus pre-existing unrelated repository changes).
