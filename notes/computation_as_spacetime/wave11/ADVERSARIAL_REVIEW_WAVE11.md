# Adversarial Review — Wave 11

*Independent adversarial review of the Wave-11 lane-artifact checkpoint. Reviewer: `research-worker` (fresh, external-critic role). Hard timeboxed; parent orchestration stopped further corpus reads/checks at the deadline. This file is the only file written by this review; no prior/lane/synthesis/manuscript file was edited, no commit was made.*

**Status of this review: PARTIAL / TIMEBOXED.** I read `DIRECTION.md` in full, `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`, `notes/computation_as_spacetime/wave10/STATUS_WAVE10.md`, and the Wave-11 notes **W11-A, W11-B, W11-C, W11-D, W11-E, W11-F, W11-G, W11-I** in full. I did **not** read `W11-H_lean_cores.md`, the W11-H Lean module/Integration/CORRESPONDENCE/cf_verify artifacts, `W11-J_cross-disciplinary_transfer.md` or its source ledger/`w11j_lab.py`, `W10 SYNTHESIS_WAVE10.md` (only STATUS), or the full lane labs/tests. I read `W11_A` `results.json` top-level keys and `W11_G` `run_eval/verification.json` fields, and performed two independent Python recomputations for W11-D carrier invariants. All other lab/test/hash claims are **not** independently verified here. Exact line numbers were not machine-extracted before the cutoff; file plus section/table/field locators are given. No finding below is a claim about the unread W11-H/W11-J artifacts.

Labels: **E** = error/defect requiring correction or a synthesis/reporting qualification; **G** = guidance / risk / scope qualification; **[verified]** = independently recomputed in this pass; **[read]** = read from the primary note/results only; **[unchecked]** = not verified in this pass.

---

## 0. Verdict

Wave 11 delivers **some concrete, exact, useful finite constructive worlds and operational definitions**, especially W11-A's schedule-independent terminal-mass theorem and structural-repair rows, W11-B's copy-repair seed-component/transversal architecture, W11-D's operational cone/repair-horizon definitions and subdivision no-go, W11-F's finite local feedback/obstruction witnesses, and W11-G's honestly reported blinded boundary with one preserved miss.

However, the lane as a whole is **not** a resolution of the central question and should not be reported as providing a genuinely open-ended, supplied-structure-free positive organization:
- W11-A's positive family is an elementary autocatalytic/assembly chemistry world on a tiny supplied carrier, **one active seed and food at every site**, whose terminal structural mass is exactly the supplied food mass (`S = M`); "accumulation" is bounded by supplied food and conservation.
- W11-B's exact theorems are standard copy-percolation seed-coverage, hitting-set/transversal, Moore/Menger and finite graph comparisons.
- W11-C's "unbounded type/interface growth" is the closure of a **supplied free term grammar under retaining copy rules** (`x → x+s(x)`, `x+y → x+y+p(x,y)`), with token count growing by one at every firing; new types are syntactic terms in the supplied signature and fixed-budget roles are capped at `q_b`. The note itself discloses the retention/non-conservation price, but the title/abstract and synthesis must not call this semantic novelty or an anti-spectator escape.
- W11-D/D5 largely restates Moore/girth/doubling/Linial graph facts and explicitly makes the asymptotic claim conditional on cited prior art; its exact finite witnesses are useful but do not derive a representation-invariant geometry.
- W11-E is a 16-state finite re-description of inherited W2-T8/W3-T6/W10-J separations; W11-F is a declared finite single-token carrier with exact obstruction witnesses; W11-I restates Higman/Kruskal, pigeonhole, potential termination and hitting-set duality in a fresh vocabulary, and its doubling witness has a rule-schema defect (E4 below).

**Bottom line:** partially genuine constructive exact examples and boundaries, but mostly finite/known copy-conservation, graph-theory and order-theory mechanisms in new notation. No lane establishes a non-gadget positive open-ended world, unbounded semantic novelty, or derived physical geometry. Counts of lanes/checks/tests/theorems are verification bookkeeping, not conceptual progress.

