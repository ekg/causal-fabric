# Adversarial Review — Wave 7 (`notes/computation_as_spacetime/wave7/`)

*Independent adversarial review of the Wave-7 lane artifacts. Scope: `DIRECTION.md`, `WAVE7_BRIEF.md`, all eleven lane notes and their labs/checkers. No research/lab source was edited and nothing was staged or committed. This review file is the only new file written by this pass.*

**Method.** Read the notes and the relevant lab entry points; reran independent checkers/unit tests for W7-A/B/C/D/E/F/G/H/J/K; recomputed headline hashes; checked proof statements against the declared definitions and, where possible, against exact finite counterexamples. External primary sources were not re-fetched in this pass; external-source judgments below concern internal consistency and what the lane itself claims to have read, not a fresh bibliographic audit.

## 1. Ranked findings (summary)

| Rank | Lane | Finding | Classification | Action needed |
|---|---|---|---|---|
| **F1** | W7-D | Proposition 3 (tensor submultiplicativity) is false as stated; proof's reachable-set/product factorization claim fails for general specs | **Actual mathematical error / proof gap** | Restrict hypothesis or redefine tensor residual set; do not cite general submultiplicativity |
| **F2** | W7-D | Theorem 2 proof uses a full `k`-way guard intersection for inert components whose participation mask is empty | **Actual proof error; theorem true under stated guard** | Replace with `parts[a]`-restricted guard argument |
| **F3** | W7-B | `Obs_view,R` as a multiset contains `|V|`, while the non-forcing theorem is only stated for `N`-blind (duplication-invariant) predicates | **Definitional ambiguity / overstatement risk** | Make duplication-invariance/`N`-blindness part of the formal behavior class |
| **F4** | W7-C | Theorem 5 labels the two no-gos as statements about **CNS**, but its witnesses are W6-F realization-datum feasibility instances, not process-matrix CNS witnesses | **Terminology/domain overstatement** | Relabel to the declared realization-datum/Boolean support lift; state absence of bridge |
| **F5** | W7-G | Theorem 3.3 assumes every block vertex has exactly one external neighbour, but Construction 3.5's `B'_f` for `f≥3` leaves unported vertices with none | **Proof/application scope gap** | State the `f≥3` extension explicitly (works since `n≥f−1≥2`) or adjust hypothesis |
| **F6** | W7-H | "Pre-reveal commitment" file is created after the salt reveal (though before evaluator scoring) | **Protocol naming/audit clarity error; not a leak** | Rename to post-reveal/pre-evaluation commitment and keep timeline unambiguous |
| **F7** | W7-A | C4 stage-`n` type has `n` bits (`v_{p↾n}`) while the text says it determines `p↾(n+1)` under W6-D indexing | **Minor off-by-one/indexing inconsistency; rates unaffected** | State the reindexing consistently |
| **F8** | W7-J | Duplicate `## Part II — Comparison...` heading and stale "ending at the Part II placeholder" wording | **Formatting/merge defect** | Delete one heading and correct pointer |
| — | W7-E/I/F/K | No mathematical error found in the core statements checked | Verified/limited | Preserve stated limits |

---

## 2. F1 (major): W7-D Proposition 3 is false as stated

**Location:** `W7-D_operational_premium_asymptotics.md:77–90` (Proposition 3 and proof).

**Claim under review.** For any two `k=2` all-shared specs `S,T`, the product spec `S⊗T` satisfies
`u_peak(S⊗T) ≤ u_peak(S)u_peak(T)`, and similarly for `l_peak,T_u,T_l`.

**Defect.** The proof says: *"The reachable tuple set is the product of the reachable pair sets (any pair of words synchronises into a word over `A_S×A_T`)"*. That is false in the declared class: product actions are enabled only when both component actions are enabled, so reachable pairs are synchronized equal-length pairs, not arbitrary Cartesian products of individually reachable pairs. Moreover, a product of admissible specs can have **unreachable product residuals**, in which case the product spec is not realizable at all (every residual must be realized by exact projection), and the product-support witness is not exact.

**Exact counterexample.** Let `S` have `Q={0,1}`, one action `a`, `parts[a]={0,1}`, masks `m(0)=m(1)={a}`, `step(0,a)=1`, `step(1,a)=1`, constant outputs, `q0=0`. It has a strict lossless realization: each component has states with supports `X_0={0}`, `X_1={1}`, initial tuple `(X_0,X_0)`, and transitions `X_0 --a--> X_1`, `X_1 --a--> X_1`. The lane's own `w7d_lib.verify(..., lossless=True)` returns `ok=True`, `pairs=2`, `join_loss=0`.

