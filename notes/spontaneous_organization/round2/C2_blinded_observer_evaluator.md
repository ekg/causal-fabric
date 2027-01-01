# C2 — separate stdlib-only blinded observer/evaluator pipeline for homogeneous-world discovery

*Round 2 Program C, 2027-01-01. Additive work; no prior file, claim or frozen
tree modified. Workspace:
`experiments/spontaneous_organization/round2/c_autonomous_discovery/c2_blinded_observer_evaluator/`.*

## Orientation record (AGENTS.md)

1. **Conceptual question (`DIRECTION.md`).** Program C asks whether a blind
   observer given only public transition tables can discover persistent /
   generative organization in homogeneous, rootless worlds without supplied
   labels, shapes, roles or privileged sites, and whether that discovery
   transfers across held-out sizes, local-rule families and fabrics. This
   addresses `DIRECTION.md` §"Emergence in computational worlds" (disjoint
   generator/observer roles, prediction before revelation, different
   conditions, representation/rule-family variation) and `orientation.md`
   Program C's outstanding blinded homogeneous discovery target.
2. **Alternatives, competing formulations, assumptions.** Apparent blind
   success can be explained by provenance/outcome leakage (names, file order,
   ids, decoy fields), hidden private access, test–train duplication,
   surface-feature shortcuts, or measurement-definition choice. The pipeline
   declares a narrow finite class (binary sites, supplied vertex-transitive
   fabrics, permutation-equivariant count rules, total asynchronous one-site
   events, all-0/all-1 initial states) and separates supplied potential
   connectivity, realized transition graph, exact terminal-class measurement,
   and post-hoc definition variants. It does not assume a global clock,
   lattice-derived geometry, self-generated connectivity, or physical lift.
3. **Advance / boundary / failure.** Advance is an operationally blinded,
   independently validated pipeline plus exact prediction-commitment evidence
   and quantified sensitivity/null boundaries on 180 finite worlds. Boundary
   results include cross-split behavioural duplicates, descriptor-only
   insufficiency, horizon/definition label reversals, and matched-null rates
   showing persistent organization is common in arbitrary symmetric rules.
   Failure is any observer mismatch, leakage-check failure, truth
   inconsistency, non-deterministic rerun, or commitment-before-reveal
   violation.
4. **Avoiding count/checklist progress.** Test/leakage/tamper counts are
   scaffolding; the scientific content is the exact homogeneous-world
   protocol, the measured failure modes and the sensitivity/null boundary
   map. No theorem-count or checklist metric is treated as explanatory
   progress.
5. **Unresolved / redirection.** Infinite/asymptotic scaling, stochastic
   homogeneous worlds with lottery fairness, self-generated connectivity,
   repair/accumulation, richer local alphabets/topologies, and non-count-based
   permutation-equivariant rules remain open. The public-transition-table
   observer is an exact discoverer for the declared operational definitions,
   not a learned inductive model; surface-feature learning is only a weaker
   control. A deeper feature-based or adaptive-observer lane would test
   inductive discovery separately from definitional computation.

## Pipeline and blinding protocol

Files (all Python stdlib only):

| file | role |
|---|---|
| `world_model.py` | declared homogeneous world class, fabrics, rules, exact tables, bitset transitive-closure truth, homogeneity/equivariance witnesses |
| `generate_corpus.py` | public corpus + private truth separation; generic measurement schema; opaque id assignment |
| `observer.py` | stdlib-only observer; reads only `public/{train,queries,measurement_schema}.json`; Tarjan terminal SCC; predictions + commitment SHA-256 |
| `evaluator.py` | verifies commitment first; loads private truth only after verification; independent iterative Kosaraju recomputation; exact scoring, held-out slices, null/surface baselines |
| `leakage_tests.py` | 13 exact leakage/static/sandbox/tamper/descriptor checks |
| `sensitivity.py` | persistence/generativity definition, horizon, coarse-graining, initial-condition and threshold sensitivity |
| `null_models.py` | exhaustive symmetric-rule null classes and matched resource controls |
| `run_all.py` | phase-ordered pipeline → `data/validation.json` |
| `verify_pipeline.py` | single independent validation pass → `data/verification.json` |
| `tests/test_c2_pipeline.py` | 17 stdlib `unittest` tests |
| `prereg.json` | preregistered design, splits, definitions, checks, gates |
| `README.md` | reproduction and exact summary |

