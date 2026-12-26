I have completed the audit. Here is the report.

## Review

**Audit target:** Round-34 implementation at `a3f38cf` (`experiments/round26_round32/round33/round34/*`, `notes/round26_round32_round33_round34_*`, `proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/CausalLosslessMemory.lean`). No shell/`lake` tool was available; every number/hash/proof below was verified by source reading and hand recomputation. Execution items for the supervisor are listed at the end.

### Correct (verified)

- **Auditor R=3,A=3 regression is genuine and the complete search does find a lossless witness.** Independently recomputed for `mask=[7,1,4]`, `step=((1,0,2),(0,1,1),(2,2,0))`, `q0=0`, `F0=(1,4,3)`, `F1=(1,2,5)`:
  - `necessary_lossless_filter` conditions hold: initial intersection `1&1=1={q0}`; all 9 cross-support intersections have size ≤1 (`3&5=1`, `4&5=4`, `3&2=2`, …); ready vectors `r(1)=r(3)=r(5)=7`, `r(4)=4`, `r(2)=1` give `rx&ry == masks[q]` for all six nonempty pairs.
  - **First-witness-only search is lossy (confirmed):** I traced Round-30's `dfs` (`round26_round30/core.py:352`) on this layout. Its first `'ok'` assignment is `(0,0,0)←2, (1,0,0)←1, (0,0,1)←0, (1,0,1)←0, (0,0,2)←1, (1,0,2)←2, (0,2,0)←2, (1,1,0)←0, (0,1,2)←0, (1,2,2)←2, (0,2,1)←0, (0,2,2)←1, (1,2,0)←1, (1,2,1)←0`, which yields 5 reachable configs with `E_0={(0,0),(0,2),(2,0)} ≠ box={0,2}×{0,2}` (loss 1).
  - **A lossless assignment exists and `found_seen=6` is provably the only possible value:** `A_0={0,2}`, `B_0={0,2}` ⇒ `|E_0|=4`; `E_1={(2,1)}`, `E_2={(1,2)}` ⇒ total 6. Setting `(0,1,2)←2` gives configs `(0,0),(2,1),(1,2),(2,0),(0,2),(2,2)`; I checked containment, guard equation (`r0∧r1`), functional refinement, exact supports (masks `1,4,3` / `1,2,5`) and all three boxes — all pass. So the fix (continuing DFS past an operationally-feasible-but-lossy terminal) is real and correct.
- **`complete_lossless_search_for` (`core.py:102-201`) is sound and complete for a fixed filter-passing layout.** `allowed[(i,s,a)] = {t : Y ⊆ Z_t}`; the DFS re-analyzes from scratch at every node and branches over all `allowed` values of the first unbound reachable key, so every solution's assignment on reachable keys is covered. Terminal checks (support containment, guard equation, functional refinement, exact supports, fiber box) are monotone under extension, so pruning is sound. Accepted witnesses are additionally replayed through `v30.verify_network_realization` and re-checked by Round-33 `analyze_instance(...)['all_lossless_level1']` (`core.py:190-196`).
- **Lossless exclusion is sound independent of search completeness.** The filter is genuinely necessary: functional+box fibers force `|X_s∩Y_t|≤1`, `X_s0∩Y_t0={q0}`, and all-pair GC. I checked the three Lean theorems (`CausalLosslessMemory.lean:31-88`) line by line; all proofs are correct, use only standard axioms, contain no `sorry`/`admit`/`native_decide`/`axiom`, and their statements match the Python filter *exactly* (including `ready Ea X s := (X s ∩ Ea).Nonempty` ↔ `_ready_vec`, and `GuardOnReach` ↔ the DFS guard check). Lean's `Lossless` is implied by exact-support Python losslessness, so the exclusion is not over-strengthened.
- **Zero-filtered-layout exclusion covers the claimed region.** `exclude_lossless_region()` enumerates all 9 profiles in `{3,4,5}²` (plus zero options at n=1,2 for both components). Any lossless-infeasible budget with `b1,b2≥3` satisfies `b1,b2≤5`, and every permitted profile lies in that grid. Min peak 6 and min total 9 follow exactly (`(6,3)/(3,6)` witnesses); `region_sufficiency_proof`'s "peak≤7 ⇒ total≤14" and "total≤14 ⇒ in classified region" claims are arithmetically correct.
- **91 budget rows.** `Σ_{s=2..14}(s-1)=91`, all positive pairs; `verifier.py:111-121` rejects duplicate/missing pairs and re-derives the row classification formulas. Witness profiles `[6,3]`/`[3,6]` are dominance-checked (`verifier.py:138` — the P2 from the prior audit is fixed), and the exclusion profile set is now checked to equal `{3,4,5}²`.
- **Minima/premium/costs.** Recomputed independently: peak/total `3/6` and `6/9`, premium `3/3`, ratios `6/3`,`9/6` ✓. Costs with `A=7, d=7, clog2(n)`, `code bits ceil log2(n+1)`, output bits 2, interface `clog2(8)+2=5`: totals `(6,4,42,84)`, `(9,5,63,168)`, `(9,5,63,168)`, `(14,6,98,294)` ✓, deltas `+3,+1,+21,+84` ✓ — match `claims.tsv` R34MEM-06 and the committed certificate.
- **Tamper suite is 14 and all 14 are genuinely rejected.** I traced each of the 14 mutations in `verifier.py:161-189` against `verify_package`; each hits a live assertion (e.g. row `[6,3]` with witness `[3,6]` hits the new dominance check; `network=None` hits `bad_network_json`). `results.json` records `count:14, all_rejected:true`; `worker_results.json` agrees.
- **Preservation / counts.** `claims.tsv` = 8 rows with ids `R34MEM-01..08`, byte-identical to `notes/.../claims_union.tsv` (both `99c2ca…` in the manifest); source ledger 11 records + 9 novelty rows; theorem map 3 rows matching the 3 Lean declarations; manifest `docs_sha256` covers the same 12 paths the checker checks; `check_round26_round34.py` compares against `git rev-parse afe39ec` plus untracked-file scan under the allowed prefixes and asserts root `claims.tsv` unchanged. Round-33 executable tamper count is 16 (`round26_round32/round33/verifier.py:98-129` = 12+4; `check_round26_round33.py:59`), so the errata's executable-count statement is correct.

