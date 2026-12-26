## Review

Audit of Round-34 exact lossless-memory synthesis artifacts at `9fe10fd` (read-only; no shell/run tools available, so recorded results were cross-checked by source inspection and manual recomputation).

### Correct (verified manually)

- **Budget grid 91 rows.** `core.budget_classification` (`experiments/round26_round32/round33/round34/core.py:130-163`) loops `s=2..14`, `b1=1..s-1`: `Σ(s-1)=1+…+13=91`. `synthesis_certificate.json` has `budget_row_count: 91` and 91 unique pairs; `verifier.verify_package` rejects duplicate/missing rows (`verifier.py:147-151`).
- **Classification formulas and certificates.** Unrestricted `b1>=3,b2>=3` (witness (3,3)); lossless `(b1>=6,b2>=3) or (b1>=3,b2>=6)` (witnesses (6,3)/(3,6)). Rows with `b<3` carry zero-option certificates; lossless-infeasible rows with both `>=3` carry `profiles_covered` over `{3,4,5}^2`; verified patterns directly in certificate (e.g. budget `[4,4]` covers four profiles; `[6,3]` witness `[6,3]`; `[3,6]` witness `[3,6]`; `[3,7]` witness `[3,6]`; `[7,4]` witness `[6,3]`).
- **Exclusion filter soundness.** `necessary_lossless_filter` (`core.py:38-56`) conditions are genuinely necessary for a lossless all-shared realization: lossless boxes force every pair `(s,t)` with `X_s∩Y_t≠∅` to be reachable at every `q∈X_s∩Y_t`, so `|X_s∩Y_t|≤1`, initial intersection `={q0}` (q0=0 holds since quotient BFS maps init to 0, `round28/core.py:158-168`), and `ready(X_s)∧ready(Y_t)=masks[q]` (argued both inclusions). Duplicate-support families deduplicate to valid distinct-support filter-passing layouts, so `distinct_only=True` exclusion is sound independent of operational realizability. I manually re-derived `(3,3)` filter-zero over all 4 layouts from `EXPECTED_OPTIONS` masks; the independent recomputation in `verifier.independent_filtered_count` matches (all 9 profiles 0; worker_results matches for 5).
- **Witness networks (3,3)/(6,3)/(3,6)/(7,7).** Transcripts in `synthesis_certificate.json` checked against `STEP/MASKS/OUTPUTS/PARTS`:
  - (3,3): 9 reachable pairs, fibers all singletons except q5 with 3 of 4 box elements (loss 1, genuinely correlated); tables match `counterexample_network`.
  - (6,3): supports `{0},{1},{3},{4},{6},{2,5}` × `{0,1,2},{3,5},{4,5,6}`; 8 pairs; q5 fiber `{(s5,t1),(s5,t2)}` is exactly its box; every local table row equals `step(q,a)`/cluster target; ready-vector guard equation holds for all 8 pairs.
  - (3,6): supports `{0,3,4},{2,5},{1,5,6}` × `{0},{1},{2},{4},{6},{3,5}`; 8 pairs; q5 box `{(s1,t5),(s2,t5)}`; all 11 nonempty table rows checked step-by-step.
  - (7,7): replicated support singletons; all 7 action rows equal `step[q][a]` when enabled, `-1` otherwise; outputs match.