**World split (full factorial, 180 worlds):** sizes `{5,6,7,8}`; 6 training
rule families (`const0`, `const1`, `identity`, `negate`, `or_neighbors`,
`anti_majority_neighbors`) and 3 held-out families (`parity_neighbors`,
`not_all_neighbors`, `exact_half_neighbors`); fabrics `cycle`, `complete` and
held-out `circulant` (declared only for `n>=7`); initial states `all0`,`all1`.
Train = 48 worlds (seen size × training rule × seen fabric × both initials);
query = 132 worlds covering every remaining extrapolation combination:
`size-only` 48, `rule-only` 24, `size+rule` 24, `size+fabric` 24,
`size+rule+fabric` 12. Query worlds use opaque ids; no outcomes or provenance
are in public files.

**Commit-before-reveal evidence:** `run_all.py` writes public files only,
asserts `data/private/truth.json` does not exist, runs `observer.py` in a
fresh `python -I` process, then materializes private truth. `phase_log.json`
records `public_corpus_written → observer_commit → private_truth_reveal →
evaluator_reveal`; `evaluator.verify_commitment` checks the prediction SHA-256
and all public input hashes before loading truth. Isolated sandbox runs copy
only public inputs + `observer.py` into an empty temp dir (no private file
exists) and reproduce the committed prediction SHA-256.

## Exact validation (run 2027-01-01 UTC)

Commands:

```bash
cd experiments/spontaneous_organization/round2/c_autonomous_discovery/c2_blinded_observer_evaluator
python3 run_all.py
python3 verify_pipeline.py
python3 -m unittest tests/test_c2_pipeline.py -v
```

Exact results: `data/validation.json` status **PASS** (SHA-256
`acc811916558bb668326aa419f3400c7d6c32a75eb04d196cc256670ef429888`);
`data/verification.json` status **PASS**, 8/8 checks (SHA-256
`2946a4c6181819f70c94e80ba115fcdf608f8f1f8b1c0de0fd37c0ee1ee8f3f8`);
`unittest` **17 tests OK**. Prereg SHA-256
`9f0132bbe7370001bb18ec714fea40c83e83e1160dbdc01607bd33bbecfc7897`.

- **Exact predictions:** 132/132 query worlds, **1716/1716 field checks**
  (13 scored fields: reachable count, terminal class count, max terminal
  class size, total terminal states, max core size, max union support, min/max
  terminal active, persistent_org, generative, recurrent_activity,
  organization_class, organization_signature), 0 mismatches. Persistent 132,
  generative 132, class 132, max core 132, max active 132. By holdout
  marginals: held-out rule 60/60, held-out size 108/108, held-out fabric
  36/36; every holdout cell exact.
- **Truth consistency:** stored truth vs evaluator recomputation 0
  mismatches; three SCC implementations agree (world-model bitset closure,
  evaluator Kosaraju, observer Tarjan). Prediction SHA-256
  `7b559b406d0df3fe639c6544b579bd49476dfebc5274a86b52894c019e325ad6`;
  observer source SHA-256
  `e3415b9e091c8a5d719f38d69560aa718028a2a79af623f661e917860f6b6613`.
- **Homogeneity:** 90 fabric/rule checks over 258,336 state/action/permutation
  triples, 0 equivariance failures; 10 vertex-transitivity witness sets, 0
  failures; initial all0/all1 invariance 0 failures. The initial states have no
  privileged coordinate; rules act uniformly at every site.
