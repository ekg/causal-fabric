# R14 — One uniform symmetric rule/budget across geometries

**Wave 5, Computation as Spacetime.** Self-contained stdlib lab. Evidence:
`[E]` exact finite experiment produced here; `[I]` inherited from Wave-4 T6 /
R3 and Wave-5 T13 (internal notes, read in full); `[H]` exact enumeration or
proof in this lab. No web/source search this pass (task instruction), no
physical/quantum-gravity claim, no novelty claim beyond packaging and the
T13-C rule correction noted below.

## Question

With **one** fixed anonymous symmetric uniform local rule and **one** matched
budget, do repair, regeneration and accumulation force a geometry
(grid/tree/expander/rewired)? In the supplied metric/graph terms, do
volume/doubling/separator/frontier/effective-dependence metrics get selected?

## Files

- `r14_uniform_repair_geometry.py` — producer; `python3 ...py` regenerates `results.json`.
- `tests/test_r14_uniform_repair_geometry.py` — 11 independent unittest checks
  (do not import producer); `python3 -m unittest <file> -v`.
- `results.json` — full evidence (rule truth table hash, metrics, exact controls).

## The single common rule (budget line)

Alphabet `{blank, inert, 0, 1}` (4 states, `b=2` bits/event), max degree
`Δ=4`, closed-neighbourhood arity ≤5, deterministic synchronous epochs,
anonymous/symmetric in neighbour slots (full 4^5=1024 truth table checked:
`truth_table_sha256=3f4c5776…`, `symmetric=True`).

`f_rep_majority_heal_deferred_blank`:
- self `0` or `1` → output self (bits persist);
- self `inert` → `inert` (pre-existing inert never copies);
- self `blank` → majority of bit-valued neighbours (ties → `0`); with no bit
  neighbour, **keep `blank`** until propagation reaches it.

**Correction to Wave-5 T13-C `[H]`.** T13-C's literal rule sends a blank with
no bit neighbour to `inert`, and `inert` never copies. Then deleting a
contiguous 3-cell gap in a 4-block leaves the far blank inert forever: the
exact P4 trace heals only at distance 1, never by `t=3`. T13-C's verification
2 (induction from nearest survivor) therefore fails for its literal rule.
Deferring blank-to-inert until a bit arrives restores the stated `R_heal=3`
witness; all lab results use this corrected rule. The correction is the only
change to T13-C's task schema.

Task schema executed identically on every carrier: 4-vertex path blocks
pairwise graph distance ≥3, `f=3` single-burst E2 deletion at one epoch,
`R_heal=3`, distributed block-anchor decoder for each record bit, supplied
write channel for capacity growth (A-cap), no endogenous configuration
accumulation claimed (fixed-fabric ceiling `2^{bN}`).

## Exact results at N=36 (same rule, budget, task)

| carrier | Δ | diam | ball r=2 mean | doubling r1 greedy max / packing lb | balanced sep β=2/3 | ball-r2 vertex frontier | blocks n | repair | local eff. slots | syntactic cone r3 mean | bounds |
|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---|
| 6×6 torus | 4 | 6 | 13.00 | 4 / 2 | [4, 8] | 10.00 | 2 | pass | 1 | 23.0 | pass |
| cycle 36 | 2 | 18 | 5.00 | 3 / 1 | 2 exact | 2.00 | 6 | pass | 1 | 7.0 | pass |
| path 36 | 2 | 35 | 4.83 | 2 / 1 | 1 exact | 1.83 | 6 | pass | 1 | 6.5 (min 4) | pass |
| heap binary tree 36 | 3 | 9 | 5.72 | 4 / 2 | 1 exact | 3.44 | 3 | pass | 1 | 9.0 | pass |
| random 4-regular 36 | 4 | 4 | 15.89 | 6 / 1 | [4, 9] | 16.17 | 2 | pass | 1 | 29.0 | pass |
| rewired torus 6×6 | 4 | 5 | 15.72 | 7 / 1 | [4, 8] | 16.22 | 2 | pass | 1 | 31.5 | pass |

