# W8_AUDIT_FIXES — adversarial-review corrections, independent-verification reconciliation, and post-fix validation

*Wave-8 audit-fix note, `/home/erikg/causal-fabric`, 2027-01-02. This note records the corrections applied to Wave-8 notes/labs after `ADVERSARIAL_REVIEW_WAVE8.md` and `VERIFICATION_WAVE8.md`. Those two audit notes are preserved unedited as the pre-fix record. No prior-wave note, manuscript, Lean source or official W8-H `run_eval/` file was modified; no commit; no staged files.*

**Evidence labels.** **[A]** adversarial-review finding (read in this pass); **[V]** verification-pass finding (read in this pass); **[D]** definition/proof/correction recorded here; **[E]** exact finite computation rerun in this pass; **[H]** hand proof read/updated in a lane note; **[P]** primary source re-fetched/read in this pass (URL/locator stated); **[O]** open.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation, and which structures are necessary versus supplied, recoverable, or representation-relative? This pass does not open a new theory lane; it applies the independent adversarial/verification corrections so that the Wave-8 claims about constructional dependence, ULRF boundaries, task-language geometry, CTX/CNS obstructions, coding/hardening, blinded protocol accounting and the CPF alternative are stated with their exact hypotheses, scopes and protocol history.
2. **Alternatives and assumptions held open.** All Wave-8 carriers and competing formulations remain as declared in the lane notes (block-repair data, tree fabrics, BDPT ULRFs, anonymous regular graph fabrics, semiring realization data, graph/PES bases, functional-chart specs, coding/hardening models, synthetic typed fabrics, finite dynamical carriers, CPF). Corrections add hypotheses/qualifications and remove overstrong wording; they do not install a global clock, metric, dimension, lattice, topology, physical substrate, observer frame or quantum-gravity claim.
3. **What counts as advance, boundary, or failure for this pass.** *Advance:* making the load-bearing hypotheses exact (single-block damage in W8-A Lemma 2.6(b); branch richness/θ-recoverability in Prop. 1.2; per-phase labels in W8-B D1; max-degree-≤3/equality-count Hanf argument in W8-C; standard AMB/Carù Čech scope in W8-D; 10+6 residue accounting in W8-G; honest post-hoc verifier accounting in W8-H; actual W8-A comparison in W8-K) without changing the major negative/boundary conclusions. *Boundary:* the preserved no-go/boundary results and the uncorrected historical audit notes. *Failure:* silently editing official W8-H `run_eval` artifacts or frozen `PREREGISTRATION.md`, claiming the audit fixes prove a new positive criterion, overclaiming a counterexample as overturning the parity-vs-replica theorem, or treating check/hash/test counts as progress on the central question.
4. **Avoiding proxy progress.** The many checks, tests, hashes, file counts and rerun counts below are audit evidence only. The substantive content is whether each corrected statement is mathematically exact and scoped, whether the official protocol/artifact record is honest, and whether open items remain open.
5. **Unresolved and redirection.** The W8-A second-relation verdict is unchanged (no completed anti-spectator organized-generativity criterion; the sharpest positive target remains a semantic joint construction from ≥2 incomparable prior resources in a non-monotone carrier or restricted constructor class). W8-B positive ULRF table (`O-W7A-1`/`O-W8B-1`), W8-C representation-invariant geometry forcing, W8-D common CTX/CNS obstruction theory and ALT-E, W8-E general finite-PES base classification, W8-F asymptotic premium, W8-G remaining `r₂` intervals/residues, W8-H broader blinded classes, and W8-K non-monotone CPF remain open; the synthesis §7 next question is unchanged.

---

## 1. Corrections applied (finding → change → evidence)