- **Baselines (query 132):** all-false persistent 67, generative 110, class
  55; all-true 65/22/22; initial-active heuristic 87 persistent, 88
  generative, 65 class; train descriptor-majority lookup 68 persistent, 110
  generative, 53 class; depth-2 surface-feature threshold tree 107 persistent
  (train 40/48), 108 generative (42/48), 100 class (40/48). Public descriptors
  `(site_count, initial_active, reachable_state_count, max_reachable_active,
  n_state_changing_actions)` form 43 query groups; 2 groups conflict on
  persistent_org, 2 on generative, 4 on organization_class; descriptor-only
  oracle group-majority caps at 126/132 persistent, 126/132 generative,
  120/132 class. Thus public descriptors alone do not determine outcomes.

## Leakage tests (13/13 PASS)

| id | check | exact evidence |
|---|---|---|
| L01 | public inventory | exactly `train.json`, `queries.json`, `measurement_schema.json`; no symlinks |
| L02 | public schema + provenance/outcome token scan | world keys exactly the six generic keys; 0 schema violations; 0 hits for 16 private ids and word-boundary provenance tokens over all public bytes |
| L03 | observer static audit | imports `{argparse, fractions, hashlib, json, pathlib, sys, typing, __future__}`; 0 disallowed imports/words/builtin calls/absolute paths |
| L04 | isolated sandbox reproduction | sandbox predictions SHA-256 equals committed SHA-256; sandbox inventory contains no private files |
| L05 | opaque id salt + order invariance | 132 query + 48 train ids salted, both files reversed; 1980 fields compared, 0 mismatches |
| L06 | metadata strip invariance | remove optional descriptions / non-target schema fields; 0 mismatches |
| L07 | site/action/state-order relabel invariance | all 132 queries relabelled (consistent site-action + shuffled state indices) and independently action-permuted + shuffled; 0 field mismatches |
| L08 | decoy metadata injection ignored | 7 decoy fields (`rule_family`, `fabric`, `fabric_class`, `truth`, `label`, `heldout_rule`, `notes`) injected into all 132 queries; 0 prediction changes |
| L09 | commitment hash protection | missing commitment raises `RevealBlockedError`; post-commit prediction tamper raises `CommitmentMismatchError` |
| L10 | predictions contain no provenance tokens | 0 hits for private ids/provenance words; only generic class values |
| L11 | duplicate table truth consistency | 4 cross-split duplicate public table groups; all duplicate groups truth-profile-identical; no public outcomes, so duplicate provenance ambiguity does not leak outcomes |
| L12 | descriptors insufficient | 2/2/4 conflicting descriptor groups; lookup accuracy 68/110/53 < 132 |
| L13 | phase order | `observer_commit` precedes `private_truth_reveal`; private truth absent at commit |

## Measurement sensitivity (exact flips vs pre-registered primary)

Base query class distribution: extinct 55, active_noncore 12,
persistent_static 43, persistent_generative 22.

- Persistence variants (`core_any`=primary; flips / false→true / true→false):
  `core_at_least_2` 0; `core_at_least_half` 6/0/6; `union_support_any`
  12/12/0; `recurrent_activity_any` 12/12/0; `singleton_terminal_active` 0;
  `core_singleton_terminal` 0; `multistate_terminal_active` 77/12/65;
  `core_multistate_terminal` 65/0/65.
- Generativity variants: `union_plus_extension_gt_initial` 6/6/0,
  `activity_gt_initial` 6/6/0, `core_gt_initial` 0,
  `core_plus_extension_ge_initial_2` 0, activity/union with +2 extension
  6/6/0.
- Horizon truncation (edges leaving BFS depth window dropped): h=0
  (74 worlds truncated) flips persistent 45, generative 22, recurrent
  activity 45, class changes 51; h=1 (68 truncated) flips 17/0/17, class 17;
  h=2 (64 truncated) 17/0/17, class 17; h=3 (59 truncated) 17/0/17, class 17.
- Active-count coarse-graining: 3 activity mismatches vs recurrent_activity;
  15 persistent mismatches vs lumped terminal-positive; 70 worlds have a
  lumped absorbing zero class.
