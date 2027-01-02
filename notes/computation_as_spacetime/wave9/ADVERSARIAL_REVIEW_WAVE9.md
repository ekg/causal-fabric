# Wave-9 Independent Adversarial Review

*Independent adversarial review of the Wave-9 artifacts at `/home/erikg/causal-fabric`, written by `research-worker`. Scope reviewed: `DIRECTION.md`, `WAVE9_BRIEF.md`, `ORCHESTRATION_LOG.md`, all available `notes/computation_as_spacetime/wave9/W9-*.md`, and lab evidence under `experiments/computation_as_spacetime/wave9/`. W9-E is absent (no note/lab, despite dispatch); W9-K synthesis is not yet present. Only this review file was created; no research note, lab source, Lean source or commit was modified.*

**Orientation (per `AGENTS.md`, citing `DIRECTION.md`).** The governing question is what a causal fabric must possess for coherent, extended, *sustained generative* organization: distinctions maintained through interventions, transformations continuing, new organization arising and interacting under resource/intervention constraints, without installing a primitive clock, metric, dimension, lattice or physical substrate. This review checks whether the Wave-9 artifacts actually establish the boundaries they claim, whether declarations are honest, and whether finite evidence is being used only for its declared finite scope. It does not treat theorem/test/lab counts as progress on the central question, and it flags any temptation to present supplied structure as emergent or finite gadgets as organized generativity.

**Evidence labels used here.** **[V]** code/verifier/hash actually re-run or re-read in this pass; **[C]** exact counterexample/calculation supplied in this review; **[G]** proof gap or hidden hypothesis; **[O]** overstatement/scope limitation; **[P]** protocol/audit issue; **[X]** absent/unresolved artifact.

---

## 0. Summary of findings, ranked

### Rank 1 — actual false statements / artifacts needing correction

