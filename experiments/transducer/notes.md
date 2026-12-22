# Lane 6 — open spacetime transducer and exact causal benchmark

## Scope and conventions

Implemented in `experiments/transducer/` with tests in `tests/test_transducer.py`.
All computations are exact integer/rational arithmetic; GF(2) and prime-modular
ranks are reported only as cross-checks, never as numerical certificates.  No
floating-point rank or SVD is used.  Run:

```bash
python3 experiments/transducer/run_experiments.py
python3 -m pytest -q tests/test_transducer.py
python3 seed.py
```

`experiments/transducer/results.json` is deterministic; sha256 at this round:
`d1c50ed9d798b9dbdb39c9626948b6e57932fcf25f384ba4cf077e36e51518ab`.

### Open rectangle, exact time indices and state convention

Local rule convention (same as `seed.py`/`context.md`):
`f_rule(l,c,h) = (rule >> (4*l + 2*c + h)) & 1`.

For width `w` and horizon `h`:
- state at time `t` is `x^t in {0,1}^w`, `t = 0..h`; bit `i` of the integer
  `x^t` is cell `i`, cell `0` leftmost and cell `w-1` rightmost;
- exogenous neighbour pair at step `t` is `(L_t, R_t) in {0,1}^2` for
  `t = 0..h-1`, encoded `b_t = 2*L_t + R_t`;
- one synchronous update is
  `x^(t+1)_i = f(left_i, x^t_i, right_i)` where `left_i` is `L_t` at `i=0`
  otherwise `x^t_(i-1)`, and `right_i` is `R_t` at `i=w-1` otherwise
  `x^t_(i+1)`;
- inputs of the open transducer: `I = x^0` (`w` bits), `L = (L_t)` (`h` bits),
  `R = (R_t)` (`h` bits), total `w+2h` bits;
- outputs: `F = x^h` (`w` bits), `LT = (x^t_0)_{t=0}^{h-1}` (`h` bits),
  `RT = (x^t_{w-1})_{t=0}^{h-1}` (`h` bits), also `w+2h` bits;
- the exact indicator tensor is 1 on every consistent
  `(I,L,R,F,LT,RT)` tuple and 0 otherwise.  For every `(I,L,R)` there is
  exactly one output.

For `w=1`, `LT=RT` (both endpoints are the single cell); they are kept as
two named output legs so left/right gluing is uniform.  At `t=0`,
`LT_0=x^0_0` and `RT_0=x^0_{w-1}` duplicate bits of `I`; again they remain
distinct legs with equality enforced by the indicator.  This is reflected in
the tensors, not silently collapsed.

### Spatial gluing

Joining a left block `w1 x h` to a right block `w2 x h` identifies, for each
`t=0..h-1`:
- left block right-boundary input `R_t` with right block left trace `LT_t`;
- right block left-boundary input `L_t` with left block right trace `RT_t`.

Both `h`-bit interface labels are summed over (tensor contraction).  Because
the synchronous CA is deterministic, each combined input has exactly one
consistent internal label pair, so the sum is 1.  `verify_gluing` compares
the glued relation to direct simulation of width `w1+w2` for every input.
**Result:** 64/64 exact checks pass in `results.json["gluing"]`, across rules
`{0,30,90,102,110,150,170,204}` and splits `(w1,w2,h)` including `(1,1,1)`
(the requested `h=1, w=1` case), `(1,2,1),(2,1,1),(1,1,2),(1,2,2),(2,1,2),
(1,1,3),(2,2,1)`; maximum multiplicity is 1 and zero mismatches.

## Partitions and four-party splits

Four geometric parties:
- `left_wall = (L, LT)` — left boundary inputs and left endpoint trace;
- `right_wall = (R, RT)`;
- `bottom = (I)` — initial time face;
- `top = (F)` — final time face.

Three chosen bipartitions in advance:
`left_wall | rest`, `right_wall | rest`, and
`bottom+top | left_wall+right_wall` ("both time faces together").
Splitting the time faces gives all seven four-party cuts; the remaining four
are `bottom`, `top`, `left_wall+bottom`, and `left_wall+top` (up to
complement).  `rank_profile` computes exact rational flattening ranks for
all seven cuts (plus GF(2)/prime cross-checks and Fraction reference on small
matrices).

Aspect ratios `(w,h) in {(1,1),(1,2),(2,1),(2,2),(3,1),(1,3),(3,2),(2,3),
(3,3)}` for six rules are in `results.json["cut_rank_aspect_ratios"]`.
Examples at `(1,1)`: rule 102 has `left_wall=2, right_wall=4` (directional
information flow), rule 90 has `left_wall=4, right_wall=4`.  At `(3,2)` rule
90 has `left_wall=16, right_wall=16`, `bottom=8, top=8`, pair cuts 32/64.