Now `S⊗S` has four residuals `(0,0),(0,1),(1,0),(1,1)`, one product action `(a,a)`, and all four masks equal `{(a,a)}`; the product step sends every residual to `(1,1)`. From `q0=(0,0)` the only reachable residuals are `(0,0)` and `(1,1)`; `(0,1)` and `(1,0)` are unreachable. No exact realization of `S⊗S` exists. Building the product supports `X_i⊗Y_j` (all four combinations) and the product transitions produces `exact_projection_fail_*` and `lossy_fiber` errors under `w7d_lib.verify` (2 reachable pairs, not 4). Thus the product witness is invalid and, if `u_peak` of an empty fiber is taken as `∞`/undefined, the claimed inequality is false/ill-posed.

**Concrete correction.** Choose one:
1. Add a hypothesis ensuring synchronous padding/identification, e.g. an always-enabled identity/stutter action common to all states, and prove that any pair of reachable residual pairs can be synchronized; or
2. Define `S⊗T` with residual set equal to the reachable product residuals (quotient away unreachable pairs), and prove the product witness is exact for that pruned spec; or
3. State Proposition 3 only for pairs `(S,T)` whose product witness has been verified exact (and explicitly define `u_peak=∞` or "fiber empty" otherwise).

The explicit `R34` tensor-square upper bounds in §4 remain supported by the lab's direct strict verification of those particular witnesses; the general Proposition 3 proof cannot be used to infer them or any other general multi-tensoring claim.

---

## 3. F2 (proof error, theorem repairable): W7-D Theorem 2 guard sentence

**Location:** `W7-D_operational_premium_asymptotics.md:58–70`, especially line 65.

**Defect.** The converse proof says: add one state per inert component with support `Q` and self-loop on every action; it sets `R^{(i)}_Q = ⋃_{q∈Q} m(q)·A_i = ⋃_q m(q)`, then asserts the `k`-way guard intersection `⋂_{i<k} R^{(i)}` equals the two-component guard. But for proper-subset participation `parts[a] ⊆ {0,1}`, an inert component `i≥2` has `A_i = {a : i∈parts[a]} = ∅`, so its ready set is `∅`, not `⋃_q m(q)`. Under the note's actual guard definition (line 36: `a∈m(q) iff for all i∈parts[a], a∈R^{(i)}_{t_i}`), inert components do not enter the guard at all, so the theorem's conclusion is correct; the written proof invokes the wrong (unrestricted) intersection.

**Correction.** Replace the sentence with: for `i≥2`, `R^{(i)}_Q=∅`; the guard quantifies only over `i∈parts[a]⊆{0,1}`, so adding the singleton inert coordinates leaves the guard unchanged; boxes gain a singleton factor. The lab verifier `w7d_lib.py:206–225` already implements the parts-restricted guard, so only the note proof needs correction.

---

## 4. F3 (definitional ambiguity): W7-B `Obs_view,R` vs `N`-blindness

**Location:** `W7-B_realization_fibers_nonforcing.md:112–113, 140, 122–138`.

**Issue.** `Obs_view,R(r)` is defined as the collection/multiset `(∂_R(r,v))_{v∈V}`. A multiset has cardinality `|V|`, so a predicate such as "`|V|=4`" is a function of that observation (on `Δ=3` regular graphs, `K4` and `Q3` have identical rooted views at every vertex, but `N=4` separates them). The theorem's non-forcing conclusion is true only for behaviors explicitly restricted to be duplication-invariant/`N`-blind, as the prose caveat and line 113 say. The caveat is present, but the formal definition of `R`-view-local should not leave the reader thinking every predicate on the multiset is included.

**Correction.** Define the behavior class formally as predicates on rooted views built without multiplicity/`|V|` (e.g. `∀v P`, `∃v P`, or a declared duplication-invariant functional), or define `Obs_view` as the set (not multiset) of views and state that cardinality is not observed. Keep the `K4`/`Q3` and matched-`N` witnesses as they are.

---

## 5. F4 (overstatement/terminology): W7-C "CNS" no-go domain

**Location:** `W7-C_ctxt_cns_or_alt_e.md:181–195` (Theorem 5).

**Issue.** Theorem 5(1) is titled *"No sign-support-factorable complete invariant for CNS"* and concludes *"none is a complete CNS invariant."* The witness pair `R_{1/2}, R_{3/2}` consists of W6-F finite realization data `(X={0,1}, a=(0,1), C={1/2} vs {3/2})`. It proves a statement about sign-support factorability for **feasibility of that realization-datum encoding** (and its Boolean/support probabilistic lift), not about all CNS process-matrix nonzero/nonseparable witnesses. The lane's introduction says "CNS at its Boolean/support probabilistic lift", which is the right qualification; the theorem title and conclusion should carry it explicitly. Likewise "a complete common obstruction theory must use real magnitudes and global process data" should remain explicitly conditional on the declared restricted classes (the note does qualify it elsewhere, but the theorem-level wording is stronger than the proof).

