# Adversarial Review — Wave 6 (Computation as Spacetime)

*Independent adversarial review of the Wave-6 artifacts at `/home/erikg/causal-fabric`. Read-only on all prior artifacts; only this note is created. No commit; no staged files; no novelty, physics, quantum-gravity, curvature, agency, selection or program-completion claim is made.*

**Reviewer evidence labels.** **[V]** verified in this pass by direct inspection/exact recomputation; **[P]** primary external source fetched and read at the stated locator in this pass; **[A]** assertion in an artifact that is neither proved nor independently verified here; **[R]** reviewer finding (error / overstatement / limitation).

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The governing question is what a causal fabric must afford for coherent, extended, *sustained generative* computation, while separating observable behaviour and interventions, causal realization, and geometric/mathematical representation. Wave-6 is a continuation cycle testing this through blinded discovery (W6-G), computability/presentability (W6-D, W6-B), uniform-rule coding and repeated-fault geometry (W6-C), minimum-base/observer recovery (W6-E), contextuality/nonclassical separation (W6-F), formal carrier bridges (W6-I), literature source closure (W6-H), operational factorization (W6-A), and synthesis (W6-J). This review asks whether the Wave-6 artifacts actually support their claims, and where they overclaim, leak information, repeat errors, or hide protocol weaknesses.
2. **Alternatives and assumptions held open.** I treated the declared carriers (rooted configuration structures, tree event structures, layered DAG families, finite graph carriers with supplied metrics, realization-geometry datums, Lean `LocalSystem`/`Fabric`/`ConstraintFamily` structures) as one specialization each, not as ontology. I did not assume supplied geometry, metric, dimension, clock, foliation, lattice, or frame is emergent. For the blinded lane I separated (i) the actual frozen cooperative observer from (ii) a protocol-aware adversarial observer, since the claims about "blind" and "no seed revealed" are information claims, not merely code-path claims. For computability claims I distinguished array codes, c.e. indices, semantic quotient types, and the oracle/code space; for coding claims I distinguished raw code size `A_2` from integer-bit redundancy and from linear achievability.
3. **What counts as conceptual advance, boundary result, or failure.** Advance: an exact theorem, counterexample, or protocol that changes what the next cycle can claim. Boundary: an exact obstruction (e.g. no faithful hereditary `Config.Fabric` of downsets; no finite-datum certificate for `CofAcc`; positive convexification gap only in fiber mode). Failure: a false statement, an unearned "resolution", a protocol that does not blind an observer who knows the protocol, an arithmetic/quantifier/version slip, or treating a construction-level repetition/accuracy number as discovery. Counts of tests, theorems, probes and Lean constants are audit evidence only, never progress.
4. **Avoiding proxy progress.** This review does not credit any lane for counts of tests, constants, source closures or accuracy. The load-bearing tests are: does the stated theorem survive the exact quantifier/type reading; does the protocol's claimed information barrier hold against a protocol-aware observer; do the finite witnesses actually satisfy the hypotheses; and are the claimed resolutions of prior open problems true at the stated level (event structure vs uniform local-rule table)?
5. **Unresolved / redirection.** The main unresolved items after this review are: (a) the uniform-finite-local-rule (ULRF) version of the conflict-robust positive-rate question `GA^{∀∞∃}` remains open, even though the finite-program computable-tree version is claimed (twice) in W6-D/W6-B; (b) W6-G's blinding design must be repaired (secret permutation/salt) before its blind claim is sound against a protocol-aware observer; (c) W6-D's undecidable-equivalence collapse example needs a typed code repair; (d) W6-A's total-premium universal bound must be corrected and propagated; (e) W6-J's central next-cycle question and "open" statements must be reconciled with W6-D/W6-B/W6-C; (f) the `Config.Fabric` carrier has no faithful hereditary bridge to causal downsets, so the "unified carrier" objective is only partially met.

---

## 1. Scope, files read, and checks performed

**Wave-6 notes read in full or at the cited sections:** `WAVE6_BRIEF.md`; `W6-G_blinded_unseen.md`; `W6-D_conflict_generativity.md`; `W6-B_cofinal_accumulation.md`; `W6-C_uniform_geometry.md`; `W6-E-minimum_base.md`; `W6-F_unified_or_ALT_E.md`; `W6-I_formal_bridge.md`; `W6-J_fresh_synthesis.md`; `W6-A_operational_premium.md`; `W6-H_source_page_maps.md` (opening/summary); `W6_EXPLORER_TENSOR_GEOMETRY.md`; `W6_CONSISTENCY_CORRECTIONS.md`; `W6_L1_NAME_FREE_CORRECTION.md`; `R4_PROTOCOL_CORRECTION.md`; `ORCHESTRATION_LOG.md`.

**Labs/code inspected:** `W6_G_blinded_unseen/{PREREGISTRATION.md,generator.py,observer.py,evaluator.py,run_experiment.py,independent_verify.py,tests/test_w6_g.py,run_eval/*}`; `W6_A_operational_premium/{w6a_lib.py,experiment.py,independent_check.py,r12_strict_recheck.py,results.json,tests/}`; `W6_E_minimum_base/{minimum_base.py,results.json}`; `W6_F_nonextensive/{results.json,experiment.py}`; `W6_C_uniform_geometry/results.json`; `proofs/lean/CausalFabric/{Bridge.lean,Resources.lean,Integration.lean,Config.lean,ConflictStructures.lean,Observers.lean,Compatibility.lean,SustainedGeometry.lean}` and `/tmp/cf_verify_w6.json`; `experiments/computation_as_spacetime/wave4/R4_noports/protocol_artifacts/` and hashes; `R9_explorer/template.html` / `index.html`.

**Independent read-only checks actually run (commands in §7):** `sha256sum` of W6-G prereg/outputs/evaluator/verifier and W6-A/R4 hashes; an independent script that reconstructed W6-G's shuffled `build_spec("eval")` and matched it position-by-position to `truth_private.json` (144/144, including seeds); exact brute-force computation of the doubling cover of `Q4` (confirmed `3`); independent re-implementation of the Baumeler–Wolf 488 total-order deterministic environments, logical consistency and `L` distribution (matched exactly); exact evaluation of the Mermin separator values; exact role of `R12` strict recheck and W6-A `independent_check.py`; inspection of R12 `verify` source. I did not run the Lean compiler from scratch; I read the preserved verification report and the new Lean source, and I checked hashes/report consistency.

**External primary sources fetched and read this pass [P]:** Binns, *Π⁰₁ classes with complex elements* (Lemma 2.10, Theorem 2.13, Cor. 3.7, Thms 3.8–3.9); Brodhead–Cenzer, *Effectively Closed Sets and Enumerations* (p. 2 Σ⁰₃-completeness quote; Numbering 2); Downey–Miller, *A basis theorem for Π⁰₁ classes…* (pp. 1–3, complement of universal-test level); Baumeler–Wolf, *The space of logically consistent classical processes without causal order* (Eq. (97), Eq. (98), Def. 6, Thm. 7, Ex. 4, 3/4 bound); Mermin 1990 (Eq. (4) p. 3374); Fagin 1977 (Theorem 1 p. 266, Proposition 3 p. 271); Grassl `codetables.de` queries `[15,8]`, `[16,8]`, `[17,8]`; Siewert dissertation metadata (year 2000). Unverified/left as inherited: Cholak/Downey lecture-note `R_c` and Schnorr-characterization locators; Barmpalias–Lewis–Ng p. 389; Becher–Grigorieff; Shum/other coding sources; W6-H journal page maps (explicitly `[O]` there).

---

## 2. Findings ranked by severity

### HIGH-1 [W6-G] Deterministic bundle order + public-id hash scheme leak the entire truth/seed mapping to a protocol-aware observer

**Where:** `notes/computation_as_spacetime/wave6/W6-G_blinded_unseen.md:24` ("no family/rule/seed/block/config/dimension/truth metadata"); `experiments/computation_as_spacetime/wave6/W6_G_blinded_unseen/PREREGISTRATION.md:55` ("No seed is revealed in public data"), `:69` ("Bundle example order is shuffled; `public_id` is opaque (`SHA256(...)`) , carries no family/config/block/seed"); `generator.py:33,173-189,212,232-246`.