**Static matched-cut witness.**  At `w=2,h=1`, rules 1 and 50 have identical
chosen cut ranks
`left_wall=3, right_wall=3, time_faces_together=7`, but differ in the split
time-face cuts: rule 1 has `left_wall+bottom=4, left_wall+top=4`; rule 50
has `left_wall+bottom=5, left_wall+top=5`.  Exact rational ranks were also
checked independently with SymPy for this witness.  A search over all 256
rules at `(2,1)` finds 14 chosen-rank groups with multiple extra-cut profiles
(`results.json["matched_chosen_search_w2_h1"]`).  This is a static tensor
flattening-rank distinction only; it is **not** a proved operational or
causal cost separation and is subject to the port-bundling objection.

## Light-cone crop and boundary position

`crop.py` computes the exact geometric backward light cone of chosen output
ports (`F_i`, `LT_t`, `RT_t`), projects the relation onto retained input and
target output ports, and also computes the exact semantic essential input
bits by exhaustive perturbation.  The geometric cone is always a superset of
the semantic dependency set in tested cases; nonlinear rules can have strict
containment.

Examples (`w=3,h=2`):
- rule 90, target `apex_centre` `(F,1)`: geometric cone has 5 input bits
  (`I0,I1,I2,L0,R0`) but only 2 are semantically essential (`L0,R0`), because
  `x^2_1 = L0 XOR R0`; cropped relation is functional, rank 2.
- rule 170, target `all_outputs`: geometric 7 input bits vs 5 semantically
  essential (left-boundary inputs ignored); all standard crops are functional.
- rule 30, `apex_centre`: geometric 5 = semantic 5 bits, rank 2.
Cropped tensors also carry four-party partition ranks on surviving ports
(`cropped_four_party_ranks` in `results.json["light_cone_crops"]`); for causal
crops the omitted input bits are causally irrelevant, so the Boolean support
projection has the same rank as the marginalised tensor (uniform multiplicity
from omitted input assignments).

Boundary position and exterior environment:
- In a homogeneous ring, shifting the block to any position gives identical
  reachable counts, restricted rank profiles, and quotient bits for tested
  cases (`rule 30,90,102,110`, `w=2,h=2,N=5`), as expected by translation
  symmetry.
- With a heterogeneous exterior (`cell_rules=[90,90,170,0,170]`, `N=5`,
  `w=2,h=2`), moving the same block from `pos=0` to `pos=1` changes restricted
  wall-cut ranks from `(left=8,right=16)` to `(left=16,right=8)`; `pos=2`
  gives `(16,16)` (`results.json["environments"]["heterogeneous_boundary_position"]`).
  So boundary position matters when the outside is nonuniform.

## Exact memory benchmark

`benchmark.py` implements the Mealy task: each step reads `b_t=(L_t,R_t)`,
updates `x^(t+1)=F(x^t,b_t)`, and emits the endpoint pair of `x^(t+1)`
(after updating).  Options:
- `init_mode="zero"`: start from `0^w`; `init_mode="all"`: start from every
  `x^0`;
- `final_interior=False`: return only the `h` endpoint pairs;
  `final_interior=True`: also return the final state `x^h`;
- only states reachable at each layer from the allowed initial set are kept;
- input alphabet defaults to all four pairs; restricted alphabets are used in
  the exterior-CA discussion.

Backward signatures from the terminal layer:
- terminal layer: class = full state `x^h` if `final_interior=True`, else one
  class;
- for `t=h-1..0`:
  `sig_t(x) = tuple_{b in alphabet} (endpoint_pair(F(x,b)), sig_{t+1}(F(x,b)))`,
  an ordered tuple of immediate output and successor class for all four inputs
  (or restricted alphabet);
- classes are equal-signature groups; `C_t` is the class count and
  `persistent_bits = ceil(log2(max_t C_t))` with free clock and layer-specific
  transitions.  `verify_quotient` checks rollouts, class consistency, and that
  distinct classes have a distinguishing full suffix at every layer.

Examples (`results.json["memory_benchmark"]["examples"]` contains full
transition tables, class members, and suffixes):