---

## 1. Concrete errors and required corrections

### E1 — W11-D `4-cycles` counts contradict the quoted `trace(A^4)` (moderate)

**Locator:** `notes/computation_as_spacetime/wave11/W11-D_derived_geometry.md` §D7(1), §4.2 (`matched_full_profile_pair_torus_vs_circ16_1_5` field). **[verified]**

The note reports for `torus4x4` vs `circ16(1,5)`: "number of 4-cycles is `24` vs `32` and `trace(A^4)` is `640` vs `704`." I independently recomputed both graph adjacency matrices:
- `trace(A^4)` is indeed `640` for `C4□C4` and `704` for `circ16(1,5)` — matches.
- But for a simple 4-regular graph on `n=16` (`E=32`, `Σ d(d−1)=16·12=192`), the standard identity is `tr(A^4) = 2E + Σ d(d−1) + 8·C4 = 64 + 192 + 8·C4`. Hence `C4 = (640−256)/8 = 48` for the torus and `(704−256)/8 = 56` for `circ16(1,5)`, **not 24 vs 32**. The note's counts are exactly half the standard unoriented 4-cycle count.
- Non-isomorphism still holds (trace differs; also `circ16(1,5)` has an element of additive order 16 while `C4□C4` has exponent 4), so the structural conclusion survives.

**Reproduction:** the arithmetic above; independently computed adjacency/ball profiles also confirm `diam=rad=4`, balls `[1,5,11,15,16]` for both, and `circ16(1,4)` radii `3`/balls `[1,5,12,16]`.

**Fix:** correct the 4-cycle field/prose to 48 vs 56 (or rename the lab field to whatever nonstandard half-count it actually computes), and re-run the W11-D test/checker assertion; do not change the non-isomorphism conclusion.

### E2 — W11-A Theorem 1(4) proof contains a false sentence (moderate; theorem still salvageable)

**Locator:** `notes/computation_as_spacetime/wave11/W11-A_constructive_worlds.md` §3.1 proof of Theorem 1(4). **[read]**

The proof says: "More directly every R1 or R5-from-`v` leaves structural mass at `v`." This is false for `R1`: `A + F → 2A` produces no `C/D/T` structural mass at `v`. It is only after an `R1` creates `A_v=2` that terminal `A_v=1` forces a later `R2` (`2A→A+C`) or `R5`-from-`v` (`2A_v+F_v→A_v+A_w+C_v`), either of which does create `C` at `v`. The preceding induction sentence is close to the right argument, but the "more directly" shortcut is wrong as written.

**Fix:** replace with: "If a site `v` ever fires `R1`, then `A_v` becomes 2; since terminal `A_v=1`, some later `R2` or `R5`-from-`v` must fire at `v`, each creating a `C` token fixed at `v`. If `v` receives an `R5` arrival, the same argument applies. Hence `S_v≥1`." Re-run the symbolic proof text and keep the finite `[E]` checks as corroboration only.

### E3 — W11-C "unbounded type/interface growth" is a supplied retaining term grammar, not new operational organization (major conceptual qualification)

**Locator:** `notes/computation_as_spacetime/wave11/W11-C_unbounded_interface_growth.md` §1.2 Definition 1.2 / rules, §2.4, §3.3, §6 (retention/non-conservation and fixed-budget limits). **[read]**

The rules `s(x): x → x + s(x)` and `p(x,y): x+y → x+y+p(x,y)` never consume their inputs; every firing increases token count by 1, and the reachable type set is exactly the free term algebra over the supplied constructors `{e,s,p}`. Thus:
- The "unbounded type universe" is the standard closure/enumeration of a supplied finite signature (large Schröder counts `[1,2,6,22,90,...]`), not new symbols or roles created from consumptive interactions.
- The "supporter budget" counts the finite seed `{e:2}` and finite rule schema but **excludes the unbounded token count and free copying**; unbounded growth is purchased by non-conservation/retention, which the note honestly labels load-bearing in §6.
- At every fixed interface budget `b`, roles are capped at `q_b`; the unbounded role hierarchy is only budget-indexed, and the note itself says `¬Comp` fails and this is not an anti-spectator/`Nov` witness.
- The finite lab is only `N=4`; repair is single-token deletion from the special all-types state `C_n`, and deleting both leaves is absorbing (two-token damage). These are acknowledged in §6 but are essential scope limits.