| Finding | Lane | Correction applied | Post-fix status |
|---|---|---|---|
| **E1** | W8-A | Lemma 2.6(b)/Axiom D3 now require the **single-block-erasure hypothesis** (`|D|≤1`, `|S|≥3`) for coordinate-injective `Dep_ρ=∅`. Added exact counterexample: `S={0,1,2}`, `Q={0,1}`, `W={(0,0,0),(1,1,1)}` (all `π_i` injective, `obs` injective), `ρ` replica completion; with `D={0,1}`, `j=2`, survivors `(⊥,⊥,0)`/`(⊥,⊥,1)` agree outside `D∪{j}=S` vacuously and repair block `0` differently, so `2∈Dep_ρ(0)`. Exact values: family `{D={0,1}}` gives `Dep={0:[2],1:[2],2:[]}`; all `|D|≤2` gives `Dep=K3`; single-block `𝔇={∅,{0},{1},{2}}` gives `Dep=∅`. Lemma 2.7 and Theorem 3.1 use only `𝔇={∅,{0},{1},{2}}` and are unaffected; Prop. 3.4's `H(T)`/`F_B` exclusion qualified to single-copy-per-block damage `𝔇_1`. W8-A lab Part A adds six checks for the counterexample (`56/56` checks, 8 unittests; new `results.json` SHA-256 `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740`). | **Fixed**; parity-vs-replica/Theorem 3.1 unaffected |
| **E2** | W8-A | Theorem 4.2/Corollary 4.3 flipped to match Definition 2.2: `b≼_impl b'` iff a protocol for `b'` uses finitely many `b`-boxes (`b` at least as strong); chain `b_0 ≼_impl b_1 ≼_impl b_2 ⋯`; strict upward step is `b_{n+1} ≺_impl b_n` (`b_{n+1}` strictly stronger) and requires a new primitive; Corollary 4.3: every `b∈ℳ(b_0)` satisfies `b_0 ≼_impl b`. Parentheticals corrected; conceptual conclusion unchanged. Synthesis §1.1/§1.12/§5 updated. | **Fixed** |
| **G1** | W8-A | Prop. 1.2 restricted to branch-rich `(N1)–(N2)` and θ-recoverable `(R1)` staged data; `J` redefined recursively `σ_0=τ_0`, `b_m=(θ_{m-1},h(τ_{m-1},θ_{m-1}))`, `σ_n=(τ_n,b_1,…,b_n)` with `res^J_n` dropping `b_{n+1}` and restricting `τ_{n+1}` to `τ_n`; K preservation stated under `(R1)` (otherwise `Θ(n)` padding possible); `Const_1^{sep}` proof uses `(N1)` for old-non-determination and `(N2)` for fresh-non-determination; single-branch deterministic counterexample to automatic nondegeneracy recorded; lab Part D explicitly single-step (`|X|=4,|Θ|=2`), not recursive/stagewise/K-preservation. | **Fixed**; no-go message survives |
| **G6** | W8-A | Prop. 1.1(2) distinguishes syntactic constructor expression (only if the declared syntax may call the restriction maps `res_{i,n}`) from extensional function on realized type values; "same declared operations" qualified. | **Fixed** |
| **E3** | W8-B | D1(1) requires only **per-phase** injectivity of `lab:ℬ→Λ`; global injection removed. §4 clarifies `E1` shares label `1` across phases `Q0`/`Q1` and label `2` across `B2/B4/B5` (`branch_labels_unique_global=false`, `branch_labels_unique_per_phase=true`), and its 13-symbol alphabet has atomic tokens `Q0i`,`Q0d`,… (not substrings of `Q0`/`Q1`). Boundary theorems and lab/table/result hashes unchanged. | **Fixed** |
| **E4** | W8-C | Theorem 4.3(2) displayed realizer corrected to `a_1<…<a_n<b_1<…<b_n` and `a_n<…<a_1<b_n<…<b_1` (all `a` before all `b`, within-block reversed), matching the lab's `coordinator_realizer`. `dim_OM(C_n)=2` and non-forcing conclusion unchanged. | **Fixed** |
| **G2** | W8-C | Planarity Hanf sub-proof no longer requires `3N_base≥m`: after triangle blow-up and subdivision, all radius-`d` ball type counts are **equal** in the two graphs; Libkin Definition 4.23 threshold equivalence accepts equal counts below `m` (or both `≥m`), so no size threshold is needed. Wording changed from "cubic" to max degree `≤3` after subdivision (Theorem 4.24's hypothesis). Table wording updated to "max-degree-3 pair". | **Fixed**; conclusion unchanged |
| **G3** | W8-D | Theorem 6(2), title/headlines and scope now assert incompleteness only for the **standard AMB/Carù Čech obstruction hierarchy** (`H^1` and higher `2q+1` relative obstructions with coefficient presheaves) on the support presheaf, not every conceivable cohomology/support-presheaf invariant. Theorem 6(1) exact CHSH same-support no-go (every support-presheaf-factorable invariant) and Theorem 6(3) proper-reduction CNS no-go unchanged; §8 scope updated. | **Fixed** |
| **E5** | W8-G | `r_2(5,f)` headline corrected throughout: exact for **10 all-`f` residue classes** `f mod 16 ∈ {6,…,15}` plus **six isolated small values** `f=0,1,2,3,4,5` at `q=0`; width-≤2 brackets on remaining six residues `0,…,5 mod 16`. Theorem 2.6/2.7/Cor. 2.8 and ledger already agreed; §9 open list corrected to six residues. Lab/results unchanged (already 10+6+brackets). | **Fixed** (documentation only) |
| **G7** | W8-G | Proof of Theorem 5.2 clarified: local-support gives **neighbour-pattern weight ≥f** in `F_2^{d_A(v)}` after dropping the `v`-coordinate; the full projected `(d+1)`-vector has weight `≥f+1`. Coset/covering-radius inequality unchanged. | **Fixed** |
| **G4** | W8-H | Recorded preregistered verifier hash `362d53a1d17324e2967fe8f04a3092038f39c77ad0add9081cb7d352c68844c7` vs post-eval fixed `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`; archived two verifier-only bugs/reason/behavioral diff in `W8_H_blinded_round3/VERIFIER_HASH_DEVIATION.md` (pre-eval bytes not retained, so no fabricated byte diff); labelled `run_eval/verification.json` **post-hoc**, not preregistered. Official `run_eval/` untouched (18-file manifest byte-identical before/after; outer manifest SHA-256 `af12b70de98e6c26926a81277c9a9c6c8f3ea11a4fc0d1ac1a36be8d3ddab918`). Honest miss `h5_motif2_PR_ba_ge_0.80` (0.7917) and `generator.py`/`observer.py` replay-independence limitation preserved. `PREREGISTRATION.md` not edited. | **Recorded/labelled**; official files untouched |
| **G5** | W8-K | §5.6 marked **STALE AS ORIGINALLY WRITTEN** with historical text preserved and an actual post-W8-A comparison added: W8-A's direct `Dep_ρ` is stagewise separable/bolt-on (`Dep=∅` for `H(T)`/`F_B` only under single-block damage), its semantic preorders are downward (`b_n≼_impl b_{n+1}`; strict upward needs new primitive), no minimal-base development, no monotone-absorption escape. Theorem 4(4) latent-spectator example now says `{a,z}` is an organization only if the base already has `{a}` (as in lab `F_1=(a→a,a→∅)`; for `F_0=(a→∅)` no organization, `{a,z}` is not self-producing). No mathematical error found in Thms 1–5; lab/results unchanged. | **Fixed**; Theorems 1–5 unchanged |

**Audit notes preserved.** `ADVERSARIAL_REVIEW_WAVE8.md` and `VERIFICATION_WAVE8.md` were read in full and left unchanged as the pre-fix audit record. `VERIFICATION_WAVE8.md`'s W8-G documentation-only finding and W8-H verifier-hash observation are now resolved by the edits above. `ORCHESTRATION_LOG.md` remains an audit-metadata record and was not rewritten.

---

## 2. Primary-source checks performed in this pass (mandatory external verification)

These re-checks support the corrected G2/G3 scope statements; no new external theorem is claimed beyond the lane notes.

1. **[P] S. Abramsky, S. Mansfield, R. S. Barbosa, "The Cohomology of Non-Locality and Contextuality," `arXiv:1111.3620v2` (QPL 2011; EPTCS 95, 2012, pp. 1–14).** Fetched abstract `https://arxiv.org/abs/1111.3620`: the Čech cohomology class "vanishes if the family has a global section. Thus the non-vanishing of the obstruction provides a sufficient (but not necessary) condition for the model to be contextual." Confirms the scope used in W8-D Theorem 6(2): the standard obstruction is not a complete invariant.
2. **[P] G. Carù, "On the Cohomology of Contextuality," preliminary report PDF `https://www.cs.ox.ac.uk/files/8281/Article.pdf` (19 pp.; final version EPTCS 236 (2017) pp. 21–39, `arXiv:1701.00656v1`).** Read: §3 Prop. 3.1/Theorem 3.2 (vanishing of relative obstruction iff compatible family; `CLC⇒LC`, `CSC⇒SC`), §4 Conjecture 4.1 (Conjecture 8.1 of AMB) and explicit `SC ∧ ¬CLC` model on a `(2,2,4)` scenario (pp. 7–8 of the fetched preliminary report; EPTCS 236 §4 p. 28 in the adversarial-review verified copy), §5 Prop. 5.5 (`CLC^{q+1}⇒CLC^q`) and Prop. 5.6 ("No-signalling empirical models are cohomologically `q`-non-contextual for any `q>0`") p. 10. Confirms the standard-hierarchy incompleteness and no-signalling triviality quoted in W8-D Theorem 6(2); the exact CHSH pair of W8-D Theorem 6(1) is the separate stronger support-presheaf no-go.
3. **[P] L. Libkin, *Elements of Finite Model Theory* (Springer; book PDF dated February 7, 2012), `https://www.cmi.ac.in/~madhavan/courses/logic2012/reading/libkin-fmt-book.pdf`.** Read Definition 4.23 (threshold equivalence) p. 61/PDF p. 73: for every isomorphism type `τ` of a `d`-neighborhood, either both structures have the same number of points `d`-realizing `τ`, **or** both have at least `m`; "below the threshold, the numbers must be the same, but above it, they do not have to be." Theorem 4.24 p. 61/PDF p. 73: for each `k,l>0` there exist `d,m>0` such that for structures of degree at most `l`, `A ⇆^{thr}_{d,m} B` implies `A≡_k B`. Confirms the corrected W8-C G2 argument: identical `d`-type counts from the same gadget parameters satisfy threshold equivalence at `(d,m)` regardless of whether the common count is below or above `m`; max degree `≤3` (not cubicity) is the required hypothesis.
4. **Search/verification trail.** `web_search` queries: (i) `Carù On the Cohomology of Contextuality arXiv 1701.00656 Prop 5.6 no-signalling q-non-contextual`; (ii) `Abramsky Mansfield Barbosa cohomology non-locality contextuality abstract sufficient not necessary`; (iii) `Libkin Elements of Finite Model Theory Theorem 4.24 threshold Hanf locality definition threshold equivalence counts less than m`; then `fetch_content` on the three URLs above (Carù Oxford PDF, AMB arXiv abstract, Libkin book PDF) and `get_search_content` for the exact threshold-equivalence passage. Search snippets were used only as leads; all load-bearing statements above were read in the fetched primary/textbook sources.

---

## 3. Validation run in this pass — exact commands and results

All commands from `/home/erikg/causal-fabric` (lab commands shown with their `cd`).

| Scope | Command | Result |
|---|---|---|
| W8-A lab | `cd experiments/.../W8_A_constructional_dependence && PYTHONHASHSEED=0 python3 w8a_lab.py results.json && sha256sum results.json && PYTHONHASHSEED=12345 python3 w8a_lab.py results.json && sha256sum results.json && cmp results.json /tmp/w8a_postfix_pre.json && python3 -m unittest discover -s tests -v` | `checks: 56/56`; both runs SHA-256 `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740`; byte-identical `DETERMINISTIC_OK`; `Ran 8 tests ... OK` |
| W8-B lab | `cd experiments/.../W8_B_ulrf && sha256sum results.json tables/E1_ulrf.json && python3 -m unittest discover -s tests -v && sha256sum results.json tables/E1_ulrf.json` | table `7137b79d…f1c7`, results `00d7da68…3c95` unchanged; `Ran 7 tests ... OK` |
| W8-C lab | `cd experiments/.../W8_C_task_geometry && sha256sum results.json && python3 -m unittest tests/test_w8c_task_geometry.py -v && sha256sum results.json` | results `0c24f97e…af1d` unchanged; `Ran 11 tests ... OK` |
| W8-D lab | `cd experiments/.../W8_D_common_obstruction_or_alt_e && sha256sum results.json && python3 check.py && python3 -m unittest tests/test_w8_d.py -v && sha256sum results.json` | results `984c2ad0…1bcd` unchanged; `CHECK OK`; `Ran 13 tests ... OK` |
| W8-G lab | `cd experiments/.../W8_G_coding_hardening && sha256sum results.json && python3 independent_check.py && python3 -m unittest tests/test_w8g_coding_hardening.py -v && sha256sum results.json` | results `343f35f9…aa11` unchanged; `{"checks":377,"failures":[],"ok":true}`; `Ran 11 tests ... OK` |
| W8-H lab (official files untouched) | `cd experiments/.../W8_H_blinded_round3 && find run_eval -type f -print0 \| sort -z \| xargs -0 sha256sum > /tmp/w8h_runeval_pre_auditfix.sha256 && sha256sum independent_verify.py run_eval/verification.json && python3 -m pytest -q tests/ -p no:cacheprovider`; then copy `run_eval` to `/tmp/w8h_auditfix_copy`, run `python3 -I audit_blinding.py --run-dir /tmp/w8h_auditfix_copy` and `python3 -I independent_verify.py /tmp/w8h_auditfix_copy`, compare outputs to official; regenerate official manifest and `diff` | `independent_verify.py` `7d6f539b34a87883843528a9db722167f3b2f92a0eaaba977f98c6d457ce8712`; official `verification.json` `824276c3…a286e0`; pytest `5 passed`; copy audit `ok=true` (10 checks) and verifier `{"failures":[],"metric_mismatches":[],"n_checks":43,"n_failed_checks":0,"ok":true}`; copy `verification.json`/`blinding_audit.json` byte-identical to official; `diff` of 18-file official manifest empty (`RUNEVAL_UNCHANGED`; manifest SHA-256 `af12b70d…b918`) |
| W8-K lab | `cd experiments/.../W8_K_fresh_alternative && sha256sum results.json && python3 check_cpf.py && sha256sum results.json` | results `166eb592…9955` unchanged; `ALL CHECKS PASSED (140 independent checks)`; recomputed `n2`/`x4` counts match |
| Repo hygiene | `git diff --check`; `git diff --cached --name-only`; `git status --porcelain=v1`; trailing-whitespace scan of edited files | `git diff --check` RC 0, no output; staged list empty; only pre-existing Wave-8 untracked dirs + authorized Lean modifications shown; no new trailing whitespace in edited lines (three pre-existing trailing spaces at `W8-C_task_language_geometry.md:245-247`, untouched non-audit lines, remain) |

**W8-A lab exact new output.** Part A retains parity `Dep = {0:[1,2],1:[0,2],2:[0,1]}` / replica `Dep = ∅` for `𝔇={∅,{0},{1},{2}}`; the added `multi_block_replica_counterexample` has `W={(0,0,0),(1,1,1)}` coordinate-injective, `D={0,1}` witness `Dep={0:[2],1:[2],2:[]}`, all-`|D|≤2` `Dep=K3`, single-block `Dep=∅`; six added checks account for `56 = 50 + 6`. Independent unittests now `8` (one added method).

**Hashes after this pass (all other lab result hashes unchanged):**
- W8-A `results.json`: `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740` (was `019a7b5afedea81c6cc20622210b684009c10b1fc795b835773cc9079f3ff7bb`).
- W8-B `results.json` `00d7da68…3c95`; `tables/E1_ulrf.json` `7137b79d…f1c7`.
- W8-C `results.json` `0c24f97e…af1d`.
- W8-D `results.json` `984c2ad0…1bcd`.
- W8-G `results.json` `343f35f9…aa11`.
- W8-H `independent_verify.py` `7d6f539b…e8712`; `run_eval/verification.json` `824276c3…a286e0` (post-hoc); official `run_eval` manifest unchanged; `VERIFIER_HASH_DEVIATION.md` SHA-256 `0559bed0986d69e913f15e66061e0247f6673f75f431d335297c7074a92f1e81`.
- W8-K `results.json` `166eb592…9955`.
- W8-E/F/I/J were not edited and were not rerun in this pass; their prior verification results remain as recorded in `VERIFICATION_WAVE8.md`.

---

## 4. Changed files (this pass)

**Notes (all under `notes/computation_as_spacetime/wave8/`):**
- `W8-A_constructional_dependence.md` — E1/E2/G1/G6 corrections, lab evidence/hash/count update, audit revision note.
- `W8-B_ulrf_positive_or_obstruction.md` — E3 D1 per-phase labels, 13-token alphabet clarification, audit revision note.
- `W8-C_task_language_geometry.md` — E4 coordinator realizer, G2 planarity/Hanf/max-degree corrections, audit revision note.
- `W8-D_common_obstruction_or_alt_e.md` — G3 standard AMB/Carù Čech scope; exact CHSH support no-go retained; audit revision note.
- `W8-G_coding_hardening_exact.md` — E5 10+6 residue headline and remaining-residue list; G7 weight wording; audit revision note.
- `W8-H_blinded_round3.md` — G4 post-hoc verifier label, prereg-vs-fixed hashes, archive/manifest reference; honest miss/limitation preserved.
- `W8-K_fresh_alternative.md` — G5 §5.6 stale marker + actual W8-A comparison, Theorem 4(4) base qualifier, audit revision note.
- `SYNTHESIS_WAVE8.md` — audit revision paragraph; §1.1–§1.12, table rows, §4.3/§5/§7/§8 corrections and post-fix validation; non-completion/open items retained.
- `W8_AUDIT_FIXES.md` — this new note.

**Labs:**
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/w8a_lab.py` — Part A multi-block counterexample and six checks.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/tests/test_w8a_lab.py` — new counterexample unittest and updated 56/8 summary.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/README.md` — new check count/hash and counterexample description.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/results.json` — regenerated exact output; SHA-256 `81298092…2740`.
- `experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/VERIFIER_HASH_DEVIATION.md` — new archive of hash deviation, two verifier-only bugs/reason/behavioral diff, post-hoc label.
- `experiments/computation_as_spacetime/wave8/W8_H_blinded_round3/README.md` — post-hoc label, hashes, archive/manifest reference.

**Not modified:** `ADVERSARIAL_REVIEW_WAVE8.md`, `VERIFICATION_WAVE8.md`, `ORCHESTRATION_LOG.md`, `WAVE8_BRIEF.md`, any W7/W6/W5 note, any manuscript, any Lean source, any lab result other than W8-A's `results.json`, any official W8-H `run_eval/` file, `PREREGISTRATION.md`, `frozen_calibration.json`.

---

## 5. Residual risks and limits

1. **W8-A `J` proposition is now hypothesis-laden.** It is a no-go for the declared branch-rich/θ-recoverable class and encoding-relative; it does not assert `Const_1^{sep}` fails for every staged datum, and the lab only checks a single-step cross product.
2. **W8-A `Dep_ρ` hypothesis sensitivity.** Coordinate-injective `Dep=∅` holds only for single-block damage `|D|≤1` (`|S|≥3`); multi-block damage changes it (exact counterexample) and also changes `H(T)`/`F_B` if a two-deletion damage family is used. The parity-vs-replica separation and Theorem 3.1 use only `𝔇={∅,{0},{1},{2}}`.
3. **W8-H verification is post-hoc.** `run_eval/verification.json` is not the preregistered verifier artifact; the preregistered verifier's original bytes were not retained, so the archive records the behavioral diff/reason rather than a literal byte diff. Official `run_eval` files are untouched; honest miss and generator-replay limitation stand.
4. **W8-D scope.** The standard AMB/Carù Čech hierarchy incompleteness is primary-source-backed (re-fetched this pass); the exact CHSH pair is proved in the lab. Other cohomology theories or magnitude-sensitive invariants are not excluded. OCB `≤3/4` remains inherited, not reproved.
5. **W8-G open items.** The 10 exact all-`f` residue classes plus six isolated small values leave six bracketed residues; all-`n` `r₂(n,4)`/`r₂(n,6)` intervals remain open; database rows are `[R]` not reproved; no all-parameter claim.
6. **Unchanged overall status.** No completed anti-spectator organized-generativity criterion, no intrinsic geometry forcing, no common CTX/CNS obstruction theory/ALT-E, no general minimum-base classification, no exact asymptotic premium/coding regime, and no physical/quantum-gravity/curvature/agency/selection claim is established. The synthesis §7 next question is unchanged.

---

*End of W8_AUDIT_FIXES. All corrections are in Wave-8 notes/labs only; no commit; no staged files.*