### Finding: P1 — the regression's filter check ran against the wrong spec's tables

**Location:** `experiments/round26_round32/round33/round34/core.py:26-56` (`_READY_CACHE`/`_ready_vec`/`necessary_lossless_filter`) and `core.py:283` (`filt=necessary_lossless_filter(F0,F1,RSx.q0)` inside `complete_search_regression`).

**Evidence:** `necessary_lossless_filter(F0, F1, q0=None)` takes only `q0`; it reads the module-global `RS = counterexample_spec()` (7 residuals, `MASKS=(126,62,62,94,94,30,31)`, 7 actions) for `RS.masks[q]`, and `_ready_vec` uses `BASE_CTX.en_masks` — I computed these to be `(64,127,127,127,127,7,25)`. The R=3,A=3 regression layout uses 3-bit supports `(1,4,3)/(1,2,5)` whose own enable masks are `(3,1,5)` and masks `[7,1,4]`. Consequently `_ready_vec` produced 7-bit action masks (`126` for support `1`, `62` for `4`, `62` for `2`, `126` for `3`/`5`) and compared them against the Round-32 mask table:
- `(X=1,Y=1)`: `126&126=126 == RS.masks[0]=126`
- `(X=4,Y=5)`: `62&126=62 == RS.masks[2]=62`
- `(X=3,Y=2)`: `126&62=62 == RS.masks[1]=62`

So the committed `filter_passed: true` was produced by applying the *Round-32* filter to *RSx*'s layouts and is true only by numerical coincidence. The conclusion is nonetheless correct — I recomputed the filter with RSx's own tables (`en_masks=(3,1,5)`, `masks=[7,1,4]`): ready vectors `7,4,7 / 7,1,7` give `7&7=7=masks[0]`, `4&7=4=masks[2]`, `7&1=1=masks[1]` for all six nonempty pairs, so the filter genuinely passes. The bug's visible failure mode is a *spurious* `filter_passed: false` for any layout whose numeric patterns don't line up (`!(7-bit) == (3-bit)`), which would make `complete_search_regression()['ok']` false and `budget_classification()['ok']` false — i.e. a latent false-negative in a load-bearing Oxford-committed regression, not a false claim. It also affects R34MEM-01/§5, which cite "passes filters" as the regression's evidence.

**Smallest fix:** parameterize by spec — `def necessary_lossless_filter(F0, F1, q0=None, rs=None, ctx=None)` deriving `en_masks` from the passed `rs` (and keying `_READY_CACHE` by `(id(rs), X)`), then call `necessary_lossless_filter(F0, F1, RSx.q0, rs=RSx, ctx=ctx)` from `complete_search_regression`, and store `rs` in the returned record. No committed number changes; regenerate `data/results.json`, `synthesis_certificate.json`, `worker_results.json` and the manifest hashes afterwards.

### Finding: P2 — dead `if False else` expression in the new search return value

**Location:** `core.py:199`: `'seen': sorted([list(q) + list(st) for q, st in seen]) if False else len(seen),`. The dead branch builds a list comprehension that is never used; the key silently means "count". Smallest fix: replace with `'seen': len(seen)`, or rename to `reachable_count`.

### Finding: P2 — undocumented constant `restricted_left: true` in all 91 budget rows

**Location:** `core.py:337`; present 91× in `synthesis_certificate.json` and `results.json`. It is a constant `true` on rows where the row itself records `unrestricted_feasible: false` (e.g. budget `[1,1]`), is read by no verifier/checker, and appears nowhere in `notes/`. As a bare adjective it reads like an unchecked scope/feasibility claim. Smallest fix: delete the field, or document it in the manuscript.

### Finding: P2 — `verify_package` does not check per-row exclusion coverage completeness