**Correction.** Retitle Theorem 5(1) to "No sign-support-factorable complete invariant for feasibility in the W6-F realization-datum encoding of the Boolean/support lift"; state that a transfer to full process-matrix CNS requires an explicit bridge that is not supplied here. No finite theorem in Theorem 5 changes.

---

## 6. F5 (proof/application scope): W7-G Theorem 3.3 vs `B'_3`

**Location:** `W7-G_coding_hardening.md:202–216, 218–235`.

**Issue.** Theorem 3.3 assumes *every* block vertex in a `K_{f+1}` block has exactly one external neighbour. Construction 3.5's `B'_f` only assigns external length-2 connector paths to base-edge ports; for `f≥3` it adds no pendants, so unported block vertices have no external neighbour. Thus `B'_3` is not literally in Theorem 3.3's hypothesis. The proof nevertheless extends: for a deleted unported vertex with `s=f−1` deleted block neighbours, `n=f−1≥2` blanks and `b=1`, so Rule C's `(b=1 and n≥2)` clause still outputs `x_i`. For `f=2` the construction does add pendants, so the exact-one-external condition is restored there.

**Correction.** State Theorem 3.3 for "at most one external neighbour" and handle `f=2` by adding pendants; or add a short corollary for `B'_f` (`f≥3`) with the `n≥f−1≥2` sentence. The finite `n=16` campaign results and the P1 induction remain valid.

---

## 7. F6 (protocol naming, not leakage): W7-H "pre-reveal commitment"

**Location:** `W7-H_blinded_round2.md:31` and `run_eval/protocol_log.json` phase order.

**Issue.** The protocol log records salt reveal at `2027-01-02T05:05:59.482235Z` and the file named `prereveal_commitment.json` at `05:05:59.483519Z`, i.e. **after** the salt reveal. The genuine pre-observer commitment is `truth_commitment.json` at `05:05:56.821261Z` (containing the salt hash). The later commitment does establish that predictions were fixed before **evaluation**, so this is not a salt/truth leakage; the label "pre-reveal" is misleading and could confuse an external audit.

**Correction.** Rename the artifact/phase to `post_reveal_pre_evaluation_commitment` (or describe it as a prediction commitment made after reveal and before evaluator launch), and keep the timeline in the note precise. Also note that `independent_verify.py`'s "deterministic generator replay" re-runs the same `generator.py`; independence there is limited to recomputing features/observers separately, not to an independent reconstruction of the generator. The note's "independent verifier" claim should carry that qualification.

**Checks performed on W7-H:** all listed hashes match (`PREREGISTRATION.md acd07fbb…`, `frozen_calibration.json f6bfdd24…`, public `f82db5aa…`, truth `edd06076…`, predictions `cf716a2f…`, evaluation `847e3c01…`, protocol `ce7d3088…`, blinding audit `951e1d0a…`, verification restored/verified `5727d180…`); `independent_verify.py run_eval` returned `ok=true`, 79 checks, zero metric mismatches. The 48-pair effective-sample qualification is correctly stated.

---

## 8. Minor findings

**F7 — W7-A C4 indexing.** `W7-A_ulrf_generativity.md` defines C4 at branch stage `n` as `b_1…b_n B` with type `v_{b_1…b_n}`, then Theorem C4(2) says the stage-`n` type determines `p↾(n+1)` under W6-D indexing. It determines `p↾n` in the stated stage indexing; the `n+1` formula requires the reindexed trace (`T_n` starting at the first port table). The note acknowledges reindexing elsewhere (D3 and Theorem 7), so this is an internal off-by-one wording issue, not a rate change. Fix by stating `K(T_n)=K(p↾n)+O(1)` for the stated C4 indexing.

**F8 — W7-J duplicate heading.** `W7-J_fresh_alternative.md:545` and `:551` repeat `## Part II — Comparison with the Wave-6-J realization-fiber proposal`; the preceding text also refers to a "Part II placeholder". Remove one heading and fix the pointer. No mathematical claim changes.

---

## 9. Lane-by-lane verification (no error found in core claims)

