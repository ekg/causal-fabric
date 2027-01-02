# Wave-9 Audit Fixes — adversarial/verification corrections applied

*Wave-9 audit-fixes pass at `/home/erikg/causal-fabric`, 2027-01-02, HEAD `d0b661d0`. Scope: apply the corrections identified in `ADVERSARIAL_REVIEW_WAVE9.md` (findings E1–E8, G1–G7, and the minor W9-F diameter point) to Wave-9 notes and labs/tests, update `SYNTHESIS_WAVE9.md` with the corrections, adversarial/verification status and the `W9-E` gap, and record the manifest here. No commit; no staged files; no prior-wave or frozen file edited. W9-H official `run_eval` untouched; W9-I Lean sources unchanged; `W9-E` remains attempted/absent/incomplete (no note or lab created).*

**Evidence labels.** **[H]** analytic proof or exact hand calculation in this pass; **[E]** exact finite computation/tests rerun in this pass; **[H-hash]** SHA-256 read back in this pass; **[P]** primary source fetched and read in this pass at stated locators; **[I]** inherited recorded result; **[B]** boundary/counterexample; **[O]** open. Counts of tests, checks and hashes are audit evidence only, not progress on the central question.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation—distinctions maintained through interventions, transformations continuing, new organization arising and interacting under resource/intervention constraints—and which global spacetime structures are compatible with local computational relationships and which are necessary? This pass does not open a new conceptual frontier; it corrects the Wave-9 artifacts so that their stated boundaries, theorems and evidence are accurate before any further synthesis or manuscript use.
2. **Alternative explanations and assumptions held open.** The Wave-9 lanes retain their declared carriers and comparisons: semantic implementation structures and consuming assembly fabrics (W9-A); BDPT ULRF/WQO/bounded-resource classes (W9-B); finite graph carriers with supplied anchor/source/fault/radius versus anonymous fault-local observation (W9-C); convex-presheaf comparison data versus a common cohomology or ALT-E (W9-D); dense multipartite and block-separated coding/bridge/tensor classes (W9-F); finite coupled carriers with declared response functionals and A1–A7 (W9-G); synthetic finite blinded fabrics (W9-H); finite W8-A/W8-K Lean cores (W9-I); construction fabrics/antimatroids (W9-J). This pass adds no primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate, quantum-gravity, curvature, agency or selection claim.
3. **What counts as advance, boundary or failure for this pass.** *Advance:* no new conceptual advance is claimed here. *Boundary:* exact corrections that remove false/vacuous theorem statements and overstatements (notably `RFT_edge` at `R=∞`, singleton-outcome cycles, stale census numbers, impossible antecedents and unqualified gadget template claims), with exact counterexamples preserved in the notes and regression tests. *Failure:* leaving a headline theorem false under its literal reading, quoting stale numbers against the lab, or silently widening a scope; this pass corrects rather than widens any scope.
4. **Avoiding proxy progress.** The load-bearing tests of this pass are: (i) each adversarial finding is resolved in the primary lane note and, where executable, in an independent regression test; (ii) amended statements carry their exact hypotheses/counterexamples; (iii) `results.json` hashes are unchanged and all affected lane checkers/tests still pass; (iv) `W9-E` is recorded honestly as absent rather than invented; (v) open items and limits remain open. Test/check/hash counts below are audit evidence only.
5. **Unresolved and redirection.** No Wave-9 positive frontier is closed by this pass: the positive ULRF table remains open; W9-C's forced content remains a cycle-rank inequality/robustness class under the path-existence definition; W9-D leaves ALT-E absent, no common cohomology and no general fixed-domain hypergraph iff; W9-A's obstruction remains class-indexed with a definitional fixed-template clause and open escape routes; W9-F's premium ratios remain unimproved; W9-G remains conditional on A1–A3/A7a with no endogenous coupling dynamics; W9-J remains support-level with bounded census; W9-E remains attempted/absent/incomplete. The overall program is not completed.

---

## 1. Applied corrections ledger

