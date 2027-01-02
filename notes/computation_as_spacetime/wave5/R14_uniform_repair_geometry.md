# R14 — Uniform repair/regeneration/accumulation across geometries (Wave 5)

**Lane:** Wave-5 R14, completing the absent lab of T13 (§0–§6).
**Timebox:** strict 15 min; no web/source search (task instruction).
**Evidence labels:** `[E]` exact finite experiment in
`experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/`;
`[H]` proved or exact enumeration here; `[I]` read this pass from internal
Wave-4 T6/R3 and Wave-5 T13 (not external primary sources).

## 0. Orientation record (per `DIRECTION.md`/`AGENTS.md`)

1. **Question.** With ONE common symmetric uniform local rule and matched
   budget, do repair, regeneration and accumulation force a geometry
   (grid/tree/expander/rewired) or only conditional cone/coding bounds?
2. **Alternatives.** (i) repair+accumulation selects low-doubling/grid
   geometry; (ii) only conditional necessary bounds are forced, topology and
   supplied-metric doubling remain unforced; (iii) same degree sequence fixes
   geometry; (iv) fixed finite fabric accumulates configurations; (v) local
   syntactic cone equals effective dependence.
3. **Advance / boundary / failure.** Advance: execute the T13-C witness under
   one declared rule on N=36 grids/cycles/paths/trees/random 4-regular/rewired
   tori and exact N=16 controls, with volume, doubling, separator, frontier and
   effective-dependence metrics; test T13-B1/B2 and radius-2 negative boundary;
   find and repair a literal-rule defect in T13-C. Boundary: no geometry is
   selected; measured metrics differ while the same task passes. Failure:
   repair failing or bounds violated on any carrier.
4. **Avoiding substitute progress.** No theorem/test count is progress. The
   test is whether any geometric invariant is forced without being supplied by
   the graph metric, interface or task clause. Result: none; only the
   conditional cone/coding inequalities hold, and effective dependence is one
   logical slot per local block decoder on every carrier.
5. **Unresolved / redirect.** Finite N only; no asymptotic packing theorem;
   single-burst only; no coding-optimal achievability; no physical lift. T13-C
   rule statement needs correction (below).

## 1. Exact rule correction to T13-C `[H]`

T13-C's rule: blank with no `0/1` neighbour outputs `I` (inert); inert never
copies. Under that literal rule, deleting 3 cells of a 4-path leaving one
survivor fails to heal: the farthest blank first becomes inert and can never
copy. Exact P4 trace under the literal rule: `t0 [⊥,⊥,⊥,1] → t1 [I,I,1,1] →
t2 [I,I,1,1] → t3 [I,I,1,1]`, not all restored. Thus T13-C's verification 2
("induction from nearest survivor, restored by t+3") is false as written.

The lab's rule `f_rep_majority_heal_deferred_blank` keeps a blank with no bit
neighbour as **blank** until a bit neighbour arrives (pre-existing inert still
never copies). Exact P4 trace becomes `t0 [⊥,⊥,⊥,1] → t1 [⊥,⊥,1,1] → t2
[⊥,1,1,1] → t3 [1,1,1,1]`. The rest of the T13-C schema is unchanged. This is
an inherited-note correction found by an exact small control, not an external
novelty claim.

## 2. Executed evidence `[E]`

Budget: alphabet 4 states (`b=2` bits/event), `Δ=4`, closed-neighbourhood
arity 5, full 4^5=1024 truth table enumerated; symmetric in neighbour slots;
bits persist and inert-never-copies lemmas exhaustively verified. Block task:
4-vertex paths, cross-block distance ≥3, `f=3` single-burst E2, `R_heal=3`,
distributed block-anchor decoder, supplied-write capacity A-cap.

Main matched N=36 carriers (same rule hash `3f4c5776…`, same task):
- **6×6 torus**: diam 6; ball r2 13.0; doubling r1 greedy max 4 / packing lb
  2; separator interval [4,8]; frontier r2 10.0; n=2 blocks; repair pass
  (199 deletion sets ×2 patterns, max heal 3); local effective slots 1;
  syntactic cone r3 mean 23.0; all bounds pass.
- **cycle36**: diam 18; ball r2 5.0; doubling 3/1; separator 2 exact; frontier
  2.0; n=6 (2386 deletion sets); repair pass; cone mean 7.0.
