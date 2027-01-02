# W6 Theory Audit Fixes — Adversarial-Review Corrections to Wave-6 Theory Notes

*Dated 2027-01-02. Wave-6 targeted correction pass. Read `DIRECTION.md` and `WAVE6_BRIEF.md` first, then `ADVERSARIAL_REVIEW_WAVE6.md` findings HIGH-3, HIGH-4, MEDIUM-6/7/8/9/10/11/12 and the affected Wave-6 notes. Only the five Wave-6 theory notes (`W6-D`, `W6-B`, `W6-C`, `W6-F`, `W6-J`), the W6-D lab `README.md`, and this new note were changed. No prior-wave file was modified; no commit; no staged files.*

**Evidence labels.** **[R]** adversarial-review finding (`ADVERSARIAL_REVIEW_WAVE6.md`) addressed; **[D]** correction/derivation in this pass; **[V]** verified by diff/grep/command in this pass; **[E]** existing finite lab evidence re-run (unmodified); **[O]** open/residual.

---

## 0. Orientation record (per `AGENTS.md` / `WAVE6_BRIEF.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** The governing question remains what a causal fabric must afford for coherent, extended, *sustained generative* computation, while separating observable behaviour/interventions, causal realization, and geometric/mathematical representation. This pass does not add results to that question; it removes overstatements, proof/type errors, and cross-lane status conflicts that would otherwise contaminate Wave-6 synthesis—most importantly the distinction between syntactic non-arithmeticity and lightface set complexity, the bitmask/c.e.-index conflation in the collapse witness, index slips in trace-complexity identities, and stale cross-lane claims about `GA^{∀∞∃}`, `NGA` without ED, `Π⁰₃` completeness, and positive cofinal existence.
2. **Alternatives and assumptions held open.** No new mathematical assumptions are introduced. The carriers, declarations and cost models remain exactly those of the affected notes: rooted configuration structures/tree fabrics with the declared growing-interface table class for W6-D/W6-B; finite graph carriers with supplied block template `K5` and supplied graph metric for W6-C; finite realization datum `D1` with declared face/fiber targets for W6-F; and the independent Wave-1–5 synthesis object for W6-J. Where the review offered two repairs (typed bitmask/index syntax vs explicit padded index sequence), the typed presentation is adopted in the live W6-D text and the padded-index alternative is recorded alongside it. Old wording is preserved verbatim in dated correction blocks rather than silently rewritten.
3. **What counts as conceptual advance, boundary, or failure.** Advance here is exact correction: a theorem statement/proof that matches its declared types and quantifiers; a qualified complexity claim that does not assert unproved lightface non-arithmeticity; a rooted finite completion that lies in the declared class; base vs blow-up separator values that are correctly labelled; and a synthesis status that distinguishes what Wave-6 actually settled from what remains open. Boundary: unresolved items are kept explicit (ULRF compilation, lightface non-arithmeticity for non-arithmetical `~`, restricted trace-space `Π⁰₃` completeness, positive *organized* generativity, and W6-G/W6-A matters outside this pass). Failure would be: leaving the invalid single-sorted Theorem 5.4(3) proof in force, claiming a lightface non-arithmeticity theorem not proved, reading `(E_0,T_0)` as rooted when `∅∉T_0`, reporting base separators as blow-up separators, or retaining the stale W6-J “open/only oracle-relative/no positive existence” statements.
4. **Avoiding proxy progress.** No theorem count, test count, or edit count is treated as progress. The load-bearing content is whether each named review finding is eliminated in the live text, whether the old wording is preserved in a dated block, and whether the affected finite labs still pass without modification.
5. **Unresolved and redirection.** Still open after this pass: the uniform finite local-rule (ULRF) compilation of the W6-D/W6-B positive `GA^{∀∞∃}` witnesses; lightface complexity of `{c:NGA_~(c)}` for non-arithmetical `~`; tightness of arithmetic upper bounds for `Σ⁰₂`/higher `~`; restricted trace-space `Π⁰₃` completeness (O-W6D-1); a finite-datum positive certificate and a theory of organized (not free-noise) cofinal generativity; and the W6-G/W6-A/other-review items outside this task's scope. These do not redirect the central question; they sharpen the remaining boundary.

---

## 1. Findings addressed and what changed