**Fix / required synthesis wording:** describe W11-C as a **finite-seed retaining term-grammar closure with an explicit unbounded token-count cost**, not as unbounded endogenous semantic/organization growth resolving W10-B/W10-J. In any status/synthesis table, carry the fixed-budget cap `q_b`, supplied constructor basis, retention cost and 2-token absorbing failure as the headline qualifications. No claim that this supplies W10-B's missing non-gadget invariant.

### E4 — W11-I W2 doubling rule violates the lane's declared finite local rule schema (moderate)

**Locator:** `notes/computation_as_spacetime/wave11/W11-I_fresh_alternative.md` §1 Definition 1 (finite local rule schema `R`), §6 W2 ("one rule `a^n → a^{2n}` (equivalently `w → ww`)"), §7. **[read]**

Definition 1 requires a finite set `R` of local rules each mapping a finite input-type multiset to a finite output-type multiset. `a^n → a^{2n}` for all `n` is an **infinite family of concrete rules** over the word types, or a meta/parametric rule with a variable `n`, neither of which is the declared finite `R`. If `R` is a finite meta-grammar, it must be declared and its locality/arity accounting re-established; otherwise W2 is outside its own PEF class and the "same local rule and event sequence realize a chain or antichain" claim is not a claim about one finite-rule fabric.

**Fix:** either (i) declare an explicit finite parametric rewrite schema with variable type words and prove it satisfies bounded ports/arity and locality, or (ii) replace W2 by a genuinely finite-rule construction (for example an explicit copy event with declared output-fan-out cost) and recompute widths/fresh counts. State the extra cost either way.

### E5 — W11-A "noisy" control is not a world under the declared consumptive rules/budget (moderate reporting/protocol defect)

**Locator:** `notes/computation_as_spacetime/wave11/W11-A_constructive_worlds.md` §4 control table and §6(5), `results.json.noise_control`. **[read]**

The noisy control is described as "each step one random token changes to a random different species" over the same vocabulary/initial budget `(n=2,m=3)`. This is an exogenous token-relabeling process that does not fire the declared rules and does not conserve the declared mass `Mtot`: a token can change from `F` (mass 1) to `T` (mass 3), or `A` to `T`, etc. Its `org_fraction` and spell lengths therefore come from a different stochastic model, not from noise added to the positive consumptive world. The table's phrase "same vocabulary/initial budget" is misleading as a same-model comparison.

**Fix:** explicitly declare the noisy control as an exogenous mutation process (not a rule-instance world), report mass-drift and whether it is intended to model species relabeling only, or replace it with a rule-consistent stochastic/asynchronous noisy variant of the positive rules; do not cite the `0.11–0.435` org-fraction or `max_org_spell=21` as a property of the positive rule class.

### E6 — W11-D D5 overloads `λ` and mixes Moore bound with actual lattice ball formula (minor/moderate)

**Locator:** `notes/computation_as_spacetime/wave11/W11-D_derived_geometry.md` §D5(1)–(3) and proof of (D3). **[read]**