- **path36**: diam 35; ball r2 4.83; doubling 2/1; separator 1 exact; frontier
  1.83; n=6; repair pass; cone min 4 (tight Singleton `m=4`, `f=3`, `q=4`).
- **heap binary tree36**: diam 9; ball r2 5.72; doubling 4/2; separator 1;
  frontier 3.44; n=3; repair pass; cone mean 9.0.
- **random 4-regular36**: diam 4; ball r2 15.89; doubling 6/1; separator
  [4,9]; frontier 16.17; n=2; repair pass; cone mean 29.0.
- **rewired torus 6×6** (degree-preserving): diam 5; ball r2 15.72; doubling
  7/1; separator [4,8]; frontier 16.22; n=2; repair pass; cone mean 31.5.
  Shares degree sequence `4^36` with the torus but different metrics.

Exact N=16 controls (exhaustive all deletion subsets ≤3 = 697 each, exact
doubling by set-cover enumeration, exact balanced separator by subset search):
Q4=C4×C4 torus ball volumes 1/5/11, doubling r1=3 exact, separator 5 exact,
degree sequence `4^16`; random 4-regular16 doubling r1=4, separator 4 (same
degrees, different metrics); cycle16 separator 2/doubling2; path16 separator
1/doubling max2; heap tree16 separator 1; P4 heal trace exact above.

Conditional bounds `[H]`: T13-B1/B2 with `q=4`, `f=3`, local bit `n_local=1`
gives Singleton `m ≥ ceil(0.5+3)=4` and Hamming `2(1+3m) ≤ 4^m`. All
radius-3 block cones satisfy (min 4 path; up to 32 rewired). P4 radius-2 cone
is 3 and is correctly ruled impossible, matching `healed_at_t2=False`. Full
record anchor cone satisfies Singleton `m ≥ ceil(n/2)+3`, Hamming, and degree
`R ≥ ceil(log_5(singleton_req))`. Necessity only, not achievability.

Non-forcing `[E]`: same rule/budget/task repair passes on every N=36 carrier
while diam 4–35, ball-r2 4.83–15.89, frontier 1.83–16.22, separators 1 to
≥4–9, syntactic cones 6.5–31.5 all vary. Effective dependence is exactly the
own slot per local decoder on every carrier (exact over all `2^n` records and
3-deletions, verified `[[0],…]` sets); syntactic cone ≠ effective dependence.
Accumulation capacity (greedy packing lb) grows with N: cycle 2→6→10, torus
1→2→4, tree 2→3→5, random 1→2→3 for N=16/36/64; supplied writes persist;
no endogenous configuration growth claimed (ceiling `2^{bN}`). Out-of-budget
star36: diameter 2 but degree 35 and ball-r1 max 36 (density M=N), violating
A1/A4.

## 3. What this changes / does not change vs T6/T13

- Confirms T13-C's non-forcing conclusion with executed evidence and exact
  metrics; adds volume/doubling/separator/frontier/effective-dependence table.
- Confirms T13-B1/B2 numerically as necessary conditions and exhibits the exact
  radius-2 boundary where the Singleton bound excludes `f=3` healing.
- **Correction:** T13-C's literal `f_rep` does not heal contiguous 3-gaps; the
  deferred-blank variant is required for its `R_heal=3` claim. No change to
  T13-B's coding theorem or to the non-forcing counterexample geometry.
- Does not change: supplied metric A4, single-burst scope, no topology/lattice/
  dimension selection, no coding-optimal achievability, no physical lift.

## 4. Residual risks

1. Finite N=16/36/64 windows; greedy packing is a lower bound on capacity and
   `n=Θ(N)` asymptotic claim is inherited, not proven here.
2. Single-burst E2 only; repeated adversarial bursts across epochs untested.
3. 4-fold repetition `m=4n` not coding-optimal; only necessary bounds tested.
4. Separator for N=36 reported exact if found at k≤3, else interval with BFS
   upper bound; doubling N=36 greedy bounds, exact only at N=16.
5. No web/source pass this pass; internal T13/T6/R3 evidence only. No external
   novelty claim, no physical/quantum-gravity claim.

*Only this note and the R14 lab directory were created; no other edits; no
commit; no staged files.*