**Why it fails.** `build_spec("eval")` constructs `spec` in deterministic order (block, replicate, config, family), then shuffles it with `random.Random(_seed_int("W6G_PUBLIC_TOKEN_v1|bundle_order|eval"))`, a seed computable from the fixed public constant `TOKEN_DOMAIN` and the known split. `generate_all` then iterates that shuffled `spec` in order and assigns `public_id = SHA256("W6G_PUBLIC_TOKEN_v1|eval|index")[:16]`. Therefore:
- the bundle position alone identifies the `(block, replicate, config, family, seed)` item in `build_spec("eval")` for anyone who knows the public generator protocol;
- `public_id` also encodes the shuffled index (zero formula mismatches found);
- no metadata key or forbidden token is needed, so A1 passes while the truth is recoverable.

My exact check: zipping `public_fabrics.json["examples"]` position-by-position against `generator.build_spec("eval")` reproduced truth fields (`family`, `block`, `seed`) on **144/144** examples; the `public_id` formula matched all 144. The frozen observer did not exploit this (it is id-invariant), so the recorded 144/144 predictions are not fabricated; but the claim that the lab is "blinded" and that "no seed is revealed in public data" is false in the protocol-aware/adversarial sense. This is a design-level leakage, not merely a metadata-schema issue.

**Classification:** actual protocol design vulnerability + overstatement of blinding.

**Recommended correction.** Generate a secret random permutation/salt (e.g., `os.urandom(16)` held by the orchestrator, committed as a hash before the observer runs) for both the bundle order and `public_id` tokens, or commit to a truth-independent permutation before generation; do not derive the permutation from a public constant. Either way, state that isolation/blinding is only for the frozen cooperative observer unless a secret is used. Re-run the official eval with the repaired scheme; predictions should be unchanged (the observer is order/id-invariant), which makes the claim sound without changing the scientific result. Add a bundle-order permutation audit.

---

### HIGH-2 [W6-G] The pre-registered AUC overlap check is one-sided and passes extreme anti-overlap; "8/9 S1 sub-checks pass" hides a second substantive miss

**Where:** `PREREGISTRATION.md:119` (S1(iii): "slope distributions for 2D and random controls overlap: median `cone_exponent` difference ≤ 0.15 and AUC(2D vs control | `cone_exponent`) ≤ 0.75"); `evaluator.py:296-297` (`median_slope_diff...<=0.15`, `auc_2d_vs_none<=0.75`); `W6-G_blinded_unseen.md:49` ("8/9 S1 sub-checks pass ... solely for the median-slope-difference sub-check"), `:53`, `:47`; `README.md` results table.

**Why it fails.** "Overlap" is a two-sided claim: AUC should lie near 0.5 (e.g. |AUC−0.5| ≤ 0.25, or 0.25 ≤ AUC ≤ 0.75). The evaluator checks only `AUC <= 0.75`, which is satisfied by *any* negative separation, including the observed `AUC=0.171875`. The observed sign is unambiguous: 2D slopes are systematically **lower** than control slopes (AUC 0.172 means P(2D > control) ≈ 0.17). The median difference is 0.17747 > 0.15 (miss), and the AUC is 0.172, which is strong evidence *against* overlap, not partial support. Counting the AUC check as passed because the one-sided inequality holds is formally true under the frozen script but scientifically misleading; the natural two-sided overlap sub-prediction fails on both the median and the AUC. The note's own narrative ("the pre-registered 'overlap' framing is not supported as stated") recognizes this, but the "8/9" headline and the phrase "solely for the median-slope-difference sub-check" understate the failure.

**Classification:** protocol/prediction-interpretation error (mis-specified pre-registered criterion); overstatement in reporting.

**Recommended correction.** Preserve the frozen check but report S1(iii) as **failed** on both median (0.17747 > 0.15) and AUC (0.1719 far from 0.5; the one-sided `≤0.75` check is non-informative for overlap). State explicitly that the one-sided AUC inequality was a pre-registration design error and that the observed data refute overlapping distributions. Do not claim 8/9 support for S1; the surviving surprise is the naive-classifier false-positive rate (48/48 controls called 2D).

---

### HIGH-3 [W6-D] Blanket complexity assertion for non-arithmetical `~` is unproved and conflates formula syntax with lightface complexity

**Where:** `W6-D_conflict_generativity.md:252` ("if `~` is non-arithmetical, `NGA_~` is defined set-theoretically but is not arithmetical in `c`"), `:271` ("non-arithmetical `~` makes `NGA_~` non-arithmetical in `c`"), `:314` (F6: "for non-arithmetical `~` it is not arithmetical").

**Why it needs qualification.** The note moves from "the defining formula uses `~`" to "`NGA_~` is not arithmetical in `c`". If `~` is a non-arithmetical relation on `ω`, the formula `¬∃e[Tot(e) ∧ ∀n (φ_e(n) ~ c_n)]` is indeed not an arithmetic formula over `(+,×,c)` alone. That is a syntactic fact about the displayed definition. It does not by itself prove that the resulting set `{c : NGA_~(c)}` is non-arithmetical in the lightface sense: a non-arithmetical equivalence relation can carry substantial semantic collapse (the note itself demonstrates collapse for the arithmetical `Π⁰₂` relation `W_e = W_f` in Theorem 5.4), and no reduction from `~` to `NGA_~` or other non-arithmeticity proof is supplied. The correct claim is that the *defining formula* is not arithmetic; whether the *set* is non-arithmetical depends on `~` and requires proof. (I found no counterexample to lightface non-arithmeticity in the time available, so this is recorded as an unproved/ambiguous assertion rather than a refuted one.)

**Classification:** unproved complexity claim / scope ambiguity (syntactic vs lightface).

**Recommended correction.** Replace the universal claim by: "For non-arithmetical `~`, the defining formula is not an arithmetic formula in `c` (it invokes `~`); no lightface non-arithmeticity of the resulting set is claimed without a reduction/proof. For arithmetical `~`, Theorem 5.3 gives the upper bounds." Alternatively, prove a non-arithmeticity theorem (e.g. reduce `~` to `NGA_~` via a suitable sequence construction); until then, remove the parallel claims at lines 252, 271, 314.

---

### HIGH-4 [W6-D] Theorem 5.4(3) conflates a bitmask code with a c.e. index; the stated collapse witness is not a sequence in `Syn` with the stated `~`

**Where:** `W6-D_conflict_generativity.md:284-298` (Theorem 5.4 and its proof/interpretation).

**Why it fails.** The theorem sets `Syn = ω` and `e ~ f :⇔ W_e = W_f`, where `W_e` is the standard enumeration of c.e. sets. It then lets `c_n` be "the canonical binary code of the finite set `K ∩ [0,n]`" and proves noncomputability by reading "bit `m` of `c_{m+1}`" (a bitmask). But if `c_n` is a bitmask, `W_{c_n}` is the `c_n`-th c.e. set, not the set whose bitmask is `c_n`; the required equivalence `W_{c_n} = K ∩ [0,n]` (needed for `f(n) ~ c_n`) does not hold. Conversely, if `c_n` is taken to be a c.e. index of `K ∩ [0,n]`, then the s-m-n function `n ↦ f(n)` producing the program "run the fixed enumeration of K and output elements ≤ n" is total computable, so the sequence `c` is computable, contradicting the claimed noncomputability of `c`. Thus the two bullets cannot both hold in the single-sorted presentation `Syn=ω`, `~ =` equality of `W_e`.

The qualitative point (without ED, `NGA_~` can be false on a noncomputable canonical code sequence because coarser codes provide computable representatives) is still true, but the stated proof is invalid as written.

**Classification:** actual proof/type error; theorem needs a repaired presentation.

**Recommended correction.** Use a two-sorted presentation, e.g. `Syn = BITMASK ⊔ INDEX`, with `~` identifying a bitmask `b` with an index `e` iff `W_e` is exactly the finite set coded by `b`, and identifying indices iff `W_e = W_{e'}`. Then `c_n = bitmask(K ∩ [0,n])` is noncomputable, `f(n) = index` enumerating `K ∩ [0,n]` is computable and `f(n) ~ c_n`, and `~` remains undecidable; this makes the intended collapse exact. Alternatively, keep `Syn=ω` and construct a noncomputable padded index sequence `c_n = p(f(n), h(n))` for a noncomputable `h` (with padding `p` preserving `W`), making clear that the semantic sequence is the finite sets `K∩[0,n]` (which are uniformly c.e. and have computable indices) while the chosen code sequence is noncomputable. In either repair, state precisely what "canonical semantic sequence" means and stop claiming bitmask noncomputability from a `W_e`-equality relation.