| ID | Location | Severity | Finding |
|---|---|---|---|
| **E1** | `W9-C_intrinsic_geometry.md` §2.1 l.33, Thm A l.42 | **High — theorem false as stated** | `RFT_edge` with `R=∞` is vacuous under the extended-real reading of `dist=∞` for disconnected pairs; Theorem A's conclusion `f+1` edge-disjoint paths / `β₁≥f` then fails. Counterexample: single edge `a–s`, `f=1`, `S={s}`, `R=∞`; `β₁=0<f` and only one edge-disjoint path. Restrict to finite `R`, or define `RFT_edge` as “there exists an `a–s` path of length `≤R`” (so `∞` does not count as a satisfying distance and `R=∞` still requires reachability), or require every `G−F` connected for the `R=∞` case. Lab uses finite `R`, so finite claims and tests are unaffected. |
| **E2** | `W9-D_common_ctxt_cns_or_alt_e.md` §1 l.42, Thm 3 l.142–144, l.223 | **High — false overgeneralization** | “For finite graph covers (binary or arbitrary outcomes), `c_G` is surjective for all models iff `G` is a forest” is false if outcome sets are allowed to be singleton. Counterexample: triangle `v0v1v2v0` with `O_{v0}={0}`, `O_{v1}=O_{v2}={0,1}`. Every pairwise-compatible family extends globally: set `v0=0` and take any joint `P(v1,v2)` matching the `v1v2` edge distribution; its `v0v1` and `v0v2` marginals are forced to the given ones because `v0` is deterministic. The parity cycle witness in Thm 3(3) literally assumes all cycle outcomes `{0,1}`. Correct statement: for finite graph covers with every cycle vertex having `|O_v|≥2` (or all outcomes binary), surjectivity for all compatible models iff forest; for general hypergraphs (Thm 3(1)) the Atserias–Kolaitis/Vorob'ev criterion quantifies over all domains and needs a nontrivial-domain/domain-uniformity hypothesis before being stated as a fixed-domain iff. |
| **E3** | `W9-J_fresh_alternative.md` §2.4 l.141, l.248 vs §3 l.180 and `results.json` | **Medium — artifact/note mismatch** | §2.4 says the tiny-net census used “`8` unit rules on `{a,b}` ... `74` nets, `30` capped, `44` finite; all `15` rooted-antimatroid cases (15/15)”. Current `results.json` and §3 report “`17` candidate rules ... `308` nets total, `225` capped, `83` finite; `33` rooted antimatroids (33/33)”, `50` non-rooted. The §2.4 paragraph and the §5-limit line l.248 (“8 unit rules”) are stale from an earlier lab version. Update both to the current numbers, or explicitly label them as a historical superseded run. |
| **E4** | `W9-C_intrinsic_geometry.md` proof of Thm A(3) l.54 | **Low — arithmetic slip** | The displayed theta-graph calculation says `β₁ = E−V+1 = 2(f+1) − (f+2) + 1 = f`. The arithmetic gives `f+1`; for `f+1` length-2 paths the vertex count is `f+3` (`a,s` plus `f+1` internal vertices), giving `2(f+1)−(f+3)+1=f`. Correct the `V` term; the conclusion `β₁=f` is right. |
| **E5** | `W9-C_intrinsic_geometry.md` Thm A(3) l.46 | **Low — overgeneralized sharpness remark** | “With `S=V\{a}`, deleting all edges incident to an internal degree-2 theta vertex disconnects that source, so global `S=V` sharpness does not follow from the same graph.” For `f=1`, deleting both edges incident to an internal theta vertex is two faults and is not allowed; the theta graph with `f+1=2` paths satisfies `RFT_edge(a,S=V\{a},f=1,R=3)` with `β₁=1=f` and `λ=2=f+1`. Thus the same graph *does* give global sharpness at `f=1`. Qualify the claim to `f≥2`, or note that the obstruction requires two edge deletions. |
| **E6** | `W9-G_dynamical_coupling.md` Cor. G1.1 l.138 | **Medium/low — missing reachability qualifier** | “For every pair `(x,y)` separated by the cut, `d_0^{avoid}=∞` and `Δ_s^t d(x,y)=t`” is not true for arbitrary directed pairs: if the bridge arc is oriented away from `x→y` (or endpoints are not reachable), both `d_0^{use}` and `d_0^{avoid}` can be `∞`, and `Δ` is undefined/not `t`. Example: carrier with one directed arc `u→v`; pair `(v,u)` is separated by the underlying bridge cut but has no directed path. State “for every reachable directed pair whose paths cross the cut” (the lab `P5` is bidirected, so its 12 cross ordered pairs are reachable and tests are unaffected). Also clarify `∞−∞` in (2.5). |
| **E7** | `W9-A_joint_construction.md` Prop. 4.1(1) l.200 | **Medium — observed vs resource type conflation** | The step “`X` finite ⇒ `Nov`'s pairwise-distinct-type clause fails on every infinite history” is valid only if the observed stage type `τ(A_n)` is a function of the finite live resource-type set `X` (e.g. a single token type). In the W7-F generativity datum, `τ` can be a history-derived growing record; a finite CAF type set does not by itself bound the number of distinct observed stage types. In the main `J(T)` construction `X` contains `M(p)` for every even prefix, so for infinite `T` it is infinite and the issue does not arise; but the Proposition as stated should add the observation hypothesis or restrict its claim to “types ever appearing as live token types”. |
| **E8** | `W9-A_joint_construction.md` Thm 3.3(4) l.166, C2 l.284, Thm 5.3(1) l.301 | **Medium/low — logical gap / missing base condition** | Under Theorem 3.3's own hypotheses (`b_0∈ℳ(P_0)` and the realizability clause), the antecedent “if some `b_k∉ℳ(P_0)`” is impossible: induction already proves all `b_n∈ℳ(P_0)`, and the proof text itself shows that assuming all prior `b_i∈ℳ(P_0)` would force `b_k∈ℳ(P_0)`. The clause should be restated as: “if the clause is weakened or fails at stage `k`, or `b_0∉ℳ(P_0)`, then the stage-`k` protocol uses an external primitive outside `ℳ(P_0)`” (or take `k` least with the clause absent). Likewise Definition 5.1 C2 omits `β_0∈ℳ(P_0)` (or `β_0∈P_0`), so the induction in Thm 5.3(1) has no stated base case. Add `β_0∈P_0` (or `β_0∈ℳ(P_0)`) to C2 and repair (4). |