| rule,w,h,init,final | reachable counts | class counts | max classes | persistent bits |
|---|---|---|---|---|
| 110,2,2,zero,False | [1,2,3] | [1,2,1] | 2 | 1 |
| 110,2,2,zero,True | [1,2,3] | [1,2,3] | 3 | 2 |
| 90,3,2,zero,False | [1,4,8] | [1,1,1] | 1 | 0 |
| 90,3,2,zero,True | [1,4,8] | [1,2,8] | 8 | 3 |
| 30,3,2,all,False | [8,8,8] | [8,6,1] | 8 | 3 |
| 102,3,2,zero,False | [1,2,4] | [1,2,1] | 2 | 1 |

Rule 110 `w=2,h=2,zero,False`: layer 1 has two classes `{0}` and `{2}`;
their signatures differ on all four immediate inputs and are separated by
the one-step suffix `(0,0)` (code 0); `all_distinguishing_suffixes` returns
all four one-step suffixes here.  Changing `final_interior` changes this task
to `[1,2,3]` classes and 2 bits; for rule 90 `w=3,h=2,zero` it changes from
0 bits to 3 bits.  Output timing is therefore part of the task definition.

### Baselines

`quotient_storage_metrics`, `baseline_retain_all`,
`time_cut_flattening_rank`/`time_cut_rank_profile`, and
`boundary_query_cache_metrics` count table storage and runtime separately.
For rule 102 `w=3,h=2,zero,False`:
- exact quotient: 1 persistent bit; 12 transition entries, 28 transition
  bits; build 12 state-input pairs / 24 cell evaluations; online runtime 1
  table lookup per step (2 endpoint bits emitted);
- retain all `w` bits: 3 persistent bits; full-state table 32 entries,
  160 bits (8 states x 4 inputs x (3+2) bits); reachable-layer table 12
  entries, 60 bits; on-the-fly runtime 3 cell evaluations/step;
- linear observability rank: reachable rank 1 (layer ranks [0,1,0]), matches
  the quotient class counts [1,2,1]; full-space ranks [3,2,0].  For all 16
  affine elementary rules, exact class counts equal `2^(linear observability
  rank)`: `results.json["affine_linear_observability"]` checks 16 rules x 3
  shapes x 2 init modes x 2 final options = 192 cases with 0 failures (the
  96 memory-benchmark cases also include this comparison);
- ordinary time-cut flattening rank (our definition: flatten the full
  indicator tensor across the temporal cut between boundary ports with time
  `<t` plus `I` and those with time `>=t` plus `F`): rank 8 at every cut,
  bit proxy 3; it is not a tight task-memory bound because it retains trace
  and initial-state leg labels outside this endpoint-output task;
- boundary-query cache (key = initial state if varying + `2h` boundary bits,
  value = `2h` output bits + `w` final bits if required): exhaustive once has
  16 entries, 128 bits, 16 misses; exhaustive twice has 16 entries, 128 bits,
  16 hits and 16 misses; a single repeated query has 1 entry, 8 bits, 15 hits
  and 1 miss.  Cache storage is separated from lookup and miss-simulation
  work.

For nonlinear rule 110 `w=2,h=2,zero,False` (no final interior): exact
quotient is 1 bit vs 2 retained bits; ordinary time-cut flattening rank is 4
at every cut (bit proxy 2); linear observability is not defined (rule is not
affine).  In many tested nonlinear cases `max C_t` reaches `2^w`; the exact
quotient advantage is task- and rule-dependent, not universal.

## Reachability / exterior CA issue

The open-boundary benchmark treats each `b_t` as an independent free input.
When the exterior is itself a CA, boundary streams are not free: they are
neighbour cell values coupled to the block.  `embedding.py` enumerates exact
periodic-ring trajectories (`simulate_ring`), verifies every radial block
entry belongs to the free open relation, and reports how much of the free
boundary space is actually realized:
- rule 90, `w=2,h=2,N=3,all`: only 8 of 64 free block entries and 4 of 16
  streams are realized; only input pairs `(0,0),(1,1)` occur (one exterior
  cell is both neighbours).  Restricted wall-cut ranks drop by half;
- rule 90, `w=2,h=2,N=3`, block initially zero with arbitrary exterior: free
  reachable counts `[1,4,4]` vs ring `[1,2,2]`; free quotient class counts
  `[1,4,1]` (2 persistent bits when final interior not returned) vs
  restricted-alphabet quotient `[1,2,1]` (1 bit);
- rule 90, `w=3,h=2,N=4`, block zero/exterior all: with final interior
  returned, free persistent bits 3 vs restricted alphabet 1 (class counts
  `[1,2,8]` vs `[1,1,2]`);
- rule 150 `w=2,h=2,N=3`, block zero/exterior all: free bits `(False,True) =
  (1,2)` vs restricted `(0,1)`;