| Review finding | Affected note(s) | Live correction | Old wording preserved |
|---|---|---|---|
| **HIGH-3** non-arithmetical `~` complexity assertion | `W6-D` §5.1, §5.2, §6 F6 | For non-arithmetical `~`, only the *defining formula* is non-arithmetic in `c`; no lightface non-arithmeticity of the resulting set is claimed. For arithmetical `~`, Theorem 5.3 upper bounds stand. | Yes — `W6-D` §9.1 quotes the three old statements. |
| **HIGH-4** Theorem 5.4 bitmask/c.e.-index conflation | `W6-D` §5.3 | Replaced single-sorted `Syn=ω`, `e~f⇔W_e=W_f` witness with typed `Syn=BITMASK⊔INDEX`: `b~b'` iff same finite set, `e~e'` iff `W_e=W_{e'}`, `b~e` iff `W_e=F_b`. `c_n=b(K∩[0,n])` noncomputable; `f(n)∈INDEX` computable via s-m-n with `f(n)~c_n`; `Comp_~(c)` holds and `NGA_~(c)` false. Records explicit padded-index alternative. | Yes — `W6-D` §9.2 quotes the original theorem/proof bullets and explains the failure. |
| **MEDIUM-6** cross-lane `GA^{∀∞∃}` status conflict / duplicate | `W6-J` §8.1 + inline pointers (`§1.3`, `§3.2`, `§5.1`, `§6.1`, `§6.2(6)`) | Explicit two-level reconciliation: finite-program rooted-configuration-structure `GA^{∀∞∃}` yes (W6-D Thm 2.1 / W6-B Thm 6, same standard phenomenon, two presentations); uniform finite local-rule (ULRF) compilation still open. No claim O-T15-1 fully closed. | Yes — original synthesis text retained with dated inline pointers. |
| **MEDIUM-7** `NGA` without ED / `Π⁰₃` completeness stale | `W6-J` §8.2–8.3 + inline pointers (`§1.3`, `§3.2`, `§6.1`); `W6-D` HIGH-3/HIGH-4 repairs | `NGA_~` definable and representative-independent without ED; arithmetical upper bounds for arithmetical `~` (Thm 5.3); collapse without ED (Thm 5.4 typed); `Π⁰₃` split: trace-space non-completeness (Thm 4.2) vs index-set completeness (Thm 4.4); restricted trace-space question open. | Yes — `W6-J` original text retained; `W6-D` §9 preserves its old wording. |
| **MEDIUM-8** “no positive existence theorem for cofinal accumulation” too strong | `W6-J` §8.4 + §6.2(2) inline reconciliation | W6-B Thm 2 (FPA+PD), Thm 3/Cor. 3.1 (SC+PP / closed+PP) are positive conditional existence theorems for `CofAcc_T`; W6-B Thm 5 still gives no finite-datum positive certificate, and effective versions yield preprogrammed witnesses. Missing item is genuine-organization existence/certificate. | Yes — `W6-J` §6.2(2) quoted and updated inline. |
| **MEDIUM-9** off-by-one `K(T_n)=K(p↾n)+O(1)` | `W6-D` D4, Thm 2.1 proof, Prop. 2.6, Thm 3.1 proof, candidate contributions, residual risk 2; `W6_D` lab README | With D3/D4 indexing `t_i=v_{p↾(i+1)}`, `T_n=e(t_0)#…#e(t_n)` encodes `p↾(n+1)`, so exact identity is `K(T_n)=K(p↾(n+1))+O(1)` (equivalently `K(p↾n)+O(1)` after reindexing to empty root table `t_0=v_{p↾0}`). Limits unchanged (`(n+1)/n→1`). Lab README clarifies its `n`-block `T_n=e(p↾1)…e(p↾n)` is the corresponding `p↾n` truncation. | Yes — `W6-D` §9.3 quotes the old identity sentence and propagation locations. |
| **MEDIUM-10** Theorem 5(1) finite completion need not be rooted | `W6-B` Thm 5(1), lab check sentence | Use rooted finite completion `(E_0,P(E_0))` (or `(E_0,T_0∪{∅})`); note `(E_0,T_0)` itself may have `∅∉T_0`; finite no-infinite-chain conclusion unchanged. | Yes — `W6-B` §10 quotes the two old sentences. |
| **MEDIUM-11** base vs blow-up separators, cycle erosion narrative, codetables/Hamming/shortening/R database | `W6-C` §2.2, Thm 2.8, Prop. 3.1(3), §4.1, Cor. 4.5 | Base separators labelled base (`1,2,Θ(√n),1,Θ(n)`); blow-up separators `Θ(1)`, `Θ(√N)`, conditionally `Θ(N)`; blow-up doubling preservation stated as hand quasi-isometry under `3d−2≤d_B≤4d+2` (fixed-power bound `λ_B≤λ_X^k`, multiplicative constant factor in `δ_dbl`, bounded vs unbounded preserved), finite `n=16` table exact. Cycle-erosion narrative now cites exact BFS (`2,3,4,5` for `C_4–C_7`) and per-epoch blank re-evaluation; no monotone-growth claim. Linear exclusion stated as Hamming bound for `m≤14` plus `[15,8]`/`[16,8]` codetables database records `[R]` (not re-proved) with shortening/zero-padding reduction; Brouwer `A_2` values tagged as database records. | Yes — `W6-C` §11 quotes the three old passages. |
| **MEDIUM-12** “same dual schema / genuine unified account” overstatement | `W6-F` title, abstract, §0, §1, §3 heading, §6, §8, T14 O2 line | Softened to **partial realization-geometry packaging** preserving T14 separation; explicit that CTX face mode is the Boolean/support probabilistic lift, distributional contextuality is singleton-fiber, no common cohomology/natural transformation/latent-space identification, no closure of T14 O2, no ALT-E replacement. | Yes — `W6-F` §12 quotes original headline wording and states qualification. |