All fixes below were applied to the lane notes; where marked **[test]**, an independent regression test was added to the lane's test suite without changing any producer or `results.json`.

| ID | Artifact(s) | Correction applied | Evidence / counterexample |
|---|---|---|---|
| **E1** | `W9-C_intrinsic_geometry.md` §2.1, §2.2, §4, §6, §7; `W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py` **[test]**; `W9-C` README | Redefined `RFT_edge(a,S,f,R)` to require, for every `|F|≤f` and `s∈S`, a **finite** `a–s` path in `G−F` of length `≤R` (equivalently `dist<∞` and `dist≤R`). Explicitly excluded the literal extended-real reading `dist≤∞` at `R=∞`. Theorem A now stated for `R∈ℕ∪{∞}` under this path-existence definition. Recorded the single-edge counterexample to the literal reading in the note and ledger. | Single edge `a—s`, `f=1`, `S={s}`, `R=∞`: literal `dist=∞≤∞` holds after deleting the edge, but `β₁=0<f` and there is only one edge-disjoint `a–s` path, so Theorem A would fail; under path-existence `RFT_edge` the single edge is rejected. Regression test verifies literal-vs-path-existence and that `rft(single,0,[1],1,∞)=False` `[H]/[E]`. |
| **E2 / G4** | `W9-D_common_ctxt_cns_or_alt_e.md` §1, Theorem 3(1)(3)(3b), proof, §5, §12; `W9_D_common_ctxt_cns/tests/test_w9_d.py` **[test]**; `W9-D` README | Qualified the graph-cover `iff forest` statement: it holds for binary outcomes, more generally when every cycle vertex has `|O_v|≥2`; tree gluing (acyclic ⇒ surjective) holds for arbitrary finite outcome sets. Added the triangle singleton-outcome counterexample `O_{v_0}={0}`, `O_{v_1}=O_{v_2}={0,1}` showing every pairwise-compatible family has a global extension. Qualified the Atserias–Kolaitis/Vorob'ev fixed-domain iff: the cited criterion is over `K`-relations and is not a fixed-domain theorem for degenerate domains; the probability reading requires normalization (`ℝ≥0`-relations of total mass 1) and the AK generalized Tseitin construction uses values `0,…,d−1` with `d≥2`, hence domains large enough for that construction. We do not assert a general fixed-domain hypergraph iff over arbitrary outcome sets. | Primary source re-read this pass: AK20 arXiv:2009.09488v1 §2.1 Example (normalization, Eq. (4)), §4.2 Theorem 3/4/5, Lemma 13/14, generalized Tseitin construction (`t:X_i→{0,…,d−1}`, `d≥2`). Counterexample: `P(0,y_1,y_2)=p_{12}(y_1,y_2)` extends every pairwise-compatible family on the singleton triangle. Regression test enumerates 35 denominator-4 rational-grid families and verifies extension `[P]/[H]/[E]`. |
| **E3** | `W9-J_fresh_alternative.md` §2.4, §5, §6 | Replaced stale census numbers (`8` unit rules; `74` nets; `30` capped; `44` finite; `15` rooted) with the current `results.json`/§3 values: 17 candidate rules, 308 nets total, 225 capped, 83 finite, 33 rooted antimatroids (`33/33` normal-form matches), 50 non-rooted. | `results.json["bounded_net_census"]` read back: `candidate_rules=17, nets_total=308, nets_capped=225, nets_finite=83, rooted_antimatroid_count=33, rooted_normal_form_matches=33, non_rooted_count=50` `[E]/[H-hash]`. Producer/checker rerun passed; hash unchanged. |
| **E4** | `W9-C_intrinsic_geometry.md` proof of Theorem A(3) | Corrected theta-graph vertex count: `f+1` length-2 paths have `V=f+3` vertices (`a,s` plus `f+1` internal), so `β₁=E−V+1=2(f+1)−(f+3)+1=f`. | Analytic arithmetic; regression test verifies `(V,E,β₁)=(4,4,1)` for `f=1` `[H]/[E]`. |
| **E5** | `W9-C_intrinsic_geometry.md` Theorem A(3), proof (3), §4 ledger, §6, §7 | Qualified the global `S=V\{a}` sharpness remark: for `f=1` the theta graph with 2 length-2 paths satisfies `RFT_edge(a,V\{a},1,3)` with `β₁=1=f` and `λ=2=f+1` (global sharpness holds); for `f≥2` deleting the two edges incident to an internal degree-2 vertex is an allowed fault and isolates that source, so `RFT_edge` fails. The obstruction requires two edge deletions and is qualified to `f≥2`. | Analytic check plus regression test on the 4-vertex theta graph (`f=1` true, `f=2` false) `[H]/[E]`. |
| **E6** | `W9-G_dynamical_coupling.md` (2.5), Cor. G1.1, proof (iii), §8 ledger; `W9_G_dynamical_coupling/tests/test_w9g_lab.py` **[test]**; `W9-G` README | Restricted Cor. G1.1 to **reachable** ordered pairs (`Π(x,y)≠∅`) whose directed paths cross the cut; same-side reachable pairs give `0`. Explicitly stated that unreachable pairs have `d_0^{use}=d_0^{avoid}=+∞` and `Δ` is undefined (`∞−∞`); corrected (2.5) first case to require `d_0^{avoid}<+∞`. Recorded the directed single-arc counterexample `u→v`, pair `(v,u)`. | Directed carrier with one arc `u→v`: `(v,u)` is separated by the underlying bridge cut but has no `v→u` path; both one-sided minima are `+∞`, so `Δ≠t`. Regression test checks this and the reachable crossing pair response `t=1` `[H]/[E]`. |
| **E7** | `W9-A_joint_construction.md` Proposition 4.1, Reading, §11 residual risk | Qualified Proposition 4.1(1): the set of **live token types** is finite and bounded by `|X|`; the observed stage types are bounded only under an observation hypothesis (`τ(A_n)` a function of live token multiset/support, e.g. one observed token type per stage). Without it, a history-derived growing record can have unboundedly many observed types even with finite `X`. Noted that `J(T)` has an unbounded type set for infinite `T`, so Proposition 4.1 does not apply to it. | Direct qualification; the main `J(T)` construction uses `X={M(p),A(p,a),B(p,b)}` over prefixes `p` of words in `T` `[H]/[D]`. |
| **E8** | `W9-A_joint_construction.md` Theorem 3.3(4), proof, Definition 2.4 semantic realizability clause, Definition 5.1 C2, Theorem 5.3(1), §11 residual risk | Restated Theorem 3.3(4) as a failure/weakened-hypothesis clause: under the stated hypotheses all `b_n∈ℳ(P_0)` already, so "if some `b_k∉ℳ(P_0)`" is impossible there; if the semantic realizability clause or base condition is dropped/violated, take least `k` with `b_k∉ℳ(P_0)` and conclude an external primitive outside `ℳ(P_0)` was supplied (with `k=0` covering `b_0∉ℳ(P_0)`). Added the base condition `β_0∈ℳ(P_0)` to the Definition 2.4 clause and `β_0∈P_0` (or at least `β_0∈ℳ(P_0)`) to Definition 5.1 C2; Theorem 5.3(1) now cites the base case. | Direct logical repair `[H]/[D]`. |
| **G1** | `W9-B_ulrf_positive_or_boundary.md` Theorem 4.2 proof | Supplied the missing mixed 0-only/3-only `V_i` case: if `V_i` contains nonempty `0^m` and `3^k`, then for any `u∈U_i`, `u(0^m3^k)^ω ∈ U_i V_i^ω` has infinitely many `0`s and `3`s and is not in `B(E2)`. Corrected the parenthetical for `0^n1^n2^n3^ω`: it has finitely many `0`s and infinitely many `3`s (`3^ω` has no `0`s; `0^ω` has no `3`s). | Analytic proof repair; non-ω-CFL conclusion unchanged [H]. |
| **G2** | `W9-B_ulrf_positive_or_boundary.md` §4.1 alphabet paragraph | Replaced "no token is a substring of another" with atomic **token-list** semantics: tokens are matched as whole symbols and token names are not decomposed into characters, so prefix relations among labels (`Q0`/`Q0i`, `Q1`/`Q1d`) are immaterial. | Wording correction; serialized `E2_ulrf.json` uses token lists `[H]`. |
| **G3 / G6** | `W9-A_joint_construction.md` §0.5, §5 heading, Theorem 5.3(2) template reading, §5.2 table, Theorem 4.4 proof, §9 Part B | Presented Theorem 5.3(2) as a **definitional finite-gadget template** (if the non-novelty stage structure is a fixed finite object preserved under stagewise product attachment, it is by construction a gadget and failure of finite-gadget exclusion follows from Definition 5.2), not a master obstruction; listed the escape routes (meaningful regularity, infinite-rank semantic closure, restricted constructor/encoding class, non-effective/unbounded primitives, alternative anti-spectator notion) and noted clause (2) does not cover them. Labelled the 256 repair patterns as the bounded two-stage-record sample (`16` branches × `4×4` damage choices over the two stage records of the depth-2 tree), not `4^{20}` over all 20 nonroot records. | Note-level qualification; lab count/scope confirmed by `joint_lab.py` lines 647–657 and `check_joint.py` 181–184; `results.json` unchanged `[E]/[H-hash]`. |
| **G5** | `W9-C_intrinsic_geometry.md` §1(a); regression test | Qualified the `C6`/`2C3` anonymous-view wording: they share degree-count/radius-0 data and portless unfolding views, but their rooted induced radius-1 (Hanf ball) views differ (`C3` triangle balls vs `C6` path balls). | Analytic/finite check; regression test asserts equal degrees/`vc(.,1)` and different `hanf(.,1)` `[H]/[E]`. |
| **minor W9-F** | `W9-F_premium_coding.md` §0.5, §2.1 Reading, §8.1; `SYNTHESIS_WAVE9.md` | Corrected multipartite diameter wording: `K_{f,…,f}` has diameter 1 for `f=1` (`G=K_m`) and diameter 2 for `f≥2`. | Analytic; `Δ=f(m−1)` remains unbounded [H]. |
| **W9-E record** | `SYNTHESIS_WAVE9.md` (top addendum, §1.10, §6.17, §8.5, §9); this file | Recorded `W9-E` as **attempted/absent/incomplete** with no note/lab and no result; W8-E prior open items stand; no W9-E lane invented. | Directory check: no `W9-E` note and no `W9_E_*` lab `[H]`. |