**Location:** `verifier.py:132-136`. For lossless-infeasible rows with `b1,b2≥3` it only rejects covered profiles that *exceed* the budget (`any(r['profile'][0]>b[0] or ...)`). A row for `[5,5]` carrying a single `(3,3)` entry, or entries with `filtered_count: 5`, would pass, even though the load-bearing claim is "every excluded budget references its profile coverage". The top-level `excluded_lossless_certificate` *is* set-equality checked and independently recomputed, so soundness is unaffected. Smallest fix: assert the covered profile set equals `{(a,b) in {3,4,5}² : a<=b1, b<=b2}` and that each entry's `filtered_count == 0`; add one tamper case.

### Finding: P2 — errata note misquotes the Round-33 prose counts and conflicts with the manuscript

**Location:** `notes/round26_round32_round33_round34_round33_errata.md:3` says Round-33 prose states "14/14 or 12 tamper cases" across "(manuscript/report/STATUS/workers/audit)". Actual Round-33 prose: `round26_round32_round33_manuscript.md:37` = 13/13, `..._report.md:8` = 13/13, `..._STATUS.md:7` = 13/13, `..._workers.md:5` = "12 corruption categories", `..._audit.md:3` = 16/16 and `:12` = "13 fields". No Round-33 file says 14/14 (14 is Round-34's own count). Meanwhile `notes/..._round34_manuscript.md:34` says "13 vs 16 tamper prose", contradicting the errata note. The errata's substantive point (executable/claims = 16) is correct. Smallest fix: change "14/14 or 12" → "13/13 or 12" and drop `audit` from the wrong-count list (or note its internal 16/13 inconsistency separately).

### Finding: P2 — stale wording "Collective-search fix"

**Location:** `notes/round26_round32_round33_round34_report.md:10`. The bullet describes the complete lazy DFS but is labelled "Collective-search fix; 'collective' is a Round-29 availability term (`collective_readiness_mismatch`), unrelated to this change, and reads as a leftover. Smallest fix: "Complete-search fix".

### Finding: P2 — dangling evidence path for the final adversarial report

**Location:** `claims.tsv` R34MEM-08 evidence and `notes/..._round34_audit.md:10` both cite `notes/round26_round32_round33_round34_adversarial_worker_final.md`, which does not exist in the tree at `a3f38cf` and is absent from `manifest.json:docs_sha256` and from the checker's `docs` list in `check_round26_round34.py:104`. (This run will create it; the additive-prefix rule means the checker still passes, but the file will remain unhashed.) Smallest fix: add the path to the checker's `docs` list and `manifest.json:docs_sha256` once the file is committed, or drop the citation.

### Finding: P2 — `complete_lossless_search_for` hardcodes two-component all-shared guard semantics

**Location:** `core.py:132`: `r0 = ready.get((0, s0, a), False); r1 = ready.get((1, s1, a), False)` then `if m != (r0 and r1)`. `ready` is only populated for participating components (`core.py:103-105`), so for any private/proper-subset-action spec the non-participating component defaults to `False`, and the guard check would reject realizable actions. Harmless inside the declared all-shared two-component scope (and the Round-33 negative private-action test is never routed through this function), but the function signature accepts an arbitrary `RS` and would then report `exhausted_transition_assignments` instead of a scope error. Smallest fix: iterate `RS.parts[a]` and `if not all(ready.get((i, st[i], a), True) for i in RS.parts[a])`, or assert `all(p == {0,1} for p in RS.parts)` on entry.

### Merge verdict: OK with notes

No P0. All claim-bearing results (91-row classification, minima 3/6 and 6/9, premium 3/3, costs, exclusion soundness with Lean-backed necessary filters, 14/14 tamper rejections, and the R=3,A=3 lossless regression) independently check out; the one P1 is an evidence-code parameterization defect whose conclusion I verified by hand with the correct tables, fixable in one line without changing any number.

### Execution items for the supervisor (I could not run anything)

1. `cd /home/erikg/causal-fabric && python3 experiments/round26_round32/round33/round34/check_round26_round34.py --json` — expect `overall: PASS`, `details.lean_theorems: 3`, `claims: 8`, `sources: 11`, `budget_rows: 91`. This is also the only route to confirm the manifest `docs_sha256`/`source_sha256` entries (I could not compute SHA-256).
2. `python3 -m pytest experiments/round26_round32/round33/round34/test_round34_contract.py -q`
3. `python3 -m experiments.round26_round32.round33.round34.run_all` then confirm `git status` is clean (regeneration must reproduce `results.json` `81fa35e0…`, certificate `59c66c5d…`, worker results `f332e028…` byte-for-byte).
4. `cd proofs/lean_mathlib && lake env lean round26_metadata/Round32/Round33/Round34/CausalLosslessMemory.lean` — expect rc=0, no `sorryAx`, axioms ⊆ {propext, Classical.choice, Quot.sound}.
5. Confirm `complete_search_regression.found_branches == 28`. I confirmed the qualitative behaviour and `found_seen == 6` analytically (it is forced by the box sizes), but my manual DFS node count for this layout came out lower (23–27 depending on key-discovery bookkeeping), so the exact branch count is the one committed number I could not reproduce by hand.