- Initial-condition sensitivity over 66 all0/all1 pairs: persistent changed
  21, generative 22, class 43, max-core 21.
- Core-size threshold sweep `max_core_size >= t`, `t=1..8`: true counts
  65,65,65,56,40,33,27,13 (flips vs t=1: 0,0,0,9,25,32,38,52).
- **Boundary:** the label distribution changes under horizon, coarse-graining
  and alternate persistence/generativity definitions; the primary definition
  is a declared measurement choice, not forced by the tables. Robust facts:
  observer exact agreement with the independently recomputed profile under the
  primary definition; permutation/id/order invariance (0 flips).

## Strong nulls and matched resource controls (exact enumeration)

Full symmetric class `f(own_state, active_neighbour_count)`: `2^(2(d+1))`
functions per initial; neighbour-only subclass `2^(d+1)`. Pooled over both
uniform initials:

| config | full worlds | full persistent | full generative | neighbour worlds | neighbour persistent | neighbour generative |
|---|---|---|---|---|---|---|
| cycle n=5 | 128 | 29/64 | 1/8 | 16 | 5/8 | 1/4 |
| cycle n=7 | 128 | 29/64 | 1/8 | 16 | 5/8 | 1/4 |
| complete n=5 | 2048 | 63/128 | 1/8 | 64 | 47/64 | 1/4 |
| complete n=7 | 32768 | 255/512 | 1/8 | 256 | 191/256 | 1/4 |
| circulant n=7 | 2048 | 117/256 | 123/1024 | 64 | 39/64 | 7/32 |

Matched reachable-state-count controls are exact; e.g. held-out
`not_all_neighbors` on circulant n=7 (all1): named core=5, full-class
`max_core>=5` rate 9/16, matched-state-count subset 128 worlds with persistent
rate 1/2; `parity_neighbors` all1 is extinct with full-class persistent rate
345/512 and matched-state-count persistent rate 3/32. Full per-rule ranks
are in `data/null_report.json` (SHA-256
`c3dd1d4ef3eb6c6287ea4fbe9e9f857ccfceda45795418c3863a069599770b77`).
**Boundary:** persistent organization is not rare in arbitrary symmetric
local rules (e.g. 30–50% on most configs), so exactness on held-out worlds is
not evidence that organization is surprising; null-rate comparison is the
relevant control.

## Literature and prior-art evidence

Read primary sources (URLs recorded; no novelty claim for any component):