### Rank 2 — proof gaps and hidden assumptions (theorems can be repaired; conclusions usually survive)

| ID | Location | Finding and recommended repair |
|---|---|---|
| **G1** | `W9-B_ulrf_positive_or_boundary.md` Thm 4.2 l.209–213 | The step “no single `v` contains `1/2`, and no single `v` contains both `0` and `3`; hence `V_i∖{ε}⊆0^+` or `⊆3^+`” overlooks `V_i` containing *both* a nonempty `0`-only word and a nonempty `3`-only word. The missing argument is easy: for `u∈U_i`, `0^m∈V_i`, `3^k∈V_i`, the infinitely many concatenations include `u(0^m3^k)^ω`, which has infinitely many `0`s and `3`s and is not in `B(E2)`. Without this argument the classification and the subsequent display for `B` are not justified. Also l.210 says `0^n1^n2^n3^ω` has “finitely many `0` and `3`”; it has infinitely many `3`s (only finitely many `0`s). The non-ω-CFL conclusion remains true after this repair. |
| **G2** | `W9-B_ulrf_positive_or_boundary.md` l.149 | “all tokens atomic; no token is a substring of another” is false for the literal token strings (`Q0` is a prefix of `Q0i`, `Q1` of `Q1d/Q1e`). The serialized JSON uses token lists, so the rewriting model is safe; fix the prose to “atomic token list; tokens are not decomposed into characters” or rename tokens to avoid substring ambiguity. |
| **G3** | `W9-A_joint_construction.md` Thm 5.3(2) l.315 and “general bolt-on observation” | The “general bolt-on observation” is essentially definitional: if a structural predicate `P` is satisfied by a fixed gadget `G` at every stage and preserved under stagewise product attachment, then `P(X(T)⊗G)` holds by hypothesis; concluding that `OG_0 ∧ Joint` accepts noise then adds little beyond the definition of gadget preservation. The finite `J(T)` computation is genuine, but calling Theorem 5.3 a “master obstruction” overstates the added content. Recommend presenting Thm 5.3(2) as a definitional no-go template, with the finite Boolean/`J(T)` witnesses carrying the substantive content, and explicitly list which predicates are *not* of this preserved-gadget form (escape route 5). |
| **G4** | `W9-D_common_ctxt_cns_or_alt_e.md` Thm 3(1) l.142 | The step from the Atserias–Kolaitis `K`-relation local-to-global theorem to “`c_H` surjective for all compatible probability models iff `H` acyclic” needs (i) a nontrivial-domain/normalization hypothesis (see E2), and (ii) a short argument converting `K`-relation pairwise-consistent weights to normalized probability distributions (or restricting to the explicit binary parity witness). Add the domain hypothesis and a normalization sentence; do not cite AK for fixed degenerate domains. |
| **G5** | `W9-C_intrinsic_geometry.md` l.23 | “C6 and 2C3 ... identical anonymous local views” is true for degree/radius-0 data but not for radius-1 rooted induced views: `C3` has triangle views, `C6` has path views. Qualify the view depth (e.g. “identical degree/radius-0 anonymous data”) or use a pair with genuinely identical radius-1 views. |
| **G6** | `W9-A_joint_construction.md` l.247, l.423 | “256 bounded repair patterns all restored” is a finite check over the two stage records (`4×4×16=256` damage choices), not over all 20 nonroot records of the depth-2 tree (the latter would be `4^20`). The statement is true as a bounded sample but should state the sample scope to avoid reading it as exhaustive. |
| **G7** | `W9-B_ulrf_positive_or_boundary.md` Thm 2.2 proof | The WQO pair `(i,j)` is obtained by classical existence with a non-computable `φ,≤`; the proof produces a computable periodic branch by hardcoding `(i,j,β)` but does not claim an effective procedure to find them. The note's residual-risk 3 acknowledges this. No change needed beyond keeping the “existence, not algorithm” wording. |