**No other review findings were in scope.** In particular W6-G HIGH-1/HIGH-2 and MEDIUM-1/2/3/15/16, W6-A lab metadata string, W6-I, W6-E, and the W6-H source queue were not edited in this pass (see §4 residual risks).

---

## 2. Changes by file (with exact locations)

1. **`notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md`**
   - D4: added indexing paragraph (`T_n` has `n+1` blocks `e(v_{p↾1}),…,e(v_{p↾(n+1)})`, determines `p↾(n+1)`; reindexed alternative; `#` delimiters redundant up to `O(1)`).
   - Theorem 2.1 proof item 3: replaced `p↾n` identity by `K(T_n)=K(p↾(n+1))+O(1)` and adjusted lower/upper bounds (`K(p↾m)≥m−c` with `m=n+1`, `K(T_n)/n→1`).
   - Proposition 2.6 and Theorem 3.1 proof: propagated `K(p↾(n+1))+O(1)`.
   - §5.1 parenthetical, §5.2 “In particular” sentence, §6 F6: qualified non-arithmetical `~` statement (syntax vs lightface set complexity).
   - §5.3 Theorem 5.4: rewritten typed `Syn = BITMASK ⊔ INDEX` theorem/proof; added explicit padded-index alternative and revised interpretation (canonical *code* sequence noncomputable vs computably presentable semantic sequence).
   - Candidate contributions and residual risk 2: updated identity and typed Theorem 5.4 pointer.
   - Added §9 dated correction block (2027-01-02; HIGH-3, HIGH-4, MEDIUM-9) with original wording preserved.
2. **`notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md`**
   - Theorem 5(1): rooted finite completion `(E_0,P(E_0))` (or `(E_0,T_0∪{∅})`).
   - Lab-check paragraph: rooted finite completion and explicit note that `(E_0,T_0)` need not be rooted if `∅∉T_0`.
   - Added §10 dated correction block preserving the two original sentences.
3. **`notes/computation_as_spacetime/wave6/W6-C_uniform_geometry.md`**
   - §2.2 raw-size paragraph: tagged `A_2` values as database records `[R]` not re-proved.
   - Theorem 2.8 linear-separation paragraph: database-record qualification and explicit Hamming/shortening/zero-padding exclusion logic.
   - Proposition 3.1(3): replaced monotone blank-run narrative with per-epoch re-evaluation description and BFS-table citation.
   - §4.1: labelled base families/base separators; replaced separator summary with base vs blow-up values `Θ(1)/Θ(√N)/Θ(N)`; stated quasi-isometry constants and hand-argument status for doubling preservation.
   - Corollary 4.5: base vs blow-up separator qualification.
   - Added §11 dated correction block preserving original passages.