---

### MEDIUM-1 [W6-G] The 144-example accuracy and Wilson CIs treat repeated/copied structures as independent; Block A/B "stability" is guaranteed by construction

**Where:** `W6-G_blinded_unseen.md:38-40,49`; `README.md` results table; `PREREGISTRATION.md:120` (P2).

**Why it fails.** For `geom_1d` and `geom_2d`, `generator.build_graph` is deterministic from `(family, L, nx, ny)`; the seed only affects event-id permutation, event list/preds order, and (for `ctrl_random`) the random regular drawings, plus Block B labels. Therefore:
- Block A has 16 distinct 1D graphs and 16 distinct 2D graphs; Block B has the **same** 32 graphs with different labels, repeated twice for replicates. The 96 geometry examples are 32 distinct graphs, each observed 3 times.
- The observer ignores labels and is id-invariant, so its predictions on the three copies are identical by construction. The "96/96" is therefore 32 deterministic structure checks repeated, not 96 independent classification trials.
- P2 ("Block A and Block B balanced accuracies differ by ≤0.05") is guaranteed to be exactly 0 difference, because the observer is label-blind and the structures are identical. It tests nothing about stability of a general observer across label regimes; it only restates A5.
- The Wilson 95% intervals ([0.9740,1.0000], [0.9259,1.0000]) assume i.i.d. Bernoulli trials. With repeated identical structures and a deterministic rule, the effective sample size is smaller and the interval is not a valid sampling uncertainty statement. This does not change the exact construction-level identifiability claim, but the headline CI is misleading.

**Classification:** overstatement / statistical qualification.

**Recommended correction.** Report results per distinct `(config, family)` structure (16 1D, 16 2D, and the distinct control draws), note the 3× replication explicitly, and drop or annotate the Wilson CI (or cluster by structure). State P2 as a label-invariance consequence, not an independent block replication; if a genuine block replication is desired, generate fresh graphs for Block B.

---

### MEDIUM-2 [W6-G] Audit observers run after the private-truth directory permissions are restored; isolation is cooperative code hygiene, not confinement

**Where:** `run_experiment.py:266-283` (private dir chmod `0o0`, probe, official observer, `finally` restores mode); `:312-315` (audit bundles/observers called after restore); `W6-G_blinded_unseen.md:24,29`; `PREREGISTRATION.md:81`; `observer.py` self-installed audit hook.

**Why it fails.**
1. The `chmod 0o000`/`PermissionError` probe protects only the official observer process. The permission is restored at line 283 before the two audit observers are launched at lines 314–315. During those audit runs the private truth file is readable again; the audit sandboxes contain only observer code + variant public bundle, but they live inside `run_eval` (`sandbox_audit_*`) and the truth is two directories up. The audit observer is the frozen cooperative script, so it does not read truth; but the note's "same sandbox isolation" language should not be read as protecting the audit observers against a protocol-aware/malicious process.
2. The `PermissionError` probe is executed by the **orchestrator** process, not by the observer process; it verifies directory mode from outside, not that the observer process has no alternate access.
3. The open guard is installed *by observer.py itself* (`sys.addaudithook`). A modified observer that omitted the hook would not be constrained; `python3 -I`, sanitized env, and `cwd=sandbox` are not an OS sandbox (no namespaces/seccomp/container). The observer source audit checks AST imports/forbidden strings, which is useful for the frozen code, not a security boundary.
4. `observer` reads public JSON that contains `label` values; labels are public and Block A vs Block B are trivially distinguishable by label constancy. The claim that `label` is "never used" is certified for the frozen observer's decision (A5), not that labels are hidden or uninformative.
5. All ordering evidence is local wall-clock/filesystem timestamping by the same orchestrator; there is no third-party timestamp/transparency log. This is a local reproducibility audit, not tamper-resistant blinding. (The R4 correction note states this limitation explicitly; W6-G should carry the same statement.)

**Classification:** protocol limitation / sandbox weakness (not an exploited leak in this run, but relevant to the claims).

**Recommended correction.** Keep `dirs["private"]` at `0o0` through all observer runs (official + audits) and record a separate probe for each; run all observer sandboxes in a fresh temp root outside `run_eval` with private truth in a different tree; have the observer process itself record the failed private-path probe (in addition to the orchestrator probe); state in the note that isolation is cooperative-code hygiene, not OS confinement, and that timestamps are local. Re-run once after the change.

---

### MEDIUM-3 [W6-G] "All local statistics matched" / "no local-metadata observer can recover geometry" is too strong; only the listed scalar/degree features are matched

**Where:** `W6-G_blinded_unseen.md:9` ("exact matching of all local counts means no local-metadata observer can recover geometry"), `:10` ("exact local-feature matching (32/32 groups identical)"); `PREREGISTRATION.md:9` ("exact matching of all local statistics"); `README.md`.