- rule 30 `w=2,h=2,N=5,all`: all 16 streams occur in this wider exterior but
  only 32 of 64 block entries are realized; restricted rank profile changes
  (`right_wall` 9 -> 11, `left_wall+top` 7 -> 11).
The free quotient is a **sound upper bound** for any environment because it
handles every boundary stream.  The restricted-alphabet quotients here are a
conservative relaxation (time-independent union of realized pairs), not the
exact minimum for a coupled environment, because future boundary streams
depend on exterior state.  An exact coupled-environment minimum needs either
an explicit environment state or a state-dependent input model; this is
recorded as an open risk, not claimed as achieved.

**Does the static distinction survive different environments?**  The rules
1 vs 50 witness (`w=2,h=1`) was embedded in periodic rings `N=3`, `N=4`,
and `N=5,pos=1`.  In every case their restricted chosen cut ranks still match:
`(4,4,5)` on `N=3` and `(3,3,7)` on `N=4,5`; their restricted
`left_wall+bottom` ranks still differ (`5` vs `8` on `N=3`; `4` vs `5` on
`N=5`).  Thus the static four-party cut distinction survives those exterior
restrictions.  In contrast, rule 30 in the homogeneous ring `N=5,w=2,h=2` has
a restricted profile different from its free profile (`right_wall` 9 -> 11,
`left_wall+top` 7 -> 11) even though all 16 streams appear; realizing all
streams does not realize all 64 free block entries.

## Alice/Bob one-message apex prediction

`apex.py` evolves the radius-`h` initial light cone (`2h+1` cells) to the
apex, splits the cone into Alice/Bob input blocks (`left_rest`: Alice gets
the `h` left-wing cells, Bob gets centre+right; mirror `rest_right`), builds
the exact 0/1 truth table `M[a,b]=apex(a,b)`, and counts distinct rows `D`.
An explicit message map and decoder are verified for every truth-table entry.
Exact message count is `D` (message bits `ceil(log2 D)`).

**Proved rank bridge (in `BRIDGE_STATEMENT`):** for any field `F`,
`rank_F(M_f) <= D` because the row rank is at most the number of distinct
rows.  Therefore `log2 D >= log2 rank_F(M_f)` and
`ceil(log2 D) >= ceil(log2 rank_F(M_f))` for `rank >= 1`: field rank is a
proved lower bound on message bits, not an upper bound.  The same inequality
holds for the `A|BC` flattening rank of the declared 3-party graph tensor
(parties A=Alice input, B=Bob input, C=one-bit apex output), whose rows are
distinct whenever Alice's row functions differ.  Examples from
`results.json["apex"]["reports"]`:
- rule 30, `h=1`, `rest_right`: `D=4`, message bits 2, `rank_Q=rank_GF2=2`,
  `A|BC` rank 3 — rank is strictly loose;
- rule 110, `h=3`, `rest_right`: `D=6`, message bits 3, `rank_Q=rank_GF2=6`;
- rule 102, `h=1`, `left_rest`: `D=1`, message bits 0 (Alice bit irrelevant),
  rank 1;
- rule 90 is affine: `D=2` (message bits 1) for both splits at `h=1,2,3`.
Graph-tensor multipartite flattening ranks (`A|BC`, `B|AC`, `C|AB`) are
reported as static quantities on the declared grouping.  No bridge from
tripartite stabilizer `g/e` or general tensor restriction prices to
one-message deterministic communication is proved here; any such comparison
is stated conditionally and not used as a bound.  In particular, nonlinear
apex graph tensors are not stabilizer states, and the one-way protocol has a
two-party input/output grouping, so lane-2 stabilizer normal-form quantities
would need an explicit restriction/price bridge before applying.

## Open risks / negative results

- The static four-party cut witness (rules 1 vs 50) is only a flattening-rank
  statement; no causal operational advantage or protocol is demonstrated.
  It does not refute the possibility that a cheaper port bundling or a
  conventional invariant explains the difference.
- Ordinary time-cut flattening rank depends on our stated boundary-port cut
  convention; it is reported as a baseline, not a universal lower bound.
- The environment-restricted quotient uses a conservative time-independent
  input alphabet; exact coupled-environment memory may be smaller still and
  requires modeling exterior state.  The free-boundary quotient is sound for
  all environments but worst-case over all `4^h` streams.
- All exact quotient checks cover small widths/horizons (`w<=3,h<=3` typical;
  gluing `w<=2` except `(1,1,3)`); no asymptotic claim is made from these
  finite tests.
- No `g/e` stabilizer normal-form values are computed in this lane; the apex
  multipartite comparison remains conditional pending lane 2 and a bridge
  proof.