4. **`notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md`**
   - Title/abstract/§0/§1/§3 heading/§6/§8/T14 O2: softened to partial realization-geometry packaging; explicit no common cohomology/functor/latent-space identification; CTX support-layer and distributional-contextuality qualification; not T14 O2 closure/ALT-E replacement.
   - Added §12 dated correction block preserving original headline wording.
5. **`notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md`**
   - Inline dated supersession pointers at §1.3 (GA and NGA bullets), §3.2 (generativity predicates), §5.1(2) (`GA^{∀∞∃}`), §6.1 (generativity bullet), §6.2(1) T11 erratum, §6.2(2) cofinal wording, §6.2(6) `GA` open.
   - Manifest amended sentence.
   - Added §8 “Dated post-Wave-6 reconciliation (2027-01-02)” with the five required items: finite-program vs ULRF `GA^{∀∞∃}`; `NGA` without ED/arithmetical bounds/collapse; `Π⁰₃` trace-space vs index-set split; W6-B conditional positive existence vs no finite-datum certificate; T11/T13 errata corrected in addenda.
6. **`experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/README.md`**
   - Trace-encoding bullet now records the D4 indexing (`n+1` blocks, identity `K(T_n)=K(p↾(n+1))+O(1)`) and clarifies that the lab's checked `n`-block string `T_n=e(p↾1)…e(p↾n)` (length `n(n+2)`) is the corresponding `p↾n` truncation.
   - Lab producer `w6d_lab.py`, `results.json`, and tests were **not** modified.
7. **`notes/computation_as_spacetime/wave6/W6_THEORY_AUDIT_FIXES.md`** (this file, new).

**Not modified:** all other Wave-6 notes/labs (including W6-A, W6-C lab, W6-B lab, W6-F lab, W6-G, W6-E, W6-I, W6-H), all prior-wave notes, `manuscript_causal_fabric.md`, Lean proof files. No commit; no staged files.

---

## 3. Validation and exact commands

All commands from `/home/erikg/causal-fabric`.

1. **`git diff --check`** — exit 0, no whitespace errors in tracked modified files.
2. **Trailing-whitespace check on the six edited existing files** (`grep -nE '[[:blank:]]+$' <file>` for `W6-D`, `W6-B`, `W6-C`, `W6-F`, `W6-J`, and `W6_D/README.md`) — no matches; exit status of grep pipeline shows none.
3. **`git diff --cached --name-only`** — empty (no staged files).
4. **Existing unaffected finite labs re-run (stdlib only, `python3 -B` to avoid bytecode writes):**
   - `python3 -B -m unittest discover -s experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/tests -v` — `Ran 11 tests ... OK` (includes trace parser/injectivity for the `n`-block encoding, tree census, complement tree, greedy lemma, normal form, interval-parity core).
   - `python3 -B -m unittest discover -s experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/tests -v` — `Ran 10 tests ... OK` (including all 22 finite datums and completions; producer hash/determinism).
   - `python3 -B -m unittest discover -s experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/tests -v` — `Ran 13 tests ... OK` (including `f_rep` extinction depths, coding bounds, extra carrier tables, NR construction).
   - `python3 -B -m unittest discover -s experiments/computation_as_spacetime/wave6/W6_F_nonextensive/tests -v` — `Ran 8 tests ... OK` (parity/Mermin face values, toy fiber gap, BW `E_det1`/488 environments).
   - **Note on W6-C `results.json`:** the W6-C suite's `test_rerun_is_deterministic` re-invokes the producer and rewrites `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/results.json` in place; the test asserts `before == after` byte-for-byte (and it passed), so this is a same-content rewrite by the lab's own test, not a content edit. No other lab result file was rewritten (W6-B/W6-D/W6-F result mtimes unchanged).
5. **Content greps for stale wording** — confirmed the live W6-D text no longer asserts `K(T_n)=K(p↾n)+O(1)` outside reindexing remarks and preserved quotation blocks; W6-B’s only `(E_0,T_0)` finite-completion occurrences are in the preserved original quote; W6-C’s `1/2` separator shorthand appears only in the preserved correction block; W6-F’s “genuine unified”/“same dual schema”/“What is genuinely unified” appear only in the preserved correction block; W6-J’s stale status lines carry dated inline pointers to §8.
6. **No new external literature claims** were made in this correction pass; the primary-source ledgers of W6-D/W6-B/W6-C/W6-F are unchanged (the review’s external checks are recorded in `ADVERSARIAL_REVIEW_WAVE6.md`; coding-values re-confirmation is noted in W6-C §11).