- `λ(G)` is used for the graph-metric **doubling constant** in (D3), while the parenthetical "spectral expanders `(N,Δ,α)` ... equivalently `λ(G)≤αΔ`" uses `λ` for the spectral second eigenvalue, and the same symbol later appears in the LPS sentence. Rename the doubling constant (e.g. `Λ_dbl(G)`) and spectral gap (`λ_2`) distinctly.
- The sentence "for the infinite square lattice (`Δ=4`) the ball has size `1+2r(r+1)`, so `r≳√(f/2)`; for `Δ≥3` fixed, `r=Ω(log_Δ f)`" mixes two distinct necessary bounds: the actual lattice ball size (`1+2r(r+1)`) gives `r≳√f`, while the Moore upper bound `M(4,r)=2·3^r−1` gives only `r≥log_3((f+2)/2)`. Both are necessary, but they are not the same function; state them separately and note which one is tighter for which carrier.

**Fix:** notation cleanup and separate the two bounds; keep the exact finite checks (`Heawood`/`MK16`/`Desargues` ratio `2.5 ≥ 2/3`) as finite corroboration only.

### E7 — W11-E `B_1` repair-closure claim is ambiguous between encoding-specific and logical-bit predicates (moderate definitional defect)

**Locator:** `notes/computation_as_spacetime/wave11/W11-E_objects_identity_memory.md` §1.2 D6, §2.2 Proposition 2(2) ("`A_1=1111` and `B_1=1010` are Δ_single-repair-closed ... under R_copy only, A_1 is repair-closed but B_1 is not"), reported flags `alt_1010_Rcopy=False`, `alt_1010_Rcn=True`. **[read]**

The note does not explicitly define the module predicate `τ_B` used in the repair-closure test. If the target is **encoding-specific** (`τ_B(x) ⇔ x ∈ {0101,1010}`), then `B_1=1010` zeroed at site 0 gives `0010`; under `R_copy` on the path, reaching `1010` is blocked, so `repair-closed=False` is plausible. If the target is the **logical bit value** (`τ_bit1(x) ⇔ x ∈ {1111,1010}`), then from `0010` copy can propagate the surviving `1` at site 2 to sites 1, 0 and 3 and reach `1111`, so that damaged realization is repairable to bit 1; my hand check indicates all single-site zero/flip damages of `B_1` can reach `1111` under `R_copy`, which would conflict with "B_1 is not repair-closed." The note's phrase "same code/bit" conflates these two predicates.

**Fix:** define `τ_A` and `τ_B` explicitly in D6/§2.2, state whether repair closure is to the same **encoding** or the same **logical value**, and re-run the finite check for the defined predicate; report both variants if interesting (encoding-specific repair closure vs logical-bit repair closure are different claims).

---

## 2. Guidance, protocol, provenance and reporting risks

### G1 — Wave-11 conceptual overclaim risk: finite constructive exact examples vs renamed constraints (major guidance)

**Locators:** W11-A §3/§5–6; W11-B §2–4; W11-C §3/§6; W11-D §5/§8; W11-E §5; W11-F §3; W11-I §9. **[read]**

The lanes are generally candid in their own "limits" sections, but a synthesis/status reader can still over-read titles/headlines ("constructive open-ended worlds," "unbounded interface growth," "derived geometry"). Required synthesis discipline:
- Do **not** report Wave 11 as having constructed a non-gadget, supplied-structure-free positive anti-spectator/organized-generativity world. W11-A's world is a finite supplied carrier with all sites pre-seeded and food at every site; `S=M` is conservation; W11-C is a supplied retaining term grammar; W11-B/W11-I are copy/reachability/hitting-set/order-theory results; W11-D/D5 are graph-theory/prior-art inequalities; W11-E is a 16-state finite witness; W11-F is a finite single-token feedback model.
- Report W11-A's "accumulation" only as bounded structural mass/arrangement within the supplied species basis; report its "active turnover" as the genuinely new positive feature relative to tower/hardened controls, while also reporting that controls match structural mass and structural repair and that active-A deletion repair is only partial (`55/62` on P2, `1,360,012/1,376,364` on C3) and not robust for all schedules.
- W11-B's exact theorems are elementary in the declared catalytic copy subclass; general consumptive rules only get closure necessity plus one counterexample (`a→b`, `a→c`, `b+c→d`). Do not present the transversal/Moore/cut results as new general repair theory.