**Why it fails.** The matched feature vector in `evaluator.py:226-234` is `(n_events, n_sources, n_edges, max_level, #in-degree-5, #out-degree-5, n_components)` (and the generator's construction additionally matches full in/out-degree histograms and cycle rank). Those are global scalar counts/degree histograms, not "all local statistics": local neighbourhood/ancestry statistics differ *by construction* — indeed the observer's own `m2`/`m3` are local structural statistics that separate the classes perfectly. The metadata baseline is nearest-centroid on the identical features, hence necessarily always predicts `none` (balanced accuracy 1/3); it does not establish a general "no local-statistics observer" claim. This is a terminology overstatement, not an error in the m2-based classification.

**Classification:** overstatement / ambiguous terminology.

**Recommended correction.** Say "no observer restricted to the matched global count/degree features can recover the class" and "the matched features are the listed counts/degree histograms; local ancestry/ball structure is deliberately *not* matched and is the signal the observer uses". Avoid "all local statistics" and "no local-metadata observer".

---

### MEDIUM-4 [W6-A] Universal total-premium upper bound repeats the T11 arithmetic error; `results.json` stores the false bound

**Where:** `W6-A_operational_premium.md:32` ("`Delta_total <= 2R - 2 ceil(sqrt R)`"); `results.json["universal_bounds"]["total_premium_upper"]`; `experiment.py:508`; `W6-J_fresh_synthesis.md:200` already identifies the same error in T11.

**Why it fails.** The note derives `T_u >= 2 ceil(sqrt R)` from `n_0 n_1 >= R`, but the correct integer minimum of `n_0 + n_1` subject to `n_0 n_1 >= R` is `ceil(2 sqrt R)`, not `2 ceil(sqrt R)` (e.g. `R=2`: 3 vs 4; `R=5`: 5 vs 6; `R=10`: 7 vs 8; `R=17`: 9 vs 10). Hence `T_u >= 2 ceil(sqrt R)` is not proved and is false as a lower bound claim in general; the valid universal bound is `Delta_total <= 2R - ceil(2 sqrt R)` (attained only if the gap can be realized, which is a separate question). The peak bound `Delta_peak <= R - ceil(sqrt R)` is correct. The main composite theorem (Theorem 3: `Delta_peak=3ceil(m/2)`, `Delta_total=3m`) does **not** use this universal total bound and is unaffected; but the stored universal bound and any citation of it are wrong.

**Classification:** actual arithmetic error in a stated universal bound; repeated from T11.

**Recommended correction.** Replace `2R - 2 ceil(sqrt R)` by `2R - ceil(2 sqrt R)` in the note, `results.json`, and `experiment.py`; explicitly propagate W6-J's T11 erratum to W6-A and any downstream citation. Add an independent check of the universal bound expression (the independent check currently only checks the string `"n0*n1 >= R"`).

---

### MEDIUM-5 [W6-A] Theorem 4's total-premium-zero proof uses a `p=q=ceil(sqrt R)` grid that need not attain minimal total; proof gap, conclusion true

**Where:** `W6-A_operational_premium.md:102-106` ("place residuals injectively in a `p x q` grid with `p=q=ceil(sqrt R)` ... This is lossless with peak `ceil(sqrt R)`" and "total premium is also 0"); `tests/test_w6a_operational_premium.py:43-52` (only checks peak); `experiment.py:356-366` (only peak).

**Why it fails.** For `R=2`, `p=q=2` gives total `4` while the true minimum total is `ceil(2 sqrt 2)=3` (achieved by `(2,1)`); for `R=5`, `p=q=3` total `6` vs true `5`; etc. The grid with `p=q=ceil(sqrt R)` establishes the peak optimum `ceil(sqrt R)`, not the total optimum `ceil(2 sqrt R)`. The conclusion `Delta_total=0` is true, but requires the unequal grid `p=ceil(sqrt R)`, `q=ceil(R/p)` (then `pq>=R` and `p+q=ceil(2 sqrt R)`), plus the lower bound `T_u >= ceil(2 sqrt R)`. The note's earlier false min-sum claim (MEDIUM-4) is what makes the shortcut appear valid.

**Classification:** proof gap; conclusion true with corrected grid.

**Recommended correction.** Use `p=ceil(sqrt R)`, `q=ceil(R/p)` (or the even/odd split `p=ceil(s/2)`, `q=floor(s/2)` with `s=ceil(2 sqrt R)`) and verify `p q >= R`, `p+q=ceil(2 sqrt R)`. Add total-profile checks for the constant-map grids in the lab/tests; do not rely on the false `2 ceil(sqrt R)` identity.

---

### MEDIUM-6 [Cross-lane W6-J / W6-D / W6-B] `GA^{∀∞∃}` status conflict and double resolution; the ULRF version remains open

**Where:** `W6-J_fresh_synthesis.md:48` ("whether a finite description can realize `GA^{∀∞∃}` ... remains open"), `:100`, `:166`, `:173`, `:191`, `:205`; `W6-D_conflict_generativity.md` Corollary 2.2 and Prop. 2.3(3); `W6-B_cofinal_accumulation.md` Theorem 6 and residual §6(2); W5 `T15:254` O-T15-1 wording ("finitely described uniform-rule fabric ... Equivalently ... Π⁰₁ class ... realized by a finite rule").

**Why it needs qualification.** W6-D Theorem 2.1 and W6-B Theorem 6 both give an affirmative construction using a computable tree / rooted configuration structure (`2^ω \ U_1` or `R_c`), with the standard fact that nonempty Π⁰₁ classes of ML-random real sequences have rate 1. Both lanes claim to resolve O-T15-1 (W6-D Cor 2.2 says "answers ... O-T15-1"; W6-B says "resolution ... at the level of finite-program presentation of a rooted configuration structure"). W6-J, written independently from Waves 1–5, still calls this open and proposes it as the next cycle's central question. The reconciliation is:
- **Resolved (twice):** the finite-program computable-tree/rooted-configuration-structure version (no external stream, no oracle labels; all branches positive-rate/ML-random; dead-end caveat `Max_∞`).
- **Still open:** the *uniform finite local-rule* (ULRF) realization of a fixed bounded alphabet/interface/volume table; both W6-D (Prop. 2.3(3)) and W6-B (§4.1, residual) explicitly do not construct or hand-enumerate the universal-simulation compilation. W5 T15 O-T15-1 literally asks for a "finitely described uniform-rule fabric", so W6-J's *uniform-rule* question is not settled by W6-D/W6-B.
- **Duplication:** W6-D and W6-B independently prove the same standard fact with different Π⁰₁ classes (`2^ω \ U_1` vs `R_c`); the wave should cite one canonical proof and cross-reference, not count them as two independent advances.

**Classification:** cross-lane inconsistency / overstatement of resolution level; duplicate result.

**Recommended correction.** In the Wave-6 synthesis/manuscript, state the two-level situation explicitly: event-structure/finite-program `GA^{∀∞∃}` yes (W6-D Thm 2.1 / W6-B Thm 6, same standard phenomenon; cite one as primary and one as alternative), uniform-rule `GA^{∀∞∃}` open (ULRF compilation not done). Update W6-J: its "remains open" sentence is correct only for the ULRF reading; for finite-program rooted configuration structures it is superseded. Do not present O-T15-1 as fully closed until the ULRF table is built/verified.

---

### MEDIUM-7 [Cross-lane W6-J] "Without ED only oracle-relative `NGA` exists" and "`Π⁰₃`-completeness is open" are stale/overbroad relative to W6-D

**Where:** `W6-J_fresh_synthesis.md:49`, `:100` (NGA absolute version "exactly when ... decidable equivalence `~`; without ED only oracle-relative NGA exists; `Π⁰₃`-completeness is open"); `W6-D_conflict_generativity.md` §5.1–5.3, Theorem 4.4, Theorem 5.3, and §4.2.

**Why it needs qualification.** W6-D shows: (i) `NGA_~` is definable and representative-independent without ED (Prop. 5.1), and for arithmetical `~` (c.e./co-c.e./Π⁰₂) has arithmetical upper bounds, `Π⁰₃(A)` for `Π⁰₂` (Thm 5.3); (ii) without ED it may collapse semantically (Thm 5.4, though see HIGH-4 for the proof repair); (iii) `Π⁰₃`-completeness is false for trace-space `NGA` under computable continuous reductions (Thm 4.2) but true for the index set of presented trees (Thm 4.4). So "only oracle-relative NGA exists" is too strong (the predicate is definable; what requires ED is the normal-form/semantic-trace interpretation), and "`Π⁰₃`-completeness is open" is true only for the restricted trace-space class avoiding computable points (O-W6D-1), not for the index-set reading. Also W6-J's "`GA^{∀∞∃}` open" is qualified as in MEDIUM-6.

**Classification:** overstatement/stale cross-lane statement.

**Recommended correction.** Replace with W6-D's exact split: definability/invariance without ED; arithmetical upper bounds for arithmetical `~`; semantic collapse and no normal form without ED; trace-space `Π⁰₃` non-completeness vs index-set `Π⁰₃` completeness. Update the synthesis after W6-D/W6-B are integrated.

---

### MEDIUM-8 [Cross-lane W6-J / W6-B] "No positive existence theorem for cofinal accumulation" remains too strong

**Where:** `W6-J_fresh_synthesis.md:201` (proposed reword "no positive existence theorem/finite certificate; exact promotion criteria conditional on chain-local finiteness exist"); `W6-B_cofinal_accumulation.md` Theorems 2–3, Cor. 2.1–2.2, 3.1.

**Why it needs qualification.** W6-B proves positive *existence* theorems for `CofAcc_T` conditional on global hypotheses: (FPA + PD) on countably infinite `E` ⇒ `CofAcc` (Thm 2), and (SC + PP) or (closed + PP) ⇒ `CofAcc` (Thm 3, Cor. 3.1), plus the exact witness format `CofAcc ⇔ CofScheme`. What fails is a *finite-datum* positive certificate (Thm 5) and effective versions certify capacity, not innovation (Cor. 2.2). W6-J's wording "no positive existence theorem" would deny W6-B Thm 2/3 unless "existence theorem" is redefined to mean "with finite data only".

**Classification:** overstatement/stale cross-lane statement.

**Recommended correction.** Say "no finite-datum positive certificate; positive conditional existence theorems exist (W6-B Thm 2/3/Cor 3.1) but their effective versions yield preprogrammed witnesses." Align with W6-B's own summary.

---

### MEDIUM-9 [W6-D] Off-by-one in the trace-code complexity identity `K(T_n)=K(p↾n)+O(1)`

**Where:** `W6-D_conflict_generativity.md:46` (D4 `T_n=e(t_0)#...#e(t_n)`), D3 (`t(p)=(v_{p↾1},v_{p↾2},…)`, canonical chain starting at `A_1`), `:104-108` ("`T_n` determines the last block `p↾n` ... `K(T_n)=K(p↾n)+O(1)`"), `:136`, `:161`, `:346`.

**Why it fails.** With `t_0=v_{p↾1}` and `t_n=v_{p↾(n+1)}`, the concatenation `T_n` encodes `p↾(n+1)`, not `p↾n`. The correct equality is `K(T_n)=K(p↾(n+1))+O(1)` (or reindex `t_0=v_{p↾0}`/start the canonical chain at `A_0`). The limit `liminf K(T_n)/n=1` and the dictionary `GA^{∀∞∃} ⇔ ∀p δ(p)>0` are unaffected because `(n+1)/n→1`; but the stated exact equality and "determines p↾n" are wrong as written. W6-B uses the `A_0` convention and does not have this slip.

**Classification:** minor actual index/version error; no theorem change.

**Recommended correction.** State `K(T_n)=K(p↾(n+1))+O(1)` with the current indexing, or reindex the trace to `t_0=v_{p↾0}` (empty table) and keep the formula. Propagate to Theorem 2.1 proof, Prop. 2.6, Theorem 3.1 proof, and residual risk 2.

---

### MEDIUM-10 [W6-B] Theorem 5(1): "realized by the finite family `(E_0,T_0)`" may not be rooted

**Where:** `W6-B_cofinal_accumulation.md:158-159`; lab `:175` ("the finite completion `(E_0,T_0)` has no infinite chain").

**Why it needs correction.** A finite positive datum `(E_0,T_0)` has `T_0⊆2^{E_0}` arbitrary; it need not contain `∅`. The class in Theorem 5 is "rooted families". If `∅∉T_0`, `(E_0,T_0)` is not rooted, so it is not in the class. The conclusion (no finite datum forces `CofAcc`) still holds via the rooted finite completion `(E_0,P(E_0))` (or `T_0∪{∅}`), and the finite family has no infinite chain. The lab's 22 datums include `T_0` without `∅`; its "finite completion `(E_0,T_0)`" is not rooted in those cases (though the no-infinite-chain claim is unaffected).

**Classification:** minor proof/wording gap.

**Recommended correction.** Replace "(E_0,T_0)" by "`(E_0, P(E_0))` (or `T_0∪{∅}`)" in Thm 5(1) and the lab description; no change to the theorem.

---

### MEDIUM-11 [W6-C] Minor: blow-up separator sentence drops the base/blow-up distinction; cycle-erosion narrative does not match the `f_rep` update

**Where:** `W6-C_uniform_geometry.md:248` ("with bounded vs unbounded supplied-metric doubling dimension, and balanced separators `1/2`, `Θ(√N)`, and (conditionally) `Θ(N)`"); `:178` ("the blank run grows from `L` to `L+1` (the two end blanks heal, the interior blanks have no bit neighbour)"); `:148` ("Zero-padding shows no shorter `m` can work").

**Why it needs qualification.**
1. The path/cycle/tree base separators are `1,2,1`; after replacing blocks by `K5` and edges by 3-paths, the blow-up separators are `Θ(1)` (a connector pair or block), not literally `1` or `2`. The conclusion "no separator class is forced" is correct; the displayed `1/2` list is base values presented without "base". Similarly "doubling dimension preserved up to additive constant" needs the standard quasi-isometry constant for the block blow-up; the finite n=16 table is exact, the asymptotic statement is a hand argument.
2. Under `f_rep` every blank re-evaluates each epoch (not only deleted cells); earlier I computed `C_5` deleting `{0,1,2}` then `{2,3,4}` gives blank run `{1}` then `{1,2,3}` (grows by 2), and non-deleted blanks can heal. The prose "grows from L to L+1; two end blanks heal, interior has no bit neighbour" is not an accurate general description; the exact BFS table (`C4..C7` depths `2,3,4,5`) is correct and is the load-bearing evidence. Rewrite the narrative or just cite the BFS.
3. The linear exclusion of `[15,8,5]`/`[16,8,6]` relies on the `codetables.de` database records; I verified the three queried entries (`[15,8]` Lb=Ub=4, `[16,8]` 5, `[17,8]` 6) this pass, so the claim is true, but it is a database record, not a hand proof; "zero-padding shows no shorter m can work" is imprecise (shortening to dimension 8 plus Hamming for m≤14, and codetables for m=15/16). Clarify.

**Classification:** minor exposition/qualification; main results stand.

**Recommended correction.** Add "base" before separator values and use `Θ(1)/Θ(√N)/Θ(N)` for blow-ups; replace the cycle narrative with the actual BFS strategy or an exact transition computation; state the linear exclusion as `[15,8]`/`[16,8]` database upper bounds plus Hamming/shortening, and note the database is `[R]` not re-proved (my check confirmed current entries).

---

### MEDIUM-12 [W6-F] "Same dual schema" / "genuine unified account" overstates the depth of unification; the face/fiber split is partly a choice of formalization

**Where:** `W6-F_unified_or_ALT_E.md:25` ("Both CTX and CNS obstructions are therefore exact linear inequality certificates—not one a set-sheaf object and the other an unrelated convex phenomenon, but the same dual schema"), `:11`, `:26`, `:154`, `:249`, `:252` (admits "the schema alone is not the result"; `K∩C≠∅` "by itself tautological").

**Why it needs qualification.** Theorem 1 is standard finite-dimensional strict separation; Theorem 2 is the support-face collapse; Theorem 3 is the singleton fiber definition; the face/fiber dichotomy is a true statement about the two *declared target types*, but "CTX = face mode" holds only because the note formalizes CTX as the Boolean/support layer (`C=∏Δ(S_U)`), while prescribed local distributions (distributional contextuality) become singleton-fiber mode and can have positive gap. The CTX certificate is a combinatorial forbidden-event cover; writing it as a linear functional over distributions presupposes the probabilistic lift. There is no common cohomology, no natural transformation between the CTX and CNS categories, and no identification of latent spaces. The note says most of this in §8/§11, but the headline wording "genuine unified account" and "not one a set-sheaf object ... but the same dual schema" should be softened in the synthesis: it is a partial realization-geometry packaging that preserves the T14 distinction, not a unified obstruction theory in the sense of a common cohomological/categorical object.

**Classification:** overstatement/qualification; theorems themselves correct.

**Recommended correction.** In the synthesis, describe W6-F as "a partial common convex-feasibility packaging with an exact face/fiber dichotomy", explicitly state that the CTX face mode is the support layer and distributional contextuality is a fiber target; do not count it as closing T14 O2 or as an ALT-E replacement. Keep the exact finite inequalities/separators as the verifiable content.

---

### MEDIUM-13 [W6-E] "All unlabelled PES" enumeration is over fixed event names, and §6 heading says "proper poset-ACF" while the search uses weak properness

**Where:** `W6-E-minimum_base.md:444-457`, `:507`; `W6-E` lab `minimum_base.py::gen_size2_pes_families`.

**Why it needs qualification.** The enumerator fixes events `0..n-1` and counts families on that labelled set (10 for n=2, 523 for n=3); it does not quotient by event-name permutations, so "all unlabelled PES" means "no event labels λ", not "up to isomorphism". The zero-failure result is invariant under renaming so the conclusion is unaffected. The §6 table heading says "proper poset-ACF base" while the text says the search used `mode="poset", proper="weak"`; the heading should say "weak-proper poset-ACF". Theorem 1 and Theorem 3's minimum/prime separation are carefully stated and the open status of general uniqueness is honest.

**Classification:** minor precision/wording.

**Recommended correction.** Say "all PES on fixed event set `{0,…,n-1}` (no event labels), not quotiented by relabeling"; rename the §6 column to "non-unique least-cardinality weakly-proper poset-ACF base". No result changes.

---

### MEDIUM-14 [W6-I] The `Config.Fabric` bridge is a negative/connection boundary, not a faithful positive bridge; the multi-output witness is trivial

**Where:** `W6-I_formal_bridge.md` scope-conflict paragraph, results table, `toConfigFabric`, `exists_downset_configFabric_iff_all_sources`; `Bridge.lean`.

**Why it needs qualification.** The brief asked to connect `Resources.LocalSystem` to at minimum `Config.Fabric`, `Observers.Fabric`, `Compatibility.ConstraintFamily` (optionally `SustainedGeometry.CausalPresentation`). The lane found no `Config.Fabric` namespace; `Config.lean` defines `CausalFabric.Fabric` with arbitrary-subset heredity. It correctly proves that no `CausalFabric.Fabric` can have exactly the causal downsets whenever any parent edge exists (the full set is a downset; heredity would force the child's singleton), and provides only the degenerate hereditary envelope `toConfigFabric` (whose configs are all subsets, forcing iff equality). So the literal positive `Config.Fabric` bridge is impossible and not achieved; the faithful carrier is `ConflictStructures.ConfStruct`. The other bridges (`toObserverFabric`, `downsetConfStruct`, `toConstraintFamily`, `toCausalPresentation`) are same-carrier wrappers whose relations are straightforward; they preserve ancestry/constraints but do not recover geometry or observers from behavior. The non-vacuous multi-output witness `twoCopy` is a disconnected two-copy system (sources 0,1, outputs 2,3, rules copy source to output); it satisfies `n=2` but exercises no interaction/conflict, and the old single-output theorem was indeed vacuous for `n>1` (`single_output_injective_bits_le_one`). The note states these limitations honestly; the synthesis should not describe the carrier bridge as complete or as a unified ontology.

**Classification:** open connection gap / limitation (honestly documented); no fake proof found.

**Recommended correction.** Keep the no-go theorem prominently; in the synthesis say the `Config.Fabric` requirement was met by an exact obstruction plus a degenerate envelope, not a faithful carrier; if a faithful positive bridge is desired, change `Fabric`'s heredity field or use `ConfStruct` as the configuration carrier. Consider a richer frontier witness (e.g. a two-output system with interaction) only as optional corroboration; `twoCopy` suffices for non-vacuity but should be labeled trivial.

---

### MEDIUM-15 [W6-G] Pre-registration wording slips beyond the recorded 48/48 typo

**Where:** `PREREGISTRATION.md:119` ("m2 ... belongs to {11,12,13} ... (zero within-class variance by construction)"), `:120` ("Dynamic labels are not available to the structure-only observer"), `PREREGISTRATION.md` P4 double negative ("no control is assigned '1D' ... in ≥1 example"); `W6-G_blinded_unseen.md:54` (records only the 48/48 typo).

**Why it needs qualification.**
1. The `(48/48)` typo for 1D-vs-2D is correctly recorded and preserved; no band/threshold changed. Good.
2. "zero within-class variance by construction" is false for the 2D class across examples: 2D `m2` takes values 11 (nx=3), 12 (nx=4), 13 (nx≥5), with mean 12.3125; the per-fabric value has zero variance across events, but the 2D class has nonzero across-example variance. Say "constant within each example" instead.
3. "Dynamic labels are not available to the structure-only observer" is literally false: `label` is serialized in every public event and read into memory by `observer.py`; the observer simply ignores it. A5 certifies the frozen observer's label invariance, not that labels are hidden. Block A vs Block B are trivially distinguishable from public labels (all-zero vs varied). Say "ignored by the frozen observer; labels remain public and are not information-theoretically hidden".
4. P4's double negative is confusing; state "controls predicted 'none' ≥ 43/48 and controls predicted '1D' ≤ 1".

**Classification:** minor prereg wording/documentation; no result change.

**Recommended correction.** Record these as a short erratum addendum to the W6-G note (without editing the frozen prereg): 2D `m2` varies 11/12/13; labels are public but ignored; P4 wording. Keep the 48/48 typo record.

---

### MEDIUM-16 [W6-G] Independent verifier recomputes only partial metrics and mislabels per-block accuracy as `block_ba`

**Where:** `independent_verify.py:113-125` (`block_ba` uses `sum(true==pred)/len`, i.e. accuracy, not balanced accuracy); `:270-290` compares only overall accuracy/balanced accuracy and some checks; `:288` checks one-sided AUC.

**Why it needs qualification.** The note claims independent re-verification of "recomputed metrics" and all headline results; the verifier does not compare per-block balanced accuracy, median slope, AUC, metadata baseline, or the full `prereg_checks` dict to `evaluation.json`, and its `block_ba` key is actually accuracy. It does verify hashes, ordering, schema/leak scan, AST/import audit, isolation assertions, deterministic replay, overall accuracy/balanced accuracy, and several headline booleans. This is a meaningful but partial independent check, not a full metric replication.

**Classification:** validation gap / minor mislabel.

**Recommended correction.** Rename `block_ba` to `block_accuracy` and add balanced accuracy; compare all headline numeric fields against `evaluation.json`; recompute the `S1` sub-checks including the corrected two-sided AUC check; include a bundle-order permutation invariant check.

---

### LOW-1 [W6-A] Test suite written but not run; main theorem relies on hand block lemma + R34 enumeration

**Where:** `W6-A_operational_premium.md:6`, `:143-146`; `experiment.py`, `independent_check.py` passed (174 checks); `tests/test_w6a_operational_premium.py` not run.

**Why it matters.** The lab's producer and independent check pass (I reran `independent_check.py`: 174 checks, 0 failures; `r12_strict_recheck.py`: matches R12 committed boxes). The pytest suite is written but the note explicitly says not run due to timebox; it also only checks constant-map peak, not total (see MEDIUM-5). The main Theorem 3 lower bounds rely on the hand block-restriction lemma plus the exact R34 support enumeration (`37184` lossless-filter pairs, counts), not on an exhaustive search over composite realizations for large `m` (the note states this residual risk). This is acceptable as a timeboxed result if the pytest suite is run/recorded before acceptance and the residual risk is kept.

**Classification:** validation gap (self-reported) / residual risk.

**Recommended correction.** Run `pytest` (or convert to stdlib unittest) and record the result; add total-profile assertions for constant-map grids; keep the hand-proof residual risk explicit.

---

### LOW-2 [W6-C/D/B] ULRF/encoding caveats and finite-window limits are stated but should travel with every headline claim

**Where:** `W6-D` Prop. 2.3(3) & residual 1; `W6-B` §4.1/§6(2); `W6-C` limits/residual 7; `W6-E` §7; `W6-F` §11; `W6-I` [O] list.

**Why it matters.** These lanes mostly state their limits well. The synthesis must not strip them: `GA^{∀∞∃}`/`NGA^{∀∞∃}` are for computable rooted configuration structures with declared encoding, not verified fixed ULRF tables; `r_2` results are coding-theoretic and not achieved by the bounded uniform rule (which pays `(f+2)n` or more); the repeated-fault non-forcing uses supplied `K5` block templates and a supplied metric; `W6-E`'s uniqueness search covers only n≤3 size≤2; W6-F's exact CNS witness is a finite classical subclass plus the cited general bound; W6-I's Lean carrier is finite Boolean and supplied-parent.

**Classification:** residual limitations (accurately stated in lanes; risk only if synthesis over-compresses).

**Recommended correction.** Carry the exact scope clauses into the Wave-6 synthesis and manuscript; no new theorem claim needed.

---

## 3. Verified positives (things that checked out)

- **W6-G construction/statistics [V].** Exact values match: 1D `m2 = 9.0` (all 48), 2D `m2 ∈ {11,12,13}` with mean 12.3125, controls mean 19.292, min 16.321; 3-way accuracy 144/144; 1D-vs-2D 96/96; control recall 48/48; naive rule `slope ≤ 1.65 → 1D else 2D` puts 48/48 controls in `2D`; median slopes 1.5912 / 1.8526 / 2.0300; median diff 0.17747 (honest miss); AUC 0.171875; Wilson intervals computed correctly *under i.i.d.* (but see MEDIUM-1); prereg SHA `2fb06f40…` matches current file/log/eval; hashes of public (`823ae017…`), truth (`2f5fb6aa…`), predictions (`2692f7fa…`), evaluation (`4976af5f…`) match the recorded commitments; protocol timestamps order truth-commitment < observer start < observer end < prereveal < evaluator start; A4/A5 invariance 144/144; official sandbox had exactly `observer.py` + `public_fabrics.json`; private probe raised `PermissionError`; observer imports/strings audit clean; deterministic generator replay passes.
- **W6-D [V/P].** Complement-of-`U_1` tree construction is correct (decidable tree, `[T]=2^ω\U_1`; all members ML-random; rate 1 with the index correction above); dead-end necessity and greedy-path impossibility of `GA^{∀max}` for computable tree fabrics are correct; Martin–Pour-El perfect thin class separation is supported by Binns (Lemma 2.10 p. 5, Thm 2.13 pp. 5–6, Cor. 3.7 / Thms 3.8–3.9 pp. 7–8) and Cenzer–Remmel; tree dictionary and `(ρ,β,|Max_∞|)` blindness table are correct; trace-space `Π⁰₃` non-completeness under computable continuous reductions is correct; index-set `Π⁰₃`-completeness (Thm 4.4) is correct given Brodhead–Cenzer p. 2; arithmetical upper bounds (Thm 5.3) are correct for arithmetical `~`; W6-D lab 11 tests pass as reported.
- **W6-B [V/P].** `CofAcc ⇔ CofScheme` proof is correct; Thm 2 (FPA+PD) and Thm 3 (SC+PP, transfinite recursion) are correct modulo choice; O2/O3/E7/P_fin/O5 obstructions and the summary table are correct; Thm 5 no-finite-certificate proof (modulo rootedness nit) is correct; `R_c` is a nonempty `Π⁰₁` class of ML-randoms and gives rate 1 in the declared coding; the free-noise/non-organization caveat is honest; W6-B results hash matches.
- **W6-C [V/P/R].** `r_2(n,1)=1`, `r_2(n,2)=min{r:n≤2^r−1−r}`, `r_2(n,3)=1+r_2(n,2)` and the parity identity are correct; fixed-`f` and growing-`f` asymptotics and the corrections to T13's BCH-only proof are correct; Theorem 2.8's nonlinear advantage `r_2(8,4)=7<8=r_2^{lin}(8,4)`, `r_2(8,5)=8<9=r_2^{lin}(8,5)` is correct (NR octacode/puncturing + Hamming; I verified `codetables.de` `[15,8]` Lb=Ub=4, `[16,8]` 5, `[17,8]` 6 this pass); `f_rep` repeated-fault kills (P4, paths, cycles, Star5) and the threshold-2 `h`/`K_{f+2}` pristine-return induction are correct; the matched-carrier non-forcing theorem is correct with the supplied-`K5`/supplied-metric caveats; Q4 exact doubling `3` verified by brute force; finite n=16 carrier table consistent.
- **W6-E [V].** Theorem 1 (configuration-fibre invariance) proof is correct, including the anchored maximal-chain lift; W1/W2/W3 witnesses, the prime-vs-minimum separation, the `P_hub` weak-ACF `V`/`B_hub` counts, and the bounded search (n=2:10 families, n=3:523 families, 0 non-unique-minimum failures) match `results.json`; the note honestly records incomplete n=3 all-size/n=4 searches and does not claim general uniqueness.
- **W6-F [V/P].** Theorems 1–4 are correct finite convex-geometry statements in the declared `D1` datum; parity triangle values (max 2, face 3, gap 1) and cover certificate are correct; Mermin support inequality verified algebraically (global Dirac values `{-4,0,4}`, max 4; face value 6; gap 2) and Mermin Eq. (4) p. 3374 confirms the five-plus/one-minus sign pattern; the BW `E_det1` Eq. (97)/(98) match; I independently reproduced 64/64 deterministic-operation consistency, 488 deduplicated total-order deterministic environments, distribution `{0:193, 1/8:192, 1/4:46, 3/8:30, 1/2:21, 5/8:6}`, and `L(E_det1)=1`; the primary source's 3/4 predefined-order bound is confirmed (Example 4, Theorem 7/8 context), so the fixed functional bound `≤3/4` is sound. The note properly scopes the classical/diagonal finite witness and does not claim quantum process computation.
- **W6-I [V].** The multi-output frontier theorem `boundary_card_lower_multi` is correct; `boundary_assignment_injective` is the correct intermediate; the old single-output theorem is indeed vacuous for `n>1` and `single_output_injective_bits_le_one` proves it; `twoCopy` satisfies all hypotheses at `n=2` with exact boundary `{0,1}`; the bridges `toObserverFabric`, `downsetConfStruct`, `toConstraintFamily`, `toCausalPresentation` and the obstructions (`no_downset_configFabric_of_parent`, `exists_downset_configFabric_iff_all_sources`, `toConfigFabric` degeneracy) are correct; `/tmp/cf_verify_w6.json` reports 20/20 modules compiled, 1795 constants / 1069 theorems audited, 826/826 probes, allowed axioms only `{propext, Classical.choice, Quot.sound}`, no `sorry`/custom axiom/`native_decide`; `Bridge.lean` has no forbidden tokens.
- **W6-J [V].** The T11 arithmetic erratum is correct (`min{p+q:pq≥R}=⌈2√R⌉`, not `2⌈√R⌉`; peak bound unchanged); the T13-C literal/R14 correction, T6 U5 qualifier, T1/T2 semantic overstatement correction, and stale `STATUS_WAVE5.md`/Lean README notes are correct; the behavior-indexed realization-fiber reformulation is explicitly a proposal, not a claimed theorem; no physics/novelty overclaim.
- **W6-Explorer [V/P].** `E_m` table (β=m, bp=m+1, L1=m(m−1), premiums) recomputes correctly; parity tensor real rank 2 / Boolean rank 4 and the rank-2 decomposition are correct; Fagin Theorem 1 p. 266 and Proposition 3 p. 271 verified; Siewert title-page year 2000 verified (prior 1994 note corrected); 8 tab buttons/8 panels, no external `src`/`href` resources, ARIA roles present; R12 strict recheck (576/72 and 256/24 premium 0) reproduced.
- **Corrections/R4/L1 [V].** `W6_CONSISTENCY_CORRECTIONS` occurrence, relative-realization, erasure-witness and Singleton/MDS fixes are mathematically correct; R4 `PREREGISTRATION.md` hash `8db1118c…` and `results.json` hash `61b20f05…` match the correction note; R4 protocol artifacts/existing results preserved; L1 name-free change is documented with tests and no new external claims; R4 explicitly discloses deterministic-token opacity and local same-user isolation (a standard W6-G should have followed).

---

## 4. Residual limitations and what remains open

1. **W6-G:** 16 configurations × 3 families × 2 blocks only (`L≤49`, `T=5`), synthetic declared classes; `m2` is a causal-DAG ball statistic, not a metric dimension; thresholds derived from exact structural separation; control is one random-regular distribution, not universal non-geometry; no unbounded-family or physical extrapolation. The blinding design needs the HIGH-1/MEDIUM-2 repair; the effective sample size is ~32 distinct geometric structures, not 96; labels are public; pre-registration timing is local only.
2. **W6-D:** ULRF compilation not constructed; rate/coding relative to the growing-interface encoding; index-set `Π⁰₃` completeness depends on the numbering; trace-space restricted completeness (sets with no computable points) open; upper bounds for `Σ⁰₂`/higher `~` not tight; non-tree `GA^{∀max}` open; the non-arithmetical `~` complexity claim needs proof or qualification and Thm 5.4 requires a typed repair.
3. **W6-B:** infinite statements symbolic; Thm 2/3 use countable choice/DC; Thm 5 is a no-finite-certificate result, not a no-positive-theorem result; `E_{R_c}` is free-noise branching and not a criterion of organized generativity; ULRF compilation open; negative finite-datum refinement not machine-checked.
4. **W6-C:** exact `r_2(n,f)` for `f≥4` and the growing-`f` constant open; hardening threshold-2 `K_{f+2}` is sufficient not necessary; supplied `K5` block template and supplied metric/density/doubling; expander/random-4 asymptotic facts conditional; Gács asynchronous 1D fault-tolerant CA boundary; global coding-optimal redundancy not achieved by the block construction; cost model counts only local states, ignores `|A|`/outputs.
5. **W6-E:** general least-cardinality uniqueness under proper ACF open; strong properness untested; n=3 all-size and n=4 searches incomplete; infinite/locally-finite fabrics not developed; labelled counts from R7 cited but not in lab `results.json`; "unlabelled" enumeration not quotient by relabeling.
6. **W6-F:** partial unification only; no common sheaf cohomology/categorical functor; mixed targets open; infinite-dimensional/non-polytopal process spaces open; CTX narrowed to Boolean/support layer; distributional contextuality is fiber mode; `E_det1` finite classical subclass + cited general 3/4 bound, no quantum process calculations; the face/fiber split is partly a formalization choice.
7. **W6-I:** finite Boolean specialization; supplied parents/rank; `Config.Fabric` faithful bridge impossible (only degenerate envelope); multi-output witness is a trivial two-copy system; no general compatible-valuation existence beyond concrete witness/iff; no conflict/nondeterministic/general alphabet/metric/generativity bridge; no re-run of Lean by reviewer (read report/source).
8. **W6-A:** universal total bound must be fixed (MEDIUM-4); Theorem 4 total proof needs corrected grid (MEDIUM-5); pytest not run; main Theorem 3 relies on hand block-restriction lemma + R34 enumeration; tensor-power optimum and best asymptotic ratio open; composite cost model ignores `|A|`/output alphabet.
9. **W6-J:** independent synthesis is based on Waves 1–5 and is now stale on `GA^{∀∞∃}` (finite-program vs ULRF split), `NGA` without ED, `Π⁰₃` completeness, and "no positive cofinal theorem"; T11 erratum should be propagated; reading is timeboxed.
10. **W6-H/Explorer:** W6-H honestly leaves vGP/BHS/YK96/Squier/SOK journal per-theorem page maps open; explorer panel verification by reviewer was static (template/index/table checks; Node/Python suites not re-run to avoid regenerating artifacts); R3/R14 random instances differ by seed; N=36 doubling/separator values are bounds unless exact coincidence.

---

## 5. Evidence ledger (external primary sources fetched and internal commands)

**Primary external sources [P] (locators checked this pass):**
- **S. Binns, "Π⁰₁ classes with complex elements"** (`https://math.dartmouth.edu/~frg/branch-preprint.pdf`): Def. 3.1 p. 7 (diminutive), Lemma 2.10 p. 5 (`dim_H(P)>0 ⇒ complex element`), Theorem 2.13 pp. 5–6 (complex ⇔ wtt-cover ⇔ computably perfect Π⁰₁ subclass), Lemma 3.6 / Cor. 3.7 p. 8 (thin has no computably perfect subclass), Thm 3.8 / Thm 3.9 p. 8 (thin ⇒ e.p.h.i. ⇒ diminutive). This supports W6-D Theorem 3.2's "thin ⇒ no complex ⇒ effective dimension 0".
- **P. Brodhead, D. Cenzer, "Effectively Closed Sets and Enumerations"** (`https://people.clas.ufl.edu/cenzer/files/n78.pdf`): p. 2: "`{e : P_e has a computable member}` is a Σ⁰₃ complete set"; p. 4: Numbering 2 computable tree construction. Supports W6-D Theorem 4.4(1).
- **R. Downey, J. S. Miller, "A basis theorem for Π⁰₁ classes of positive measure and jump inversion for random reals"** (`https://people.math.wisc.edu/~jsmiller8/Papers/jump-inversion.pdf`): p. 1 "there is a nonempty Π⁰₁ class which contains only 1-random reals ... complement of one of the Σ⁰₁ classes in a universal Martin–Löf test"; p. 3 "`2^ω \ U_1` is a nonempty Π⁰₁ class containing only 1-random reals". Supports W6-D Theorem 2.1.
- **Ä. Baumeler, S. Wolf, "The space of logically consistent classical processes without causal order"** (`https://arxiv.org/html/1507.01714v2`): Eq. (97) 8×8 matrix `E_det1`, Eq. (98) `I_A=¬O_B O_C, I_B=O_A¬O_C, I_C=¬O_A O_B`; Definition 6 causal game; Theorem 7 no perfect predefined-order strategy; Example 4 game (`maj=0`: `(X,Y,Z)=(C,A,B)`, `maj=1`: `(¬B,¬C,¬A)`) and 3/4 upper bound; Theorem 8 perfect win. Supports W6-F §7.3.
- **N. D. Mermin, "Simple unified form for the major no-hidden-variables theorems," PRL 65(27) 3373–3376 (1990)** (`https://cpb-us-e1.wpmucdn.com/blog.umd.edu/dist/0/196/files/2015/10/Mermin1990-2jvtdbh.pdf`): Eq. (4) p. 3374, nine operators/six constraints, five plus/one minus; product contradiction pp. 3374–3375. Supports W6-F §7.2.
- **R. Fagin, "Multivalued Dependencies and a New Normal Form for Relational Databases," ACM TODS 2(3) 262–278 (1977)** (`https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf`): Theorem 1 p. 266, tuple-exchange proof; Proposition 3 p. 271. Supports W6-Explorer.
- **M. Grassl, codetables.de** (`?q=2&n=15&k=8`, `n=16`, `n=17`): `[15,8]` Lb=Ub=4; `[16,8]` Lb=Ub=5; `[17,8]` Lb=Ub=6. Supports W6-C Theorem 2.8.
- **D. J. Siewert dissertation** (`https://digital.auraria.edu/works/publication-dissertation/99apd-h1h73`): year 2000 (prior T8 note's 1994 corrected by explorer).
- Not re-fetched/left inherited: Cholak/Downey `R_c` lecture notes; Barmpalias–Lewis–Ng p. 389; Becher–Grigorieff; W6-H remaining journal pages (explicitly `[O]`).

**Internal read-only commands/checks run (all exited 0; no prior file modified):**
1. `sha256sum` on W6-G `PREREGISTRATION.md` (`2fb06f40…`), `generator.py`, `observer.py`, `evaluator.py`, `run_eval/{public,private,predictions,commitment,evaluation,protocol_log,verification}`, W6-A/R4 hashes — all matched recorded values.
2. `python3` script importing `generator`, comparing `build_spec("eval")` order to `public_fabrics.json` and `truth_private.json`: `public_id` formula 0 mismatches; position reconstruction agrees truth 144/144 including seeds.
3. `python3` brute-force `Q4`: exact minimum radius-1 cover of `B(0,2)` is 3; confirms W6-C's exact doubling `3`.
4. `python3` independent Baumeler–Wolf enumeration: 488 total-order deterministic environments, all consistent, L distribution `{0:193, 1/8:192, 1/4:46, 3/8:30, 1/2:21, 5/8:6}`, max 5/8; `L(E_det1)=1`.
5. `python3 -B r12_strict_recheck.py`: R3 strict 576/72 premium 0, R4 strict 256/24 premium 0, `matches_R12_committed: true`.
6. `python3 -B independent_check.py` (W6-A): `{"ok": true, "checks": 174, "failures": []}`.
7. `grep`/`stat` checks on R9 explorer: 8 tabs/8 panels, no external `src`/`href` URLs; `stat` mtimes on W6-G prereg vs run.
8. `/tmp/cf_verify_w6.json` inspection: 20/20 modules compiled, 1795 constants/1069 theorems, 826/826 probes, allowed axioms only, zero failures.
9. `git diff --cached --name-only` empty; no commit; only this new note written.

---

## 6. Reviewer conclusion (top findings, one paragraph)

Wave-6 contains several genuine exact results (W6-C coding/repeated-fault hardening; W6-E configuration-fibre invariance and finite witnesses; W6-F finite convex witness computations and the exact `E_det1`/Mermin checks; W6-I Lean multi-output correction and honest carrier no-go; W6-B global cofinal criteria; W6-D's separation of trace-space vs index-set completeness). The highest-priority problems are not in those core proofs but in **claim discipline and protocol design**: (1) W6-G's deterministic bundle order/public-id scheme makes the "blinded/no seed revealed" claim false for a protocol-aware observer (144/144 truth/seed recovery from public position alone), and its one-sided AUC "overlap" check hides a second miss against the overlap hypothesis; its 144/96 accuracy CIs and Block A/B "stability" overstate independent evidence; (2) W6-D's blanket non-arithmetical `~` complexity claim is unproved/ambiguous (syntactic formula vs lightface set complexity), and its Theorem 5.4(3) collapse proof conflates bitmask codes with c.e. indices; (3) W6-A repeats the T11 total-premium arithmetic error in its stored universal bound and has a proof gap in Theorem 4's total-premium zero claim (main Theorem 3 unaffected); (4) W6-J is stale/inconsistent with W6-B/W6-D/W6-C on `GA^{∀∞∃}` (finite-program vs ULRF), `NGA` without ED, `Π⁰₃` completeness, and "no positive cofinal theorem"; (5) W6-F's "same dual schema" overstates a broad convex-feasibility packaging; (6) W6-I's `Config.Fabric` requirement is met by an obstruction + degenerate envelope, not a faithful positive bridge. None of these findings requires a physical, novelty, or program-completion claim; they are correction/qualification items for Wave-6 integration.

---

## 7. Manifest

**Created (only this file):**
- `notes/computation_as_spacetime/wave6/ADVERSARIAL_REVIEW_WAVE6.md`

**Modified prior artifacts:** none. **Committed/staged:** none. **Residual risk of this review:** external primary reading was targeted (load-bearing sources fetched; some lecture-note and inherited sources not re-fetched); the Lean verifier was read but not re-run from scratch; the R9 explorer Python/Node suites were not re-run to avoid regenerating artifacts; all conclusions are bounded to the inspected files and exact recomputations listed above.