**No finding was left unaddressed.** Findings G7 (existence-not-algorithm wording in W9-B Theorem 2.2) required no change: the note's residual-risk 3 and §6.3 already state the WQO condition is semantic/non-effective and the proof is classical existence, not an algorithm; the `SYNTHESIS_WAVE9.md` wording retains that qualification.

---

## 2. Primary-source and web-search evidence

* This pass ran **no new external literature search** for the corrections: all lane findings are internal adversarial/verification items, exact analytic counterexamples, or internal lab/note consistency fixes. No priority/novelty claim is added.
* One primary source was re-fetched to check the W9-D/G4 qualification: **A. Atserias and P. G. Kolaitis, "Consistency, Acyclicity, and Positive Semirings," arXiv:2009.09488v1 (2020)**, `https://arxiv.org/html/2009.09488v1`, fetched with `fetch_content` (readable) and paged with `get_search_content`. Read/confirmed locators:
  - §2.1 Definition of `K`-relations and marginals; Example 1: finite `ℝ≥0`-relations with total mass `1` are probability distributions, and every finite non-empty `ℝ≥0`-relation normalizes to one (`Eq. (4)`).
  - §4.2 Theorem 3 (acyclic iff local-to-global for `K`-relations), Theorem 4 (equivalences (a)–(g)), Theorem 5 (= Vorob'ev Theorem 4.2), Lemmas 12–16.
  - §4.2 "Generalized Tseitin Construction and Proof of Theorem 3": non-conformal/non-chordal minimal hypergraphs are `k`-uniform and `d`-regular; the constructed `K`-relations use tuples `t:X_i→{0,…,d−1}` with `d≥2`, so the non-acyclicity construction requires domains with at least `d` values. The theorem statement does not spell out a fixed-domain size hypothesis; hence the note's qualification and its refusal to assert a fixed-domain hypergraph iff over degenerate domains.
* All other external statements remain inherited from the lane notes' verified `[P]`/`[P→]` ledgers; no source was re-fetched and no novel priority claim is made.

---

## 3. Validation: reruns, outputs, hashes

All commands were run from `/home/erikg/causal-fabric` with `PYTHONDONTWRITEBYTECODE=1` (the W9-B/W9-G commands were run in their lab directories as noted). Affected lanes were rerun after the edits:

| Lane | Commands run | Observed result |
|---|---|---|
| **W9-A** | `python3 experiments/computation_as_spacetime/wave9/W9_A_joint_construction/joint_lab.py experiments/computation_as_spacetime/wave9/W9_A_joint_construction/results.json`; `python3 .../check_joint.py .../results.json`; `python3 -m unittest discover -s .../W9_A_joint_construction/tests -p 'test_*.py'` | `all_checks_pass: True`; `results_sha256: 47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`; `ALL CHECKS PASSED (74 independent checks)`; `Ran 12 tests ... OK` |
| **W9-B** | from `W9_B_ulrf`: `python3 w9b_ulrf.py`; `python3 -m unittest discover -s tests` | `ALL_CHECKS_PASS: True`; `vass_monotonicity_checks: 1320`; `tm_steps: 6 tm_rules: 24`; `Ran 9 tests ... OK` |
| **W9-C** | `python3 .../W9_C_intrinsic_geometry/w9c_intrinsic_geometry.py`; `python3 -m unittest .../W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py` | `checks: 26/26`; `Ran 8 tests ... OK` (new regression test included) |
| **W9-D** | `python3 .../W9_D_common_ctxt_cns/experiment.py`; `python3 .../W9_D_common_ctxt_cns/check.py`; `python3 -m unittest .../W9_D_common_ctxt_cns/tests/test_w9_d.py` | experiment wrote `results.json` with same summary; `CHECK OK`; `Ran 18 tests ... OK` (new singleton-triangle regression test included) |
| **W9-F** | `python3 .../W9_F_premium_coding/experiment.py`; `python3 .../W9_F_premium_coding/independent_check.py`; `python3 -m unittest .../W9_F_premium_coding/tests/test_w9f.py` | `{"all_checks_ok": true, "sha256": "d7db137dc77ca7c981da263f478280d069cf30e12648a84f04a8a27eb48256bc", "bytes": 6499}`; `{"ok": true, "checks": 20, "failures": []}`; `Ran 8 tests ... OK` |
| **W9-G** | `python3 .../W9_G_dynamical_coupling/w9g_lab.py`; `python3 -m unittest discover -s .../W9_G_dynamical_coupling/tests -p 'test_*.py'` | `checks: 7/7`; `sha256: ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`; `Ran 9 tests ... OK` (new directed-bridge regression test included) |
| **W9-J** | `python3 .../W9_J_fresh_alternative/fabric_lab.py`; `python3 .../W9_J_fresh_alternative/independent_check.py` | `checks: 28 / 28`; `all_checks_pass: True`; `results.json sha256: f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`; `independent checks: 72 / 72`; `INDEPENDENT CHECK PASSED` |

**Hashes unchanged (read back after reruns) `[H-hash]`:**

- `W9_A_joint_construction/results.json` `47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b`
- `W9_B_ulrf/results.json` `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339`
- `W9_B_ulrf/tables/E2_ulrf.json` `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`
- `W9_B_ulrf/tables/VASS_example.json` `1ac94eadf9b388de281776a58b15e3431d13a11be6a522e258f1f7f27545e4f3`
- `W9_C_intrinsic_geometry/results.json` `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8`
- `W9_D_common_ctxt_cns/results.json` `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d`
- `W9_F_premium_coding/results.json` `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f`
- `W9_G_dynamical_coupling/results.json` `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`
- `W9_J_fresh_alternative/results.json` `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`

**Untouched artifacts confirmed by hash `[H-hash]`:**

- W9-H: `PREREGISTRATION.md` `f5887018f33ee3645c8182e848ac22271dc4b54fe0b7ef7f555bb8d56d23cbb6`; `frozen_calibration.json` `304f6e0280d6f613af0cb481c9dafe5c458120639a675e150f71567233928544`; `independent_verify.py` `8b7b0d84245d376d14900a4151823379cd89fda008b6dc7a966bed590ba60a68`; `run_eval/verification.json` `f7a30a6ab8cce2ca9c1b47a3654de25f326e9189fc4d7407ea7ad341d10dd168`; `run_eval/evaluation/evaluation.json` `64d34e46ad42456290184b44d1db32920b0dbe3a99babaa19dbbb1564c13ec6a`. Official `run_eval` was not rerun or edited.
- W9-I Lean: `proofs/lean/CausalFabric/Wave9Formal.lean` `0f701888c812b8145de29a15b5eb46e73711c0740ed2295bedcf6b0774e2ad17`; `Integration.lean` `009b6d5f20e18f4443f682a0b0dfef51c66b9858edfb516979969bf47751cb78`. Lean files were not edited and the Lean verifier was not rerun in this pass (unchanged from the recorded W9-I/W9 verification).

**Repository hygiene:** `git diff --check` returned RC 0 with no output; `git diff --cached --name-only` was empty (no staged files); `git status --short` shows only the pre-existing tracked W9-I doc/integration modifications and the untracked Wave-9 note/lab directories plus `proofs/lean/CausalFabric/Wave9Formal.lean`; no `__pycache__` directories remain under the Wave-9 note/lab trees; no commit was made.

---

## 4. Files changed in this pass

**Wave-9 notes edited:**

- `notes/computation_as_spacetime/wave9/W9-A_joint_construction.md` (E7, E8, G3, G6)
- `notes/computation_as_spacetime/wave9/W9-B_ulrf_positive_or_boundary.md` (G1, G2)
- `notes/computation_as_spacetime/wave9/W9-C_intrinsic_geometry.md` (E1, E4, E5, G5)
- `notes/computation_as_spacetime/wave9/W9-D_common_ctxt_cns_or_alt_e.md` (E2, G4)
- `notes/computation_as_spacetime/wave9/W9-F_premium_coding.md` (minor diameter)
- `notes/computation_as_spacetime/wave9/W9-G_dynamical_coupling.md` (E6)
- `notes/computation_as_spacetime/wave9/W9-J_fresh_alternative.md` (E3)
- `notes/computation_as_spacetime/wave9/SYNTHESIS_WAVE9.md` (in-place corrections, adversarial/verification addendum, W9-E gap, §9 addendum)

**New Wave-9 note:**

- `notes/computation_as_spacetime/wave9/W9_AUDIT_FIXES.md` (this file)

**Wave-9 labs/tests/READMEs edited (tests added; producers and results unchanged):**

- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/tests/test_w9c_intrinsic_geometry.py` (1 regression test; suite now 8)
- `experiments/computation_as_spacetime/wave9/W9_C_intrinsic_geometry/README.md` (test count 7→8)
- `experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/tests/test_w9_d.py` (1 regression test; suite now 18)
- `experiments/computation_as_spacetime/wave9/W9_D_common_ctxt_cns/README.md` (test count 17→18)
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests/test_w9g_lab.py` (1 regression test; suite now 9)
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/README.md` (test count 8→9)

**Not modified:** `ADVERSARIAL_REVIEW_WAVE9.md` and `VERIFICATION_WAVE9.md` (preserved as historical audit records); `ORCHESTRATION_LOG.md`; `WAVE9_BRIEF.md`; all W9-H files including official `run_eval/`; all W9-I Lean files (`Wave9Formal.lean`, `Integration.lean`, `README.md`, `CORRESPONDENCE.md`); any Wave-1–8 note/lab/manuscript/status file; root `claims.tsv`; no `W9-E` note/lab was created.

---

## 5. W9-E status (recorded honestly)

`W9-E` (`W9-E-minimum-base-general`, listed in `ORCHESTRATION_LOG.md` Dispatch 1) was attempted but not delivered. There is **no `W9-E` note and no `W9_E_*` lab directory**; `ls` confirms absence. No Wave-9 minimum-base result exists, and none may be cited. The prior remains W8-E: prefix-antichain lemma; strong proper ⇔ multiset proper; labelled/unlabelled weak proper ⇔ history-surjective; M-exact strictly stronger (`P_sep`/`P_split`/`P_double` separate); rooted source + M-exact ⇒ singleton fibres/isomorphism; graph-PES ↔ triangle-free connected graph covering dictionary and divisor criteria; infinite non-unique least-base family `P_k=S_k(W_prime)` (`|V|=18·2^k−2`, two non-isomorphic least proper-prime ACF bases of size `9·2^k−1` for every `k≥0`); join not an ACF; bounded `n≤6` census 0 non-unique. General finite-PES least-cardinality classification, M-exactness/strong-properness classification, flow/asymmetric carriers, observer resources, base lattice, W7 `n=4` incomplete search and bounded `n≤6` census remain `[O]`.

---

## 6. Residual risks and limits

1. **Corrections are note/test-level, not new theorems.** E1, E4, E5, E6, E7, E8, G1, G5 and the W9-F diameter point are analytic/definitional repairs; their regression tests are finite checks of the counterexamples, not proofs of the surrounding general theorems. W9-C's general Theorem A/B proofs, W9-B's non-ω-CFL proof, W9-D's primary-cited acyclicity criterion, W9-A's hand proofs and W9-G's proofs remain hand arguments as before.
2. **`RFT_edge` convention.** The path-existence definition is now explicit; the literal extended-real `dist≤∞` reading is excluded. Any future use of the clause must carry this convention, especially at `R=∞`.
3. **W9-D general hypergraph fixed-domain iff.** We did not assert an acyclicity iff for general hypergraphs over arbitrary/possibly small outcome domains: the primary-cited AK criterion needs normalization and enough domain values for its Tseitin construction. The graph-cover binary/|O_v|≥2 criterion and the singleton counterexample are exact; general fixed-domain classification remains `[O]`.
4. **No new external literature audit.** Only the AK20 primary source was re-fetched to confirm the W9-D qualification; other external locators remain inherited `[P→]` from lane notes and were not re-verified. No priority/novelty claim is made.
5. **Untouched gates not rerun.** W9-H official `run_eval` was not rerun or edited (hashes confirmed unchanged); W9-I Lean sources were not edited and the Lean verifier was not rerun in this pass (hashes confirmed unchanged; previous full pass recorded 23 modules/2146 constants/1251 theorems/984 probes/0 violations). No `__pycache__` artifacts remain under Wave-9.
6. **Open frontiers preserved.** All Wave-9 open items remain open: positive verified ULRF table (`O-W9B-1`); exact Petri/VASS ω-language class (`O-W9B-2`); broader ULRF classes (`O-W9B-3`); general interventional task classification/geometry value; no common cohomology/ALT-E; premium ratios unimproved; no endogenous coupling dynamics A6; W9-H three honest misses and effective-sample/isolation limits; W9-I finite-core/manual correspondence limits; W9-J support-level/`n≤4` limits; W9-E absent; overall program not completed.
7. **W9-E gap.** No Wave-9 minimum-base result exists; do not cite one. W8-E's bounded census and incomplete search remain bounded/open.