### Rank 3 — overstatements / scope limitations (no correction to mathematical truth, but should be stated more sharply)

1. **W9-A — finite semantic witnesses are not anti-spectator organization.** The note is honest that `J(T)`, the Boolean clone witnesses, and `Joint^{res}` are finite gadgets; `Theorem 4.7` explicitly reduces `OG_0(J(T)) ∧ Joint^{res}` to `GA^{∀∞∃}(F_T)`. The headline phrase “master obstruction” and “class-indexed obstruction” should be read as a template for fixed finite closure/template classes, not as an exclusion of non-gadget organization. The genuinely load-bearing results are the join-collapse lemma (`J_dom ⇒ product equivalence`) and the exact finite witnesses; the escape routes (meaningful regularity, infinite-rank semantic closure, restricted constructors, non-effective primitives) remain genuinely open. No physics/geometry claim is made.
2. **W9-B — `E2` is a negative boundary, not a positive table.** The note says this repeatedly and correctly. The positive `GA^{∀∞∃}` finite table remains `[O]`; the existence claim in Cor. 5.3 depends on an un-serialized TM→semi-Thue compiler and is not a verified local table. The `ULRF_PN` ω-language question is honestly left open; do not cite Theorem 2.2 as classifying Petri-net ω-languages.
3. **W9-C — `β₁` is graph cycle rank, not dimension/curvature.** The forced content is an inequality/robustness class (`β₁≥f`, edge-disjoint paths, `λ≥f+1` when `S=V\{a}`), not a topological value or a physical geometry; the note says this. The finite fiber `C6` vs `K3,3` correctly shows no value/planarity/diameter/spectrum is forced. Add the finite-`R` correction (E1) and the f=1 sharpness qualifier (E5).
4. **W9-D — comparison map is not a cohomology or latent-space equivalence; ALT-E remains absent.** The note is unusually explicit: no common cohomology, no natural equivalence, no ALT-E. The convex-presheaf comparison datum is a unifying packaging strictly generalizing W8-D's constant-site datum, and the CNS diamond/same-support pair are exact finite theorems. The “site-structural contrast” (tree vs cycle) is a useful structural explanation but is not a full CTX/CNS classification; with the domain caveat (E2/G4) and the declared-class limits, it should not be read as a general obstruction theory. No physical/quantum-gravity claim is present.
5. **W9-F — dense-carrier construction.** The `K_{f,…,f}` count-blind family has rate `→1/f` and beats `1/(f+1)` for all `f≥2`, but `Δ=f(m−1)` is unbounded; for `f=1` diameter is 1, not 2. The note explicitly says low diameter ≠ dimension and does not claim bounded-degree achievability; keep that qualification in any manuscript use. The nonlinear block-separated bound and bridge port-necessity correction are exact and bounded to their declared interfaces. No ratio improvement `(3/14)/(3/7)` is claimed.
6. **W9-G — response calculus is conditional on A1–A7 and is not a physical conservation law.** The note is explicit that `κ_s` is supplied, the gradient “conservation” is graph cohomology, and no curvature/field equation follows. The exact finite witnesses (synergy/saturation, matched coarse parameters, order-dimension non-monotonicity) are valid; the bridge corollary needs the reachability qualifier (E6). The response sign table is a declared-elementary-intervention classification, not a theorem over arbitrary surgery.
7. **W9-H — protocol strengths and residual weaknesses.** Verified: the preregistered verifier hash matches the pre-eval block, the committed hash, and `verification.json`; all three honest misses are preserved (68/71 pass, `prereg_all_checked_pass=false`). Residual protocol limit: all files are created/owned by the same lane in an uncommitted working tree; isolation is same-user cooperative hygiene with local wall-clock timestamps, not OS/namespace/separate-uid isolation or external timestamping; deterministic replay reuses `generator.py`/`observer.py`, so independence is recomputation/metric/status auditing rather than independent reimplementation. Salt-public leakage checks pass (160/160 reconstruction with salt, 0/160 legacy matches, public bundle contains no truth/class/seed/salt tokens). Do not cite “blinded” as cryptographic independence; cite the declared protocol and its acknowledged limits.
8. **W9-I — manual correspondence only.** The full verifier artifact (`/tmp/cf_verify_w9.json`) reports `passed: true`, 23 modules, 2146 constants, 1251 theorem constants, 984/984 probes, zero violations; `Wave9Formal.lean` has no `sorry`/`admit`/`native_decide`/`unsafe`/custom axioms by static scan. The Lean↔Python correspondence is explicitly manual, not mechanically extracted; retain that limitation. The modified tracked files (`Integration.lean`, `README.md`, `CORRESPONDENCE.md`) are the allowed W9-I integration updates, not prior research-source rewrites.
9. **W9-J — fresh formulation, but stale census numbers and limited scope.** The antimatroid/poset/repair results are exact for `n≤4`; the stale §2.4 numbers (E3) must be fixed. The note is honest that the tiny-net census is bounded, that `E1` is a one-rule preprogrammed witness, that the monotone normal form is itself a spectator presentation, and that no organized-generativity criterion is built. The `F_W3` disjunctive-prerequisite and `F_W4` repair counterexample are interesting exact boundary results but do not settle W9-A's anti-spectator target.
10. **W9-E absent; W9-K not yet executed.** `ORCHESTRATION_LOG.md` lists W9-E in Dispatch 1, but there is no `notes/.../W9-E*.md` and no `experiments/.../W9_E*` directory. The log's integration checkboxes remain unchecked. This is an integration/coverage gap: either record W9-E as dropped/failed with a reason, or dispatch it before synthesis. W9-K (fresh synthesis of Waves 1–9) is also absent, so no Wave-9 overall synthesis or manuscript Draft 0.9 should be claimed from these artifacts alone.

