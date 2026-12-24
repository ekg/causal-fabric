# Round-20 report — Baseline repair, constructive extensions and NecessaryOrganization Lean library

**Goal:** `my1mk1qt-wj99rf` · integrated snapshot to be verified by `REPRO_JOBS=16 bash tools/reproduce.sh --quick`.

## Milestone 1 — priority-zero baseline repair

- Standard message semantics (constants `q=1`; repeated discrete partitions): `G*` (n=4,m=7) witness `0011,0101,0110,0123,0123,0123,0123`, pairwise discrete meet, product `2^3·4^4=2048`; multiset optimum profile `(2,2,2,4,4,4,4)`. Distinct-only `2916=4·3^6` is labelled historical; the old arithmetic text `2·3^6=1458` is corrected.
- R4* with q∈[1,4] (and historical q∈[2,4]) = `1458`, profile `(2,3,3,3,3,3,3)`; R4*-only diagnostic log gap `log2(1024/729)≈0.490225` bits (distinguished from 11-bit exact/ceiling cost of the 2048 profile and 13-bit ceiling sum of R4* profile).
- R4c collision minima `a(1..4)=(6,2,1,0)`, disjointness `Σa≤6`, `q²2^a≥16` ⇒ `(Πq)²≥2^22`, so R4c=2048; combined `max(R4*,R4c)=2048` equals the exact optimum on all 22 declared pairwise rows; `Δ_combined(G*)=0`; product additivity retains. Old claims R19GAP-07/08/09/11 are preserved as refuted in `experiments/round19_gap/historical_ledger.md`; core/manuscript audits recomputed.
- Round-18 repairs (`round20_ca_repair`): Proposition 6.1 has the direct-product proof, word metric `j+|s|_n`, piecewise duality gap `((-j) mod d_n)-j`, degeneracies, and linear-vs-nonlinear depth scope; Theorem 6.2 has support/unit normalization, circular optimum `k+1/k+2`, sorted largest-gap proof/endpoints/floor-rounding, and exact case-specific defects. Manuscript `manuscript_cellular_spacetime.md` patched; historical R18 claims preserved.
- Independent `round20_baseline_audit` (13 checks/12 claims) verifies the repair and historical ledger; `round20_baseline_repair` (4 checks/9 claims) reproduces edge cases and solver cross-checks.

## Milestone 2 — constructive theory and experiments

| Lane | Claims/checks | Main contribution |
|---|---|---|
| `round20_foundation` | 13 / 9 | operational typed-DAG semantics, exact local quotient-factorization, capacity coding/witness reconstruction, P1/P2/P3 separation, hidden-assumption counterexamples |
| `round20_graph` | 16 / 12 | four-state partition/collision model, binary-cap iff 3-colourable, exact small graph catalogue, conditional citation-dependent high-girth local/global scope, `b²/local-k`, `t`-copy joint encoding |
| `round20_graph_theory` | 15 / 11 | proved weighted collision-alpha lower bound `C_w(H) >= 2W-3α_w(H)` and equality scope; sharp unweighted collision-budget profile relaxation `R20GT-06` (general weighted minimization open; weighted-budget converse refuted by C4); exact unweighted K/bipartite/cycle values; OA/homomorphism links |
| `round20_composition` | 13 / 20 | partial-domain continuation equivalences/transitivity failure, contextual equivalence, min-plus composition with conversions, fusion gaps, Pareto resource rules |
| `round20_csp_hierarchy` | 14 / 10 | join-tree theorem + RIP necessity, bounded-width/hierarchy inclusions (POC/MC/NVE1/HOL), holonomy/amalgamation/affine analysis, kernel-language simulation |
| `round20_algebra_ca_control` | 12 / 10 | linear/rank/matroid/tensor synthesis, corrected Rule-150 endpoints and layout support, interactive/Ashby/good-regulator scope, resource tradeoffs |
| `round20_ca_nonlinear` | 13 / 15 | nonlinear radius-one depth, layout-change charging, streaming/Mealy memory, higher-dimensional scope and explicit opens |
| `round20_solver_audit` | 10 / 43 | independent collision-set solver/auditor, witness verification, negative refutation trees, metamorphic tests vs Round-19 solver |
| `round20_solver` | 6 / 5 | second exact solver with explicit witnesses, checkable negatives, metamorphic tests and differential cases |
| `round20_prior_art` | 8 / 4 | 38-source ledger, 19 fetched files, 12 topics, 8 novelty verdicts, 7 uncertainty items, verified high-girth source records with scanned/metadata caveats, corrected G* relation |

## Lean deliverable

`NecessaryOrganization` (Mathlib-free; 12 modules + umbrella): Partition, Network, Realization, Interface, Relaxation, Graph, Gstar, Gluing, Linear, Rule150, Layout, Certificate. Wired into `proofs/lean/lakefile.toml`. `lake build` = 93 jobs; `lake build NecessaryOrganization` = 29 jobs. Checker `tools/check_necessary_organization_lean.py` passes: 123 public theorem probes with allowed axiom footprint `{propext, Classical.choice, Quot.sound}`, no forbidden tokens/imports/sorry/custom axioms/native_decide, acyclic import graph, theorem-map and claims schema coverage. `tests/test_necessary_organization_lean.py` 7 passed. NO-10/NO-11 are explicitly partial/open: no `FieldDuality` hypothesis or definitional `wordLength` coverage is present; finite-dim GF(2) duality generally and all-`n` Rule-150 unit/intersection/word-metric formulas remain open, with concrete `n=5,7` cyclic-ring checks and dimension-one GF(2) duality proved. Explicit open statuses remain for general claims and the Lean audit status of `2|V|-3α`.

## Snapshot and scope

- Claims: **5,457 total**, Round-20 **168** (130 proved, 20 independently reproduced, 12 conjectural, 6 refuted; 13 lanes + 17 Lean claims); Round-19 139; prior rounds preserved.
- Tests: **4,661 / 366 files** collected; targeted new-lane tests pass; Lean checker/tests pass.
- Manifests: 70 R16+373 R17+561 R18+88 R19+105 R20 hashes verified; `round20_verify_manifests` count 105.
- High-girth scalable separation is conditional on verified external spectral/Ramanujan existence sources in the source ledger, not an independently constructed family (LPS original scan has no text layer; Hoffman inequality corroborated secondarily); finite high-girth checks certify only finite instances.
- No priority, completed-theory, quantum/SR/physics, biological or agency claim. Open problems remain explicit (non-prime-power MOLS/unequal alphabets, stronger hierarchy/integrality gaps, all-`n` CA order/layout maxima, general nonlinear matched pairs, infinite-`X` compactness, weighted graph minimization beyond proved bounds, general finite-dimensional linear duality, all-`n` Rule-150, universal characterization beyond declared classes).