### G2 — W11-G protocol/hash/frozen-verifier honesty: verified core and honest miss; keep `54/55` and `prereg_all_checked_pass=false` visible (guidance)

**Locators:** `experiments/computation_as_spacetime/wave11/W11_G_blinded_round6/run_eval/verification.json`; `notes/.../W11-G_blinded_round6.md` §3.4, §4, §6. **[verified field read + read]**

I read `run_eval/verification.json`: it reports `ok=true`, `n_checks=31`, `n_statuses_recomputed=55`, `failures` present/empty (JSON field printed as `None` in my read; note reports `[]`), consistent with the note's `54/55` evaluator checks and the failed id `h3_census1_cx_exact_blind`. The note **does** preserve the honest miss and states `prereg_all_checked_pass=false`; it explicitly records that the miss is a two-class balanced-accuracy calibration-band miss on an exactly feature-blind observer (`census1` C/X paired same `40/40`, AUC `0.500`, C/X BA `0.4375` outside `[0.45,0.55]` due to 5/40 pairs assigned `S`), not post-hoc tuning. It also discloses: verifier reuses `generator.py`/`observer.py`, so independence is recomputation/metric/status/protocol auditing only; isolation is local cooperative code hygiene; timestamps are local wall-clock/filesystem only. These are good honesty items.

Required reporting:
- Never summarize W11-G as "55/55 preregistered checks pass" or "all evaluator checks pass"; carry `54/55`, failed `h3_census1_cx_exact_blind`, and `prereg_all_checked_pass=false` into status/synthesis.
- Distinguish "verifier `ok=true`" (protocol/status recomputation succeeded, with one preregistered condition false) from "all preregistered predictions passed."
- Do not describe the paired/derived 160 worlds as 160 i.i.d. samples; effective independent units are 40 sources, as the note states.

### G3 — Finite scans/all-parameter claims and duplicated results across lanes (guidance)

**Locators:** W11-B §2/§5; W11-C §4/§6; W11-D §4/§5; W11-I §5/§8; W11-E §4. **[read]**

- W11-A Theorem 1 is a symbolic all-parameter theorem over finite graphs with `m_v≥1`; its repair/control rows are finite (tiny carrier rows, `P2`/`C3`; `m≤5`); do not present finite rows as all-parameter scans. The proof fix in E2 is needed before the theorem text is clean.
- W11-D's asymptotic D5 bounds are analytic plus cited primary sources (HLW/Linial/LLP; LPS original not fetched; MGG simple dedup has no inherited spectral gap), not extrapolated from the finite `N≤256` table. W11-D's finite repair checks cover `n≤20`. Keep that boundary explicit.
- W11-B Theorem 2 (transversal `τ≥f+1`) and W11-I Theorem 4 (support-hitting `τ≥d+1` under support sufficiency) are convergent/overlapping combinatorial characterizations; describe as convergence/standard hitting-set facts, not independent discoveries.
- W11-E's Proposition 2(2) flags in results (`alt_1010_Rcopy=False`) need the explicit `τ_B` definition from E7; otherwise readers will interpret "repair-closed" inconsistently.
- W11-I W2's width/fresh counts depend on the undeclared infinite rule schema (E4); do not cite them as an exact finite-rule fabric result until fixed.

### G4 — W11-D `Q4 ≅ C4□C4` correction and surviving operational results (guidance/positive)

**Locator:** W11-D §D7(2) and §4.2. **[read + arithmetic checked]**