- **Minima/premium and region argument.** `min_peak 3/6`, `min_total 6/9`, premium 3/3 follow from witnesses + exclusion; `region_sufficiency_proof` flags true (max≤5 and sum≤8 subsets of the 9 filter-zero profiles). No unrestricted frontier overclaim (`scope_note`).
- **Cost deltas.** Independent recomputation: `A=7`, `d=7` per component, outputs 1 bit/component (`ceil log2(max(2,2))=1`), interface `ceil log2 8 + 2 = 5`; totals (state_count, state_bits, table_entries, table_bits) = (6,4,42,84), (9,5,63,168), (9,5,63,168), (14,6,98,294); deltas `+3,+1,+21,+84`, all other channels 0. Matches certificate and `claims.tsv` R34MEM-06.
- **Layout indices `[6,0]` / `[0,16]`.** Manually reconstructed comp0 candidate ordering (22 candidates) and found exactly 6 valid comp0 families preceding the witness `(1,3,4,6,12)` (indices `{1,2,3,4,15}`, `{1,2,3,4,19}`, `{1,2,3,4,20}`, `{1,2,12,16,19}`, `{1,2,16,19,20}`, plus `(1,3,4,5,20)`), placing it at option index 6; comp1 index 0 is the first valid 3-support family (index `(11,20)`). For (3,6), comp0 index 0 is the first valid 3-support family; layout `[0,16]` is structurally consistent.
- **Lean.** `CausalLosslessMemory.lean` proves the three claimed theorems; statements match the map; no `sorry`/`admit`/`native_decide`/custom `axiom`; only `#print axioms` directives. `lossless_initial_intersection_singleton` correctly includes premise `hq0 : q0 ∈ X s0 ∩ Y t0`.
- **Tamper suite.** All 13 fields in `verifier.verify_tamper_set` are genuinely rejected by `verify_package` logic (I traced each; e.g. row flip at `[1,1]`/first-unrestricted row hits `row_class`/`missing_u_cert`; witness profile `[5,5]` hits network `profile_mismatch`). Claims/source ledger/theorem map counts (8 claims, 11 records, 9 novelty rows, 3 theorems) match files.

### Findings

- **P2 — Checker does not actually check Lean statements.** `check_round26_round34.py:14-16` defines `KEY` statement substrings, but only `set(KEY)` names are compared (`:74-80`); `det['lean_statement_checks']=len(KEY)` reports 3 statement checks without matching any statement text. Smallest fix: assert each `KEY` value appears in the comment-stripped source (or drop/rename the detail key).
- **P2 — Independent verifier gaps for budget-row witness placement.** `verifier.verify_package:155-160` accepts `lossless_witness_profile ∈ {[6,3],[3,6]}` without checking `profile <= budget`; a tampered row `[6,3]` with witness `[3,6]` would pass. Similarly `layout_indices` / `filtered_layout_indices` in witness records and completeness of the 9-profile exclusion coverage are not cross-checked. Committed data is correct; smallest fix: add `all(a<=b for a,b in zip(lp,budget))`, optionally verify `excluded` profile set equals `{3,4,5}²`, and add one tamper case.
- **P2 — `q0=0` is implicit.** `core.necessary_lossless_filter` defaults `q0=0` and `verifier.independent_filtered_count` hardcodes `!= 1`; correct here because the quotient maps `init` to class 0, but neither reads `RS.q0`/`RS['q0']`. Minimal fix: pass/assert `RS.q0` explicitly.
- **P2 — Minor hardcode.** `core.budget_classification` sets `witness_7_7['actual_lossless']=True` rather than deriving it; `verifier.verify_witness` independently recomputes box losslessness for this witness, so this is clean-up only.

### Execution note (tool limitation)

I could not run Python or `lake` (no shell tool). Supervisor should run on the clean tree:
- `python3 experiments/round26_round32/round33/round34/check_round26_round34.py --json` (expect `overall: PASS`)
- `python3 -m pytest experiments/round26_round32/round33/round34/test_round34_contract.py`
- `python3 -m experiments.round26_round32.round33.round34.run_all`
- `cd proofs/lean_mathlib && lake env lean round26_metadata/Round32/Round33/Round34/CausalLosslessMemory.lean`

### Merge verdict

**OK with notes.** No P0/P1 blockers found in the Round-34 artifacts; all numerical claims recomputed manually match, witness networks are valid and lossless where claimed, exclusion logic is sound, and the Lean file is load-bearing. The P2 items are verifier/checker hardening only.