---

## 1. Verified computations, hashes and commands

All commands below were run in this adversarial pass. Hashes matched the values recorded in the notes where recorded.

| Artifact | Verification performed | Result |
|---|---|---|
| W9-A `joint_lab.py` / `check_joint.py` | `python3 check_joint.py results.json`; `sha256sum results.json` | `ALL CHECKS PASSED (74 independent checks)`; hash `47bb37dfb766dfafe9e7c8cb0f0dff294c5e0a72e40eecc8f338c9107b39584b` = note |
| W9-B `w9b_ulrf.py` / tests / E2 table | `python3 -m unittest discover -s tests -v`; hashes | 9 tests OK; `E2_ulrf.json` `c3c30a8846871abdc26971ee0a23695ae00336f4ba816485f05e8182b874c58d`; `results.json` `ab7608b422e746857c7abe444c7b20e28d5183bddb878350a04a4bc0f52e3339` = note |
| W9-C `w9c_intrinsic_geometry.py` / tests | `python3 -m unittest tests/test_w9c_intrinsic_geometry.py -v`; `sha256sum results.json` | 7 tests OK; hash `d06f634ed1f04a4c0d35550fe1882b83d87ed9ec65b1ad3cc14ecf6e62c965c8` = note |
| W9-D `check.py` / tests | `python3 check.py`; `python3 -m unittest discover -s tests -v` | `CHECK OK`; 17 tests OK; `results.json` hash `1a874ad8b53686592c5981dce0da72cd4f02513b26ed0fde6c4cdd73ae20639d` (note records no hash) |
| W9-F `independent_check.py` / tests | `python3 independent_check.py`; `python3 -m unittest tests/test_w9f.py -v`; hashes | `{"ok": true, "checks": 20, "failures": []}`; 8 tests OK; `results.json` `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f` = note; copied core hashes match W8-F (`8382bbd0…`, `582244f4…`) |
| W9-G `w9g_lab.py` / tests | `python3 -m unittest discover -s tests -v`; `sha256sum results.json` | 8 tests OK; hash `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc` = note |
| W9-H protocol | `python3 -I independent_verify.py run_eval`; hashes of PREREG/calibration/verifier/verification; `evaluation.json` misses; public schema scan | `ok=true`, 38 checks, `failures=[]`, `metric_mismatches=[]`; prereg `f5887018…`; calibration `304f6e02…`; verifier `8b7b0d84…` = prereg = committed; verification `f7a30a6a…`; 71 prereg checks with 3 preserved fails; public bundle has zero truth/class/salt/seed/level/lane tokens |
| W9-I Lean | Read `/tmp/cf_verify_w9.json`; static grep of `Wave9Formal.lean`; `git diff --stat` | `passed: true`, `failures: []`, 23 modules, 2146 constants, 1251 theorems, 984/984 probes; no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`; tracked modifications are Integration/README/CORRESPONDENCE only |
| W9-J `fabric_lab.py` / `independent_check.py` | `python3 independent_check.py`; `results.json` inspection; `sha256sum` | `72/72` independent checks passed; hash `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40` = note; `results.json` confirms the stale §2.4 numbers (E3) |
| Repository hygiene | `git status`, `git diff --cached --name-only` | No staged files; only pre-existing Wave-9 untracked dirs plus tracked W9-I Lean integration files; this review is the only file added by this pass |

**Notes on what was not re-run.** I did not re-run the full Lean verifier from scratch (used the preserved `/tmp/cf_verify_w9.json` artifact and static scans); did not re-fetch external primary sources; did not run unbounded searches; and did not re-implement the W9-H generator/observer independently (re-ran the frozen verifier as provided). These are residual audit limits, not claims of failure.

---

## 2. Correctness ledger by lane (short)

- **W9-A:** Headline `J_dom` join collapse (Lemma 3.1) and closure idempotence/top (Lemma 3.2) are correct; Boolean clone counts `7,7,18,4` / `9,9,20,20`, `MAJ` witnesses and `MAJ≡AND⊕OR` with constants are exact; `J(T)` construction, control separation, and `J(T)` reduction are correct within their declared finite/tree class. Fix E7, E8, and qualify G3/G6; the “master obstruction” is largely a definitional gadget template, with the exact finite witnesses doing real work.
- **W9-B:** Dickson/WQO monotonicity boundary (Thm 2.2), Petri/VASS corollaries, `E2` invariants/language and non-ω-CFL conclusion are correct; `E2` lab checks and hashes reproduce. Fix G1 proof gap and G2/G3 wording; positive table remains genuinely open. The `E2` non-ω-CFL theorem is a good finite boundary result.
- **W9-C:** For finite `R`, Theorem A's Menger/cycle-rank argument is correct; `C6` vs `K3,3` fiber and fault-local no-go (`C16` vs `C8⊔C8`) are correct and tests pass. Fix E1 (high), E4, E5, G5; the finite results are not affected by E1.
- **W9-D:** Convex-presheaf comparison datum/naturality, duality/homotopy invisibility, tree gluing, CNS diamond/same-support/threshold theorems and W9-D lab are correct in the declared classes; the exact OCB matrix checks pass. Fix E2/G4 (domain hypothesis), and keep ALT-E absence explicit. The homotopy-invisibility point is correct but does not rule out marked-point or magnitude invariants, as the note admits.
- **W9-F:** Multipartite count-blind family, upper bound, nonlinear block-separated bound, bridge port-necessity classification, tensor optima and bounded R34 scan are internally consistent and test-verified. No actual error found; keep dense-carrier/diameter and open-ratio qualifications. `f=1` diameter is 1, not 2 (minor wording).
- **W9-G:** G1–G6 proofs and finite lab are correct in declared classes; verified 8 tests. Fix E6 reachability qualifier; no physics/conservation overclaim found.
- **W9-H:** Frozen verifier discipline repaired relative to W8-H and verified; three honest misses preserved; no leakage found in public bundle; protocol limitations are stated. No mathematical error found in the core J/Q/I/S construction checks; the declared finite classes and 40-source dependence are handled honestly.
- **W9-I:** Lean core compiles per preserved verifier artifact; nonvacuity witnesses and axiom constraints hold; correspondence is manual and honestly labelled. No error found.
- **W9-J:** Antimatroid/poset enumeration, monotone normal form, `F_W3`/`F_W4` witnesses, repair/disjunction theorem and finite-valuation bound are correct for declared scope; fix stale numbers E3 and keep “no organized generativity” limit. The independent check passes.

---

## 3. Priority recommendation

1. **Fix W9-C E1** (restrict `R<∞` or redefine `RFT_edge` with path existence); reissue the theorem statement and ledger. This is the only finding that makes a headline theorem false with a one-line counterexample.
2. **Fix W9-D E2/G4** (domain-size hypothesis on cycle vertices; qualify AK citation). This is the only other headline iff that is false under a literal reading.
3. **Fix W9-J E3** stale tiny-net numbers (artifact/note inconsistency; lab itself is fine).
4. **Fix minor exact slips:** W9-C E4/E5, W9-G E6, W9-A E7/E8, W9-B G1/G2.
5. **Do not upgrade claims:** keep W9-A finite gadget caveat, W9-B open positive table, W9-D no-common-cohomology/no-ALT-E, W9-H cooperative-isolation/blinding limits, W9-I manual correspondence.
6. **Integration gap:** record W9-E as absent/dropped with reason before W9-K; do not claim Wave-9 synthesis/completion until W9-K and any W9-E disposition exist.

---

## 4. Manifest

- **Created by this pass:** `notes/computation_as_spacetime/wave9/ADVERSARIAL_REVIEW_WAVE9.md` (this file only).
- **Modified:** none of `notes/computation_as_spacetime/wave9/W9-*.md`, no lab source, no Lean source, no manuscript, no commit.
- **Staged:** none (`git diff --cached --name-only` empty).
- **Residual risks of this review:** I did not re-run the full Lean build; I did not re-read every cited external paper; the W9-C/E1 and W9-D/E2 findings are analytic counterexamples, not lab additions; finite lab checks remain finite checks and do not prove all-parameter claims.

```acceptance-report
{
  "criteriaSatisfied": [
    {
      "id": "criterion-1",
      "status": "satisfied",
      "evidence": "Reviewed DIRECTION.md, WAVE9_BRIEF.md, all available W9-A/B/C/D/F/G/H/I/J notes and labs, ran representative independent checks, and wrote only notes/computation_as_spacetime/wave9/ADVERSARIAL_REVIEW_WAVE9.md; no prior research/lab source modified and no commit."
    },
    {
      "id": "criterion-2",
      "status": "satisfied",
      "evidence": "Review ranks actual errors (W9-C R=∞ vacuity, W9-D singleton-outcome iff, W9-J stale census, W9-C theta arithmetic/f=1 sharpness, W9-G bridge reachability, W9-A observation/base-case gaps) with exact locations, counterexamples and recommended repairs; records proof gaps, overstatements, protocol/audit limits, W9-E absence, and reproducibility/hash evidence."
    }
  ],
  "changedFiles": [
    "notes/computation_as_spacetime/wave9/ADVERSARIAL_REVIEW_WAVE9.md"
  ],
  "testsAddedOrUpdated": [],
  "commandsRun": [
    {
      "command": "python3 check_joint.py results.json (W9_A_joint_construction)",
      "result": "passed",
      "summary": "74 independent checks passed; results.json hash 47bb37df... matches note"
    },
    {
      "command": "python3 -m unittest discover -s tests -v (W9_B_ulrf)",
      "result": "passed",
      "summary": "9 tests passed; E2 and results hashes match note"
    },
    {
      "command": "python3 -m unittest tests/test_w9c_intrinsic_geometry.py -v",
      "result": "passed",
      "summary": "7 tests passed; results.json hash d06f634e... matches note"
    },
    {
      "command": "python3 check.py; python3 -m unittest discover -s tests -v (W9_D_common_ctxt_cns)",
      "result": "passed",
      "summary": "CHECK OK; 17 tests passed"
    },
    {
      "command": "python3 independent_check.py; python3 -m unittest tests/test_w9f.py -v",
      "result": "passed",
      "summary": "20 independent checks, 0 failures; 8 tests passed; results hash d5c4b84c... matches note"
    },
    {
      "command": "python3 -m unittest discover -s tests -v (W9_G_dynamical_coupling)",
      "result": "passed",
      "summary": "8 tests passed; results.json hash ab301c6c... matches note"
    },
    {
      "command": "python3 -I independent_verify.py run_eval (W9_H_blinded_round4)",
      "result": "passed",
      "summary": "ok=true, 38 checks, 0 failures, 0 metric mismatches; verifier/prereg/commitment hashes agree; 3 honest prereg misses preserved"
    },
    {
      "command": "python3 independent_check.py (W9_J_fresh_alternative)",
      "result": "passed",
      "summary": "72/72 independent checks passed; results.json hash f2914a2f... matches note; verified stale §2.4 census numbers against results.json"
    },
    {
      "command": "static scans and /tmp/cf_verify_w9.json inspection (W9-I Lean)",
      "result": "passed",
      "summary": "passed=true, 23 modules, 2146 constants, 1251 theorem constants, 984/984 probes, 0 failures; no sorry/admit/native_decide/unsafe/custom axioms in Wave9Formal.lean"
    },
    {
      "command": "git status --porcelain; git diff --cached --name-only",
      "result": "passed",
      "summary": "no staged files; only pre-existing Wave-9 untracked artifacts and tracked W9-I Lean integration files, plus this review file"
    }
  ],
  "validationOutput": [
    "All recorded lab/verifier hashes matched notes where stated; W9-H frozen verifier hash equals preregistered and committed hash; W9-I full verifier artifact passed 23/23 modules with zero failures.",
    "W9-J results.json confirms 17 candidate rules / 308 nets / 225 capped / 83 finite / 33 rooted, exposing stale 8-rule/74-net/15-rooted text in note §2.4."
  ],
  "residualRisks": [
    "Counterexamples E1 (R=∞) and E2 (singleton outcome on cycle) are analytic, not added to labs; fixes still need to be made in lane notes.",
    "Full Lean verifier was inspected from the preserved /tmp artifact rather than rebuilt from scratch in this pass.",
    "W9-E has no artifact despite dispatch; W9-K synthesis is not yet present; no waveform completion should be claimed.",
    "W9-H protocol isolation/timestamps are same-user cooperative only; blinding hashes are verified but not externally timestamped."
  ],
  "noStagedFiles": true,
  "diffSummary": "Added only notes/computation_as_spacetime/wave9/ADVERSARIAL_REVIEW_WAVE9.md; no prior research, lab, Lean or manuscript source modified; no commit.",
  "reviewFindings": [
    "blocker: W9-C_intrinsic_geometry.md:33,42 - RFT_edge with R=∞ is vacuous under extended-real dist=∞; Thm A false for R=∞ (single-edge counterexample). Restrict to finite R or require path existence.",
    "blocker: W9-D_common_ctxt_cns_or_alt_e.md:142-144,223 - 'surjective for all models iff forest' false for arbitrary outcomes with singleton cycle vertex; add |O_v|≥2 hypothesis or restrict to binary outcomes.",
    "major: W9-J_fresh_alternative.md:141,248 - stale tiny-net census numbers (8 rules/74 nets/15 rooted) contradict results.json and §3 (17/308/83/33).",
    "minor: W9-C_intrinsic_geometry.md:54,46 - theta arithmetic V=f+2 gives f+1; f=1 global sharpness claim overgeneralized.",
    "minor: W9-G_dynamical_coupling.md:138 - bridge corollary needs reachability qualifier for directed pairs.",
    "minor: W9-A_joint_construction.md:166,200,284 - Thm 3.3(4) antecedent impossible under stated hypotheses; C2 omits base case; Prop 4.1 conflates resource and observed types.",
    "proof-gap: W9-B_ulrf_positive_or_boundary.md:209-213 - mixed 0-only/3-only V_i case omitted from non-ω-CFL proof; parenthetical 3-infinity error.",
    "verified: W9-H protocol hashes, W9-I Lean verifier artifact, and W9-A/B/C/D/F/G/J lab hashes/tests reproduce."
  ],
  "manualNotes": "W9-E is missing despite ORCHESTRATION_LOG dispatch; W9-K synthesis is not yet present. The review file is the only new file from this pass and no source/lab/Lean/prior note was edited or staged."
}
```