Balanced separators for torus/random/rewired are exact only if found by
`k≤3`; otherwise interval `[4, BFS upper]` is reported (small N=16 controls
compute exact values by full subset search). Doubling values are greedy upper
bounds and greedy-packing lower bounds for N=36, exact covering numbers for
N=16. Every main carrier passes repair over all single deletions plus all
≤3-deletion subsets within the block support and sampled full-graph triples
(197–2386 deletion sets per carrier, 2 bit patterns), `max_heal_time=3`,
code min distance 4, accumulation and effective-dependence checks.

### Exact small controls (N=16; exhaustive all deletion sets ≤3: 697 each)

- **Q4 = C4×C4 torus**: ball volumes 1/5/11; exact doubling covering numbers
  r1=3 (all 16 centers), r2=2; exact balanced separator **5**; repair passes
  (max heal 2); identical degree sequence `4^16` to random 4-regular.
- random 4-regular16: exact doubling r1=4 (mean 3.25), separator 4; same
  degree sequence as Q4 yet different metrics.
- cycle16: doubling r1=2 exact, separator 2; path16: separator 1, doubling
  r1 max 2; heap tree16: separator 1, largest ball r1 growth.
- P4 trace (exact): `t0 [blank,blank,blank,1] → t1 [blank,blank,1,1] → t2
  [blank,1,1,1] → t3 [1,1,1,1]`; `healed_at_t2=False`, `healed_at_t3=True`.

### Conditional bounds and the radius-2 boundary `[H]`/`[E]`

Using T13-B1/B2 with `q=4`, `f=3`, per-block local record bit `n_local=1`:
q-ary Singleton `|L_a(R)| ≥ ceil(1/2 + 3) = 4`, q-ary Hamming
`2(1+3m) ≤ 4^m`. All observed radius-3 block cones satisfy this (min 4 on
path, up to 32 on rewired torus); exact P4 radius-2 cone is 3 and is correctly
refuted by the necessary bound (`local_radius2_bound_says_impossible=True`,
and the P4 trace needs 3 epochs). Full-record global anchor cone `m=N` (or 34
on path) satisfies Singleton `m ≥ ceil(n/2)+3`, Hamming, and degree bound
`R ≥ ceil(log_5(ceil(n/2)+3))`. These are necessary conditions, not
achievability of coding-optimal redundancy.

### Non-forcing and effective dependence

- Same rule hash, budget, block task, repair predicate and accumulation schema
  pass on all six N=36 carriers, while diameters range 4–35, ball-r2 volume
  4.83–15.89, separator values/intervals 1 to ≥4–9, frontier 1.83–16.22, and
  syntactic radius-3 cone 6.5–31.5.
- Torus 6×6 and degree-preserving rewired torus share degree sequence `4^36`
  but differ in diameter (6 vs 5), frontier (10.0 vs 16.22) and doubling proxy
  (r1 4 vs 7).
- **Effective dependence is topology-independent within the task**: each local
  block decoder depends on exactly its own 1 logical slot (exact over all `2^n`
  admissible records and worst 3-deletions), although its syntactic radius-3
  cone has mean size 6.5–31.5. Syntax cone ≠ effective dependence; no geometry
  is selected by the rule.
- Accumulation capacity grows with N (greedy packing lower bounds): cycle
  2→6→10 blocks for N=16/36/64; torus 1→2→4; heap tree 2→3→5; random
  1→2→3; rewired 1→2→3. Supplied writes persist block-by-block; no endogenous
  configuration growth is claimed (fixed-fabric ceiling `2^{bN}`).
- **Out-of-budget boundary control**: star36 has diameter 2 but max degree 35
  and ball-r1 max 36 (density `M=N`), violating A1/A4; low diameter alone is
  not a bounded-density/low-doubling geometry.

## Scope and residual risks

Exact finite windows only (N=16, 36, 64); greedy packing gives lower bounds on
capacity, not the packing optimum; `n=Θ(N)` for general bounded-degree graphs
is inherited from T13-C, not proved by this lab. Single-burst E2 only;
repeated adversarial bursts not tested. Repetition code (`m=4n`) is not
coding-optimal. Metric/density/doubling are supplied graph-metric quantities,
not derived from behavior. No physical lift.

## Reproduce

```bash
python3 experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/r14_uniform_repair_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/tests/test_r14_uniform_repair_geometry.py -v
```