- **W7-A.** Read B1–B4, B6, C4, Theorem 7. The bounded-volume lasso, finite-control lasso, dead-end greedy-branch and `C4` arguments are sound; the conditional `𝔘_1` table is explicitly not claimed verified (open limitation, not error). Lab: `7` unittest methods pass; `all_checks_pass=true`.
- **W7-B.** Theorem 1.1 fiber decomposition, Prop 1.2 triviality, universal-cover degeneracy, covering invariants, repair blow-up theorem, and the corrected `S_n` realizer are sound. The H3 erratum is a genuine correction (naive `b_i` first order violates `a_j<b_i`); lab `9/9` tests pass, `67/67` producer checks.
- **W7-C.** Adjunction/kernel operator, exactness criterion, rank theorem, square/collinear counterexamples, and OCB/pinch exact algebra are internally consistent; lab check `CHECK OK`, exact `p_succ(W_OCB)=1/2+√2/4`, `p_succ(W_pinch)=1/2+√2/8`. The only finding is F4 wording.
- **W7-D.** Theorem 1 constant-map `k`-component formula and its star-grid construction are sound; `k=3,R=49` `(4,4,4)` exact witness checks; Theorem 2 conclusion is sound with F2 proof repair. Independent checker: 119 checks, zero failures. Finding F1 is confined to the general tensor proposition; the explicit `R34` tensor-square witnesses were directly strict-verified.
- **W7-E.** Theorem 1 properness/history-surjectivity equivalences, Theorem 2 rooted prime rigidity, the 16-event `W_prime` counterexample, and minimality via constant covering degree (including the `f=4` odd-degree-sum exclusion) are sound; the refuted 12-event triangle-prism candidate is correctly preserved as refuted. `check_results.py` and `9` unittest cases pass.
- **W7-F.** `OG_0` is explicitly a weak criterion; noise/tower/static-repair separations, `F_B` positive witness, spectator-hardening reduction, and the continuation/full-stage-repair no-gos are correct under their stated hypotheses. All `8` independent tests pass; no overclaim found (the spectator limitation is prominently disclosed).
- **W7-G.** `r_2` bounds, exact `f=4`/`f=6` finite brackets, Hamming/Plotkin/GV arithmetic, threshold and count-blind classification, Rule C, and local-support obstruction are consistent; producer 207 checks and independent checker 507 checks pass. Finding F5 is a scope/application wording issue.
- **W7-H.** Protocol, pairwise matched controls, effective-sample caveat, pre-registered misses, and meta-audits are internally consistent after F6 naming correction. `independent_verify.py` recomputation matches headline metrics (`O_MM` 43/48, `O_metric` 38/48, `O_struct` 0.75, exact degree matching 48/48).
- **W7-I.** `Wave7Formal.lean` contains no `sorry`/`admit`/`native_decide`/`unsafe`; the full verifier JSON shows 21/21 modules, 1871 audited constants, 1116 theorem constants, 861/861 axiom probes, zero failures; the Lean statements match the two W6-E/W6-B cores and the note correctly records the non-formalized poset-prefix bridge.
- **W7-J.** The protocol-complex restatements match the cited primary-source statements to the level checked; the lab's exact counts (`0/16`, `3/16`, `0/1728`, `4/4` proper-face maps, `0/4` vs `1/4` same-full-edge tasks, Betti checks) reproduce and the tests pass. Only F8 formatting.
- **W7-K.** Propositions K1–K5, finite tables, RAF boundary, and viability/selection/persistence separations are internally consistent; `15/15` producer checks and `7` unittest cases pass. The finite-window and toy-ecology limitations are stated.

## 10. Residual risks / non-errors

1. **Primary literature not re-fetched.** External theorem numbers/locators in W7-A/B/C/F/G/J/K were not independently checked against the published PDFs in this pass; the review verifies internal use and finite computations, not bibliographic accuracy.
2. **Open boundaries are honestly open.** W7-A's finite ULRF table, W7-B's task-language classification, W7-C's common cohomology/ALT-E (absent), W7-D's exact asymptotics/tensor optima, W7-E's general minimum-base classification, W7-F's interactional closure, W7-G's all-`n` `r_2(n,4)`/general carriers, W7-H's finite sample/cooperative isolation, and W7-K's asymptotic/dynamical extensions are correctly labelled `[O]`/limited; they should not be read as completed theorems.
3. **Test counts are corroboration only.** The labs pass their own checkers, but several checks are finite/random/truncated (W7-H 48 pairs, W7-D bounded `R=4` filter scan, W7-G n=16 campaigns, W7-K small gadgets); the notes generally say so.
4. **W7-D F1 correction is load-bearing.** Until Proposition 3 is repaired or restricted, any synthesis or manuscript sentence asserting general tensor submultiplicativity/premium transfer is unsupported beyond the explicitly verified `R34` witnesses.
5. **Running `independent_verify.py run_eval` rewrites `run_eval/verification.json`'s volatile `verified_utc`.** During this review the verifier was run and the official bytes were restored exactly to SHA-256 `5727d180a3176bd8f3164ca4e5b1a7645279ccf5e807d7aa15d1fdb7f330179c`; no lab source or other official artifact was changed. `git diff --cached --name-only` is empty.

## 11. File manifest for this review

- **Created:** `notes/computation_as_spacetime/wave7/ADVERSARIAL_REVIEW_WAVE7.md` (this file).
- **Not modified:** all Wave-7 notes/labs and prior waves; all tests only executed. No commit; no staged files.