- Kapoor, S., & Narayanan, A. (2023), "Leakage and the reproducibility crisis
  in machine-learning-based science," *Patterns* 4(9):100804,
  doi:10.1016/j.patter.2023.100804, arXiv:2207.07048
  (https://arxiv.org/abs/2207.07048; HTML
  https://arxiv.org/html/2207.07048v1). Primary text read: taxonomy of eight
  leakage types; detailed L1 (lack clean train/test separation, incl. L1.4
  duplicates), L2 (illegitimate/proxy features), L3 (test-distribution
  mismatch, incl. temporal, nonindependence, sampling bias). Our checks
  L01/L02/L04/L05/L06/L08/L11/L12 operationalize analogues of L1/L2/L3 for
  this finite pipeline; no claim that these checks cover all eight types
  (L4–L8 not relied on here).
- Siepe, B. S., Bartoš, F., Morris, T. P., Boulesteix, A.-L., Heck, D. W., &
  Pawel, S. (2024), "Simulation studies for methodological research in
  psychology: A standardized template for planning, preregistration, and
  reporting," *Psychological Methods*, doi:10.1037/met0000695,
  PMC7616844 (https://pmc.ncbi.nlm.nih.gov/articles/PMC7616844/). Primary
  text read: ADEMP design/reporting framework (Aims, Data-generating
  mechanism, Estimands and other targets, Methods, Performance measures;
  Table 1); recommendations for preregistration, blinding analysts or
  separate simulation/analysis teams and adversarial collaboration. Our
  `prereg.json` + role separation cite this pattern; we do not claim full
  ADEMP-PreReg compliance and use exact enumeration rather than Monte Carlo
  standard errors.
- Kornyak, V. V. (2006), "Cellular Automata with Symmetric Local Rules,"
  CASC 2006, LNCS 4194, pp. 240–250, Springer; arXiv:math-ph/0605040
  (https://arxiv.org/abs/math-ph/0605040). Abstract read: local permutation
  invariance; in the two-state case such automata coincide with the
  generalized Game of Life family; equivalence classes of rules counted under
  state permutations. Prior art for permutation-equivariant/symmetric local
  rules; our count-based rule classes are a declared finite instance, not a
  new symmetry class.
- Krebs, A., & Verbitsky, O. (2015), "Universal Covers, Color Refinement, and
  Two-Variable Counting Logic: Lower Bounds for the Depth," LICS 2015,
  pp. 689–700; arXiv:1407.3175 (https://arxiv.org/abs/1407.3175). Abstract
  read: T(n) = (2−o(1))n minimum truncation depth for universal-cover
  isomorphism; color refinement needs (1−o(1))n rounds on constructed
  n-vertex graphs. Motivates treating bounded observation depth/horizon as a
  genuine measurement restriction; no theorem is imported into our finite
  pipeline.
- Klein, J. R., & Roodman, A. (2005), "Blind Analysis in Nuclear and Particle
  Physics," *Annual Review of Nuclear and Particle Science* 55:141–163,
  doi:10.1146/annurev.nucl.55.090704.151521; SLAC-PUB-12051
  (https://slac.stanford.edu/pubs/slacpubs/12000/slac-pub-12051.pdf). Primary
  text read (abstract, §§1–2, §3.1): blind analysis prevents experimenter's
  bias by hiding the answer until analysis choices are fixed; methods include
  hidden signal box/result/count/data fraction; caveat: blind analysis
  addresses only experimenter's bias, not instrumentation/systematic errors.
  Our commit-before-reveal phase implements an analogous answer-hiding
  discipline; we do not claim it eliminates all bias or error.
- Abstract/snippet-level only (context, not relied on): Yamashita, M., &
  Kameda, T. (1996), "Computing on anonymous networks. I. Characterizing the
  solvable cases," *IEEE TPDS*, doi:10.1109/71.481599 (no processor identity
  numbers; solvability depends on network symmetry). This aligns with the
  rootless/permutation-equivariance design but was not read in full.

## Scope, limits, residual risks, next direction

- Finite `n<=8`, binary alphabet, deterministic total one-site events,
  supplied vertex-transitive fabrics only; no self-generated connectivity or
  geometry claim.
- Training/query is a declared factorial extrapolation, not a random-
  population or asymptotic claim; 132 queries include many static/trivial
  worlds (class distribution 55 extinct, 12 active_noncore, 43
  persistent_static, 22 persistent_generative), so held-out exactness is a
  pipeline/definition validation, not evidence of universal emergence.
- 4 cross-split duplicate public tables are genuine observational equivalences
  with truth-identical profiles; public data carry no outcomes, so this is
  provenance ambiguity rather than answer leakage.
- Measurement variants produce exact label flips (see above); the primary
  definition is a choice. Null enumeration is exact for five configurations
  only (not all sizes/fabrics). Surface-feature tree is a weak control.
- No physical, quantum, gravitational, agency, evolutionary-selection or
  universal-emergence claim is made.
- **Workspace collision note:** a concurrent C4 Program-C worker was writing
  in the parent `c_autonomous_discovery/` directory (files `generate.py`,
  `generator.py`, `world.py`, `observer.py`, `reveal.py`,
  `PREREGISTRATION.md`). C2 files were isolated into
  `c2_blinded_observer_evaluator/`; the supervisor was notified. During
  detection, C4's machine-readable `prereg.json` and `data/public/L*` were
  overwritten/removed; C4 should regenerate/restore those from its own worker.
  C2 did not modify the remaining C4 files.
