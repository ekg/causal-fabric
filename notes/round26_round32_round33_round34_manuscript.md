# Round 34: Exact Lossless-Memory Synthesis for the Certified Round-32 Specification

Additive nested Round-34 lane on approved Round-33 commit `afe39ec`; all Round1–33 files, manifests and root `claims.tsv` preserved. Scope: finite two-component all-shared-action operational availability specifications.

## 1. Operational and lossless budget semantics

A budget `(b1,b2)` is an upper bound on reachable local-state counts. A realization with profile `(n1,n2)≤(b1,b2)` must choose local support families `X_s,Y_t⊆R` (distinct, output-constant, covering R, initial support containing q0, target-closure), deterministic local transition tables for all participating actions, and must satisfy under reachability from `(q0,0,0)`: support containment, availability/guard equation `mask_a(q)=ready(X_s,a)∧ready(Y_t,a)`, functional refinement (each local tuple maps to at most one residual), exact support projection, and output correctness. Lossless adds `E_q = A_q×B_q` for every residual q, where `A_q={s:q∈X_s}`, `B_q={t:q∈Y_t}`.

Our finite procedure: (1) enumerate local family options for each profile; (2) in lossless mode apply the necessary filters—initial support intersection exactly `{q0}`, every cross-support intersection size ≤1, and all-pair GC; (3) for each surviving layout, run exact operational transition synthesis and independently verify the reachable network and box fibers; (4) for budgets, return a verified witness or an exclusion certificate. **Lean necessary filters** (`CausalLosslessMemory.lean`): any functional lossless realization satisfies pairwise support intersection cardinal ≤1, initial intersection singleton, and all-pair guard correlation. Thus zero surviving layouts under the filters is a sound exclusion; positive witnesses close feasibility.

## 2. Exact classification for the certified Round-32 spec

All 91 positive budget pairs `b1+b2≤14` are classified in `synthesis_certificate.json`:
- **Unrestricted:** feasible iff `b1≥3 and b2≥3`. Componentwise minimal budgets `{(3,3)}`; global minimum peak `max(n1,n2)=3`; global minimum total `n1+n2=6`. Lower bound `n≥3` from zero local options at n=1,2 for both components; witness is the verified `(3,3)` correlated network (loss 1).
- **Lossless:** feasible iff `(b1≥6 and b2≥3) or (b1≥3 and b2≥6)`. Componentwise minimal budgets `{(6,3),(3,6)}`; global minimum peak `6`; global minimum total `9`. Verified lossless witnesses: `(6,3)` (layout indices `[6,0]`) and `(3,6)` (`[0,16]`), both loss 0; generated (7,7) replicated witness also verified lossless.
- **Correlation-elimination premium:** peak `6−3=3` states; total `9−6=3` states. Peak-memory interval `4..7` is closed to exact `6`.

**Region sufficiency.** The verified `(7,7)` lossless witness has peak 7 and total 14. Any realization with peak ≤7 has total ≤14; any realization with total ≤14 lies in the classified region. Hence optimizing over `b1+b2≤14` includes global optima for both scalar objectives. No unrestricted Pareto frontier beyond the exact budget criterion is claimed.

**Exclusion certificates.** Budgets with `b<3` are excluded by zero local options at n=1,2. Lossless budgets with `b1,b2≥3` and not `(b1≥6 or b2≥6)` satisfy `b1,b2≤5`; exhaustive enumeration over all profiles in `{3,4,5}²` checks 4,76,652,1444,12388,106276 layouts at `(3,3),(3,4),(3,5),(4,4),(4,5),(5,5)` and their transposes, finding **zero** layouts passing the necessary lossless filters. The independent verifier recomputes these filtered counts from raw options; every excluded budget references its profile coverage. Static fiber box obstruction (Round-33 `box(E_q)≠E_q`) is distinguished from operational transition/reachability infeasibility; necessary filter exclusion plus Lean theorems ensures soundness.

## 3. Separated cost reports (Round-33 conventions)

| profile | state_count | state_bits | table_entries | table_bits | output/interface/internal/sync |
|---|---|---|---|---|---|
| unrestricted (3,3) | 6 | 4 | 42 | 84 | 2 / 5 / 0 / 0 |
| lossless (6,3)/(3,6) | 9 | 5 | 63 | 168 | 2 / 5 / 0 / 0 |
| replicated (7,7) | 14 | 6 | 98 | 294 | 2 / 5 / 0 / 0 |

Delta lossless optimal vs unrestricted: `+3` state count total—componentwise `(+3,0)` for `(6,3)` vs `(3,3)` and `(0,+3)` for `(3,6)` vs `(3,3)`—plus `+1` state bit, `+21` table entries, `+84` table bits, zero output/interface/internal/synchronization. Endogenous local action ordering retained; no global clock/tick/free synchronization.

## 4. Lean, verifier and scope

`proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/CausalLosslessMemory.lean` proves `lossless_pairIntersectionsLeOne`, `lossless_initial_intersection_singleton`, `lossless_implies_pairGC`; direct compile rc=0, standard axioms only. `verifier.py` independently recomputes filtered counts, replays all witness networks through Round30 network verifier, checks fiber boxes, recomputes costs and 91 budget rows, rejects 15/15 tampered fields. `worker_harness.py` independently reproduces exclusion counts and witnesses. Scope: all-shared-action specs only; Round-33 private-action negative test retained; general private-action and arbitrary-spec minimal-lossless memory remain open questions. Historical Round-33 count discrepancies (Round33 prose 13/13 or 12 vs executable 16/16) are recorded additively in `notes/round26_round32_round33_round34_round33_errata.md` without modifying preserved Round-33 files.


## 5. Complete transition search and auditor regression

The lossless procedure does not rely on the first feasible witness from a layout solver: after necessary layout filters, `complete_lossless_search_for` runs a lazy exhaustive DFS over every allowed local transition target choice, checking operational reachability, guard correlation, functional refinement, exact supports and every fiber-box equality at closed terminals. The auditor's R=3,A=3 counterexample (masks [7,1,4], outputs [(0,0),(0,1),(1,0)], step [[1,0,2],[0,1,1],[2,2,0]], layout F0=(1,4,3), F1=(1,2,5)) passes the necessary filters; a first-witness-only search is lossy, while the complete DFS finds a verified lossless 6-configuration witness after 28 branches. This regression is committed in `complete_search_regression` and independently checked.