---

## 4. Residual risks, scope limits, and notes for integration

1. **ULRF compilation remains open.** The finite-program `GA^{∀∞∃}` witnesses of W6-D Theorem 2.1 and W6-B Theorem 6 are not compiled into a hand-verified fixed finite uniform local-rule table; W6-D D3 uses unbounded interface arity. W6-J §8.1 now says this explicitly. No new claim of full O-T15-1 closure is made.
2. **Lightface non-arithmeticity is not proved.** For non-arithmetical `~`, only the defining formula’s non-arithmeticity is claimed; the resulting set’s lightface complexity is open. Tightness of W6-D Theorem 5.3 upper bounds for `Σ⁰₂`/higher `~` is open, and Theorem 5.4 is a specific typed `Π⁰₂` collapse witness, not a classification.
3. **Trace-space vs index-set `Π⁰₃`.** W6-D Theorem 4.2 rules out completeness for all `Π⁰₃` sets under computable continuous reductions; restricted trace-space completeness avoiding computable points (O-W6D-1) is open; index-set completeness (Theorem 4.4) depends on the standard numbering.
4. **W6-C database and base/blow-up qualifications.** `codetables.de` linear bounds and Brouwer `A_2` values remain `[R]` database records (not re-proved here); the asymptotic blow-up doubling/separator claims are hand quasi-isometry arguments, with only the finite `n=16` table exact. The W6-C lab `results.json` was rewritten byte-identically by the suite's own determinism test (`before == after` asserted and passed); no W6-C content edit was made. The summary table in `W6_CORRECTIONS_T11_T13.md` still uses the historical shorthand “separators `1/2` to conditional `Θ(N)`”; W6-C §4.1 and §11 are the authoritative base/blow-up statement (that correction note was not in this pass's edit scope).
5. **W6-F scope.** The packaging is partial: no common sheaf cohomology, no categorical natural transformation/equivalence, no identification of latent spaces; CTX is formalized at its Boolean/support layer; distributional contextuality is fiber mode; mixed targets and infinite-dimensional extensions are open. T14 O2 is not closed and ALT-E remains absent.
6. **W6-B finite-datum theorem.** The live correction is the rooted finite completion; the lab code's `finite_completion` comment/JSON statement still refers to `(E_0,T_0)`, but its finite no-infinite-chain check is mathematically unaffected (`(E_0,T_0)` is finite; rootedness is a class-membership condition handled by the note’s `(E_0,P(E_0))`). The W6-B lab was outside the allowed edit scope and was not changed.
7. **W6-J remains a synthesis, not an update of results.** Its §8 reconciliation is dated and points to the W6 notes; it does not re-prove the Wave-6 theorems and leaves the wider §4/§5 discussion and non-targeted stale statements as originally written (with §8 and inline pointers marking the reconciliations). W6-G, W6-A, W6-I, W6-E, W6-H and the W6-H source queue remain outside this pass; see `ADVERSARIAL_REVIEW_WAVE6.md` for their findings.
8. **Validation limits.** No Lean run, no regeneration of any `results.json` (except the byte-identical rewrite by W6-C's own determinism test noted in §3), and no new lab was added. All four affected finite lab test suites pass unmodified; prose corrections are validated by diff/whitespace/grep checks. A reviewer should read the dated correction blocks alongside live text to confirm old/new distinctions. Concurrent lane edits observed in the working tree during this pass (e.g. W6-A/W6-E/W6_EXPLORER/R4 files) are not part of this pass.

---

## 5. Manifest

**Modified (7 files total including this new note):**
- `notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md`
- `notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md`
- `notes/computation_as_spacetime/wave6/W6-C_uniform_geometry.md`
- `notes/computation_as_spacetime/wave6/W6-F_unified_or_ALT_E.md`
- `notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md`
- `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/README.md`
- `notes/computation_as_spacetime/wave6/W6_THEORY_AUDIT_FIXES.md` (new, this file)

**Not modified:** prior-wave files, manuscript, Lean, other Wave-6 notes/labs/results. **Staged:** none. **Committed:** none.

*End of W6 theory audit fixes note.*