The correction `Q4 ≅ C4□C4 = torus4x4` is correct (`Q4 = K2□K2□K2□K2 = C4□C4`); the W8-J panel reading as distinct carriers was indeed wrong. The matched pair `torus4x4` vs `circ16(1,5)` with identical full ball profile and differing trace is a genuine non-isomorphism witness (subject to E1's cycle-count correction). The matched `torus4x4` vs `circ16(1,4)` separation by `rad=4` vs `3` and ball profiles is also confirmed by my independent computation. Keep these as useful finite corrections/witnesses, not as a derived geometry value.

### G5 — Provenance/hygiene observations (guidance; no file edits made)

- All read notes claim no prior/lane/manuscript edits and no commit; this review did not inspect `git status`/`git diff --cached` before cutoff (honest unchecked item). The only file created by this review is this note.
- W11-A/W11-B/W11-C/W11-D/W11-E/W11-F/W11-G/W11-I note hashes and lab result hashes were not recomputed except W11-G `verification.json` fields and W11-D invariants; the synthesis must not treat the unverified hash/list readbacks as independently verified in this pass.
- No read lane made a physical/quantum-gravity/curvature/dimension/agency/selection claim in its body; where physical/geometric terms appear they are explicitly denied or marked as non-physical declarations. The main risk is synthesis prose over-reading "derived geometry," "unbounded interface growth," or "positive worlds" (G1).

---

## 3. What survives (explicit)

Subject to the corrections above, the following Wave-11 content survives as finite exact evidence/definitions, not as resolution of the central question:

1. **W11-A:** Theorem 1's terminal characterization (finite termination via `Φ`, `Mtot` conservation, terminal `F=0, A=1, S=M`, coefficient identities, `S_v≥1`, and assembled-token/`Org` when `M≥2`) after fixing the E2 proof sentence; exact finite rows for `P2`/`C3` (with the caveat that lab counts were not recomputed in this pass); the structural-damage repair result on the declared mid-state (`del_D`/`clear_struct` restoring in all maximal continuations, min 2 events, P2/C3 counts) as finite exact lab evidence; the active-A deletion partial-repair negative (`55/62` P2, `1,360,012/1,376,364` C3, min 2 events, adversarial stranding); the causal-reach path/star protocol demonstration (`2d−1` depth, `2d` events/food; star depths `1,3,5`, showing low carrier diameter ≠ low causal depth); the dead/static/tower/hardened control separations (as declared finite controls; noisy control only as declared exogenous process per E5); and the honest statement that no mass/semantic novelty beyond supplied vocabulary is created.
2. **W11-B:** The seed-component iff theorem for template-free local copy repair (Theorem 1), schedule independence/repair depth, seed-redundancy bounds, permanent-removal clause; the transversal-number local one-step repair iff and Moore/cone-volume necessary bounds (Theorem 2) with the finite `τ=2/3` checks; the universal causal-cone bound (Theorem 3); degree/connectivity/diameter no-go and exact finite cubic matched comparisons (`Q3`/Wagner, `C5□K2`/Petersen, `K4`-bridge, star; Theorem 4) as finite graph facts; and the closure-necessity/insufficiency counterexample for general consumption (Theorem 5). The explicit non-claim that copy repair is not active turnover survives.
3. **W11-C:** Exact enumeration `[1,2,6,22,90]`/`T_4=121` and the large-Schröder recurrence; reachability of `C_n`; the truncation profile cap `q_b` (`1,3,13,183,33673,1133904603`) and the finite profile counts/witness pairs `u_b,v_b` (checked algebraically for `q_b` and `u_b/v_b` at the stated budgets); single-token repair at `N=4` and `N=2` BFS as finite certificates; the exact fixed-budget cap and the retention/non-conservation boundary as an explicit negative result. Survives **only** with the E3 qualification (supplied retaining grammar, not semantic novelty).
4. **W11-D:** Operational definitions D1–D4 (intervention cones, coordination radius, cut distance, local repair horizon); the finite-speed cone containment and rule-faithfulness no-go; `ρ_{T_all}=ecc(o)`/`rad(G)` under OR-flooding; `λ(a,S)` ultrametric-like inequality and non-metric witness; `R_rep(e)=⌊(ℓ_e−1)/2⌋`, `R_rep^max=⌊(g−1)/2⌋≤rad≤D`; the girth–doubling inequality and expander/torus asymptotic separation (conditional on cited prior art, with E6 notation fix); the `C4→C8` subdivision no-go; the `Q4≅torus4x4` correction and the `torus4x4`/`circ16(1,5)` matched-profile non-isomorphism (with E1 cycle-count correction); and the explicit non-determination/finite-horizon boundaries.
5. **W11-E:** The finite `W4` 16-state separation results as exact finite witnesses: two behaviour classes of size 8; `1111` vs `1000` same immediate behavior but different repair closure under `R_copy`; encoding conversion `A↔B` under `R_copy+cnot`; replacement thread with disjoint supports and symmetry ambiguity; memory relation table for frozen/copy/full/one-sided continuations (`A`/`U_∅` diagonal; `B`/`U_copy` count 14/product; `A`/`U_full` 16/product; one-sided flips 8/product); componentwise scale image-of-product theorem and non-componentwise spurious-dependence witness; rule-set-relative repair boundary. Survives with E7's explicit `τ_A`/`τ_B` repair-target definition.
6. **W11-F:** The exact finite local-token worlds and results F1–F5: heterogeneous `L`/`F`/`G` feedback regimes; local-greedy trap and rescue/no-bootstrap; `L` vs `G` default-trajectory indistinguishability separated by deleting `e_2`; availability non-representability by a finite additive cost field; matched-activity non-commensurability (`5/2`, `1/2`, unavailable at `n=3`); single-`L` non-gradient witness/circulation `1/2`; matched `L+F` cancellation as tuned special case; internal/external observer witness and one-step local-Markov property. All only for the declared finite single-token carrier; no common response/geometry overclaim.
7. **W11-G:** The separate-process protocol structure, frozen-hash discipline and disclosed independence limits; the exact C/X and C/M matched-statistic blindness claims as reported (not independently recomputed here except `verification.json` fields); the preserved honest miss `h3_census1_cx_exact_blind` (`54/55`, `prereg_all_checked_pass=false`); the explicit distinction between evaluator `ok=true` and all-preregistered-checks-pass; the effective-sample honesty (40 sources, not 160 i.i.d.).
8. **W11-I:** Theorems 1–4 as symbolic statements under their stated hypotheses: finite-test-repertoire profile cap; Higman/Kruskal finite-basis ceiling under the full subword-pattern test repertoire (and the order/test-repertoire relativity control, subject to E4); strict-potential extinction; support-sufficiency transversal repair criterion; the finite lab's reported width/hitting-survival/potential checks as finite instances (not recomputed here). W1/W3/W4 and the negative/no-novelty statements survive subject to the E4 repair of W2's rule schema.
9. **No physical overclaim survives in the read notes:** none of the read lanes claims spacetime, curvature, spatial dimension, Lorentzian structure, quantum gravity, agency, evolutionary selection or novelty; low diameter is repeatedly distinguished from dimension, and supplied structures are repeatedly distinguished from derived organization. This is a genuine positive hygiene point.

---

## 4. What could not be checked in this pass (explicit residual gaps)

- **W11-H not reviewed at all:** `W11-H_lean_cores.md`, `proofs/lean/CausalFabric/` new module/Integration/README/CORRESPONDENCE changes and `W11_H_lean/cf_verify_w11.json` were not read or checked. Therefore no finding on Lean honesty, `sorry`/axiom/probe counts, correspondence gaps, module/theorem counts, or compile status is made. This is the largest coverage gap of this review; a separate W11-H lean/provenance audit is required before accepting Wave 11.
- **W11-J not reviewed at all:** `W11-J_cross-disciplinary_transfer.md`, its source ledger/primary-locator claims, and `w11j_lab.py`/`results.json` were not read. Therefore no finding on literature claims, primary vs secondary labels, transfer mechanisms or biological/physical overclaim is made.
- **W10 `SYNTHESIS_WAVE10.md` not read** in this pass (only `STATUS_WAVE10.md`); cross-wave consistency of W11 claims against the full W10 synthesis is unchecked.
- **Labs/tests/hashes not re-executed** for W11-A/B/C/D/E/F/I: only W11-D independent carrier arithmetic and W11-G `verification.json` fields were checked. Specifically checkpointed: W11-A `results.json` top-level keys only (no row-by-row recomputation of `P2_m2`/`P2_m4`/`P2_m5`/`C3` counts or control counts); W11-C lab outputs not rerun; W11-B finite graph enumeration not rerun; W11-E/F/I lab results not rerun; no `pytest`/`unittest` suite run; no SHA-256 list recomputed; no `git status --short`/`git diff --cached` run.
- **W11-G official evaluation/truth/blinding audit files** beyond `verification.json` fields were not independently verified (salt commitment ordering, AST/leak checks, blinding audit counts, observer metrics).
- **W11-D D5 primary-source locators** (HLW/Linial/LLP/LPS) were not re-fetched this pass; the note's disclosures (LPS via Linial; MGG simple graph no spectral transfer) were read, not independently checked.

---

## 5. Review manifest

- **File created:** `notes/computation_as_spacetime/wave11/ADVERSARIAL_REVIEW_WAVE11.md` (this file only).
- **Files intentionally not edited:** all prior/lane Wave-11 notes; all `experiments/computation_as_spacetime/wave11/**` labs/results; `W10`/prior waves; `manuscript_causal_fabric.md`; `DIRECTION.md`; Lean/Integration files.
- **Commands/reads actually performed:** read `DIRECTION.md` (90 lines), `WAVE11_BRIEF.md`, `W10 STATUS_WAVE10.md`, W11-A/B/C/D/E/F/G/I notes; read W11-A `results.json` key structure and W11-G `run_eval/verification.json` fields; independent Python adjacency/ball/trace computation for `torus4x4`, `circ16(1,5)`, `circ16(1,4)`; manual arithmetic checks of W11-A Theorem 1 proof sentence, W11-C `q_b` values/counts, W11-D 4-cycle identity and graph invariants.
- **No commit; no `git add`; no pre-existing file changed.** (Staged-file check was not run before cutoff.)

---

## 6. Acceptance summary (for the parent/reviewer)

| Finding | Severity | Status of structural result after correction | Required action |
|---|---|---|---|
| E1 W11-D 4-cycle counts `24/32` vs trace-derived `48/56` | moderate | non-isomorphism survives (trace 640 vs 704; group exponent) | fix field/prose, rerun check |
| E2 W11-A Theorem 1(4) false "R1 leaves structural mass" sentence | moderate | theorem survives via R2/R5-out argument | fix proof |
| E3 W11-C retaining term grammar overclaimed as unbounded organization | major conceptual/reporting | finite closure/cap results survive; semantic/organization claim does not | qualify title/synthesis; carry retention cost + `q_b` |
| E4 W11-I W2 infinite rule schema `a^n→a^{2n}` | moderate | order/test-repertoire relativity point survives if schema declared/fixed | declare finite parametric schema or replace W2 |
| E5 W11-A noisy control is exogenous relabeling, not rule world | moderate | positive control separations survive as declared controls | declare cross-model or replace with rule-consistent noise |
| E6 W11-D `λ` overload + Moore/lattice ball mix-up | minor/moderate | bounds survive with corrected notation | cleanup |
| E7 W11-E `τ_B` encoding-specific vs logical-bit ambiguity | moderate | finite witnesses survive once predicate defined | define `τ_A`, `τ_B`, rerun |
| G1 Wave-11 constructive vs renamed-constraint framing | major guidance | partial constructive finite examples; no open-ended/anti-spectator resolution | synthesis must state this explicitly |
| G2 W11-G honest miss/protocol | guidance | `verification.json` verified fields consistent; miss preserved | carry `54/55`, `prereg_all_checked_pass=false`; do not say 55/55 |
| W11-H/W11-J unread | coverage blocker | unknown | dispatch separate audit; do not accept full Wave-11 review without it |
