# Lane 4 — Contextual observation and control

All claims below carry one of the repository status labels:
**proved**, **independently reproduced**, **numerically supported**,
**conjectural**, **refuted**.  Everything here is exact finite enumeration,
exact GF(2) rank, integer table accounting, or deterministic minimax DP;
no floating-point quantity is used as a certificate.  Lane-local ledger:
`claims.tsv` in this directory.  Machine-readable outputs: `results.json`.

## 1. Declared models, interfaces, equivalence, cost units

### Region R

R is an open block of `w` cells of an elementary radius-one CA rule `r`.
State `x in {0,1}^w` (bit `i` = cell `i`).  One synchronous step with
boundary pair `b = 2*L + R` (`L,R in {0,1}`) is

```
F(x,b)_i = f_r(left_i, x_i, right_i),
f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1,
left_i = L if i=0 else x_{i-1},
right_i = R if i=w-1 else x_{i+1}.
```

Initial state sets are declared per experiment (usually all `2^w` states or
the zero block).  This is the same local-rule convention as `seed.py` and
`experiments/transducer/`.

### Environment E

E is a finite-state nondeterministic boundary generator `(Q, Q0, T_E)`,
where `T_E(x,q)` is a nonempty tuple of allowed pairs `(b,q_next)` and the
coupled step is

```
(x_t, q_t) --(b_t, q_next)--> ( F(x_t,b_t), q_next ).
```

Declared environment families implemented in `systems.py`:

| name | description |
|---|---|
| `free` | all four boundary pairs allowed independently at each step |
| `fixed0`..`fixed3` | one constant boundary pair |
| `alphabet...` | a restricted time-independent boundary alphabet (e.g. `{0,3}` or `{0,1}`) |
| `pattern...` | time-dependent deterministic boundary stream |
| `swap`, `copy` | stateless endpoint feedback: boundary input is a function of current endpoints |
| `parity`, `xorend` | stateless parity/xor-endpoint feedback to both boundary inputs |
| `delay_swap`, `delay_copy` | one-step delayed endpoint feedback; `Q` stores previous endpoint pair |
| `ring1`, `ring2` | periodic embedding of the block with 1 or 2 exterior cells, homogeneous or declared heterogeneous exterior rules |
| `ring1_all`, `ring2_all` | same, with all exterior initial configurations in `Q0` |

`make_ring_environment` matches direct full-ring simulation exactly; checked
for 40 trajectories over rules/splits (16+16+8) in
`test_block_step_and_ring_embedding_exact` and
`results.json["quotient_experiments"]["ring_embedding_verification"]`.

### Contextual memory/quotient definitions

Two exact finite-horizon quotients are computed.

1. **Open-stream quotient** (`open_stream_quotient`): E is a time-indexed
   allowed boundary alphabet with no state-dependent coupling.  The residual
   signature of state `x` at layer `t` is the emitted output plus a tuple
   indexed by the allowed boundary symbol at each remaining layer of
   successor signatures.  Equivalence means: for every allowed continuation
   stream, the emitted output trace (and optional terminal output) is equal.
   This is the finite-horizon Mealy/Moore quotient for the declared stream
   environment.  The default output is the endpoint pair after each update;
   terminal state output is optional.
2. **Coupled trace-set quotient** (`coupled_trace_quotient`): for coupled
   finite-state E, a coupled state `(x,q)` has residual signature = current
   observation together with the frozenset of successor signatures over all
   allowed `(b,q_next)`.  This is trace-set equivalence for the coupled
   interface.  Environment state `q` is counted in the coupled state; this is
   stated explicitly in the result and is not a region-only cost when `q`
   varies (`ring1_all`).

**Allowed replacement and equivalence criterion.**  For the quotient
definitions the replacement is the contextual quotient of R (or of R×E for
the coupled definition); the quotient is exact pointwise for the declared
horizon and declared observable output.  Persistent state cost is
`ceil(log2(max_t class_count_t))` with free clock and layer-specific
transitions.  The full state baseline retains all `w` bits.

**Cost units kept separate:**
- persistent bits: `ceil(log2(max layer class count))`;
- quotient transition table entries/bits (one entry per class × allowed
  symbol; bits = successor-class bits + emitted-output bits);
- environment/interface tables (full transition records `(b,q_next)` and
  initial-state labels) and preprocessing operations (states/trajectories/
  subsets evaluated), reported separately;
- online runtime (table lookups per step / sensor bits read / cell evals),
  reported separately;
- sensing: grouped sensor locations (whole trace charged once); individual
  `(cell,time)` bits are a separate baseline;
- control: worst-case sum of `popcount(u_t)` along a path (single-cell
  additive flips); policy table bits and DP/preprocessing states are separate.

**Sanity limits (tested):**
- an environment that observes nothing gives 1 class and 0 persistent bits
  (`empty_gives_zero_bits == true`);
- an environment observing the full initial state distinguishes all `2^w`
  states and gives `w` bits (`full_observation_gives_w_bits == true`);
- the free-stream quotient recovers the ordinary minimal finite-horizon
  transducer quotient of the declared endpoint-output task; it reproduces
  the lane-6 benchmark class counts exactly (`[1,2,1]`, `[1,2,3]`,
  `[1,1,1]`, `[1,2,8]`, `[1,2,1]` cases in
  `test_open_quotient_matches_lane6_benchmark_and_suffixes`);
- monotonicity: restricting allowed streams or observations cannot increase
  the number of residual classes; checked in the finite examples and in
  `contextual_rank_monotonicity_examples` (16/16 linear checks monotone).

## 2. Files, reproduction, resource log

Files in `experiments/contextual_control/`:

- `systems.py` — block transition, named environments (free/fixed/alphabet/
  pattern/feedback/delay-feedback/ring), coupled trajectory enumeration,
  ring-embedding verification, exact interface table metrics.
- `quotient.py` — open-stream residual quotient, coupled trace-set quotient,
  explicit classes/transitions, distinguishing suffixes, separated metrics.
- `sensing.py` — exact exhaustive grouped sensor search (`identify` and
  `target` tasks), individual-observation baseline, greedy baselines,
  explicit trace tables, separated metrics.
- `control.py` — exact minimax feedback DP, exhaustive open-loop search,
  explicit policy construction/verification, greedy myopic feedback baseline,
  actuator-location tables, policy/interface/runtime metrics.
- `linear_context.py` — GF(2) contextual rank `r(T|U,W)`, explicit minimal
  linear replacement construction, bounded brute-force minimal-rank check,
  monotonicity examples.
- `baselines.py` — static one-step party cut profiles, tripartite `g` when
  defined, fixed-boundary linear observability/reachability ranks.
- `run_experiments.py` — reproducible full run writing `results.json`.
- `results.json` — generated machine-readable summary (306192 bytes).
- `notes.md`, `claims.tsv` — this note and lane claim ledger.

Commands run from repository root:

```bash
python3 -m pytest -q tests/test_contextual_control.py
# 16 passed in ~0.1 s

python3 -m experiments.contextual_control.run_experiments \
    --json experiments/contextual_control/results.json
# full ~4.5 s, writes 306192 bytes

python3 -m experiments.contextual_control.run_experiments --quick
# witnesses + discovery scans only, ~1.4 s

python3 -m experiments.contextual_control.run_experiments --json /tmp/cc.json
sha256sum experiments/contextual_control/results.json
# 1bb96fba51591f3b899fdf73ec557036cbceeb21cffe2a3bd67fdb50759db653
```

No external dependencies; Python 3.12 standard library; deterministic
enumeration (no random seed is used).  The full run is CPU-only and its JSON
is deterministic (re-running produces the same hash).

## 3. Contextual memory/state classes as E varies

### 3.1 Open-stream quotient witnesses

Rule 90, `w=3, T=2`, zero initial block, endpoint pair emitted after each
update and full terminal state observed (`final_state=True`):

| E | allowed stream | class counts layers 0..2 | persistent bits | quotient transition bits | interface table bits | preprocessing states | full-state baseline bits |
|---|---|---:|---:|---:|---:|---:|---:|
| free | all 4 symbols | `[1,2,8]` | **3** | 60 | 19 | 13 | 3 |
| alphabet03 | `{0,3}` | `[1,1,2]` | **1** | 12 | 11 | 5 | 3 |
| fixed0 | `{0}` | `[1,1,1]` | **0** | 4 | 7 | 3 | 3 |

The region and its static cut profile are unchanged; the restriction of the
allowed boundary stream alone reduces persistent contextual state from `w=3`
to 1 bit to 0 bits, while quotient table storage and interface table storage
change separately.  Uncontextual (free) quotient is `[1,2,8]`, 3 bits.

Rule 110, `w=2, T=2`, zero block, endpoint outputs only (no terminal state):

| E | class counts | persistent bits | quotient transition bits | interface bits | preprocessing states |
|---|---:|---:|---:|---:|---:|
| free | `[1,2,1]` | **1** | 36 | 18 | 6 |
| fixed0 | `[1,1,1]` | **0** | 4 | 6 | 3 |

This reproduces the lane-6 `rule110,w=2,h=2,zero,False` free quotient
`[1,2,1]` and shows fixed-boundary context collapses it to zero bits.

Rule 30, `w=2, T=2`, all initial states, full terminal state, pattern
environment:

| E | class counts | persistent bits | quotient transition entries | quotient transition bits |
|---|---:|---:|---:|---:|
| free | `[4,4,4]` | 2 | 32 | 128 |
| pattern03 `[(0),(3)]` | `[3,2,2]` | 2 | 5 | 20 |
| fixed0 | `[3,3,3]` | 2 | 6 | 24 |

Persistent bits happen to stay 2 here, but exact class counts and
transition-table storage differ by a factor >6; a bit-only report would hide
the environment effect.

Each quotient result stores explicit class members and well-defined
class→symbol→(output,next class) transition tables; every pair of distinct
classes has a verified distinguishing suffix (checked by independent
simulation in `test_open_quotient_matches_lane6_benchmark_and_suffixes` and
`test_quotient_environment_dependence_sanity_and_tables`).

### 3.2 Coupled trace-set quotient (feedback/ring environments)

Rule 110, `w=2, T=2`, all initial states, observation = endpoint pair at every
layer, terminal output = full state:

| E | coupled class counts | reachable coupled counts | coupled persistent bits | env interface table bits | preprocessing transition evals |
|---|---:|---:|---:|---:|---:|
| free | `[4,4,4]` | `[4,4,4]` | 2 | 32 | 32 |
| fixed0 | `[4,3,3]` | `[4,3,3]` | 2 | 8 | 7 |
| swap | `[4,2,1]` | `[4,2,1]` | 2 | 8 | 6 |
| copy | `[4,3,2]` | `[4,3,2]` | 2 | 8 | 7 |
| ring1 (q0=0) | `[4,4,2]` | `[4,4,2]` | 2 | 25 | 8 |
| ring1_all (q0 all) | `[8,5,2]` | `[8,5,2]` | 3 | 26 | 13 |

Coupled class counts and tables are well formed for all six environments.
`ring1_all` counts environment state `q` as part of the coupled state
(reachable layer 0 has 4×2=8 states); its 3 bits are **not** a region-only
cost and are labelled accordingly.  Environment interface table bits are
reported separately from class bits and transition storage.

## 4. Contextual sensor/actuator location

### 4.1 Exact exhaustive sensor solutions

The `identify` task requires that the sets of sensor traces possible from
different initial region states `x0` under all allowed environment branches
be disjoint.  The `target` task requires every sensor trace to determine the
declared terminal target value.  Exact minimum grouped sensors is computed by
exhaustive subset enumeration over all `2^w` cell subsets (all subsets checked
before greedy baselines).  Individual spacetime observations are counted per
bit.

| witness region/task | E | exact grouped min | optimal sets | individual min | greedy traces/pairs/entropy | trace table entries | trace table bits | env interface bits |
|---|---|---:|---|---:|---|---:|---:|---:|
| rule 5, w=2,T=2 identify | fixed1 | **1** | `{0}` | 2 | 1 / 1 / 1 (all `{0}`) | 8 | 20 | 8 |
| rule 5, w=2,T=2 identify | fixed2 | **1** | `{1}` | 2 | 1 / 1 / 1 (all `{1}`) | 8 | 20 | 8 |
| rule 6, w=3,T=2 identify | fixed0 | **2** | `{0,2}` | 3 | 2 / 2 / 2 (all `{0,2}`) | 8 | 72 | 16 |
| rule 6, w=3,T=2 identify | parity feedback | **2** | `{1,2}` | 3 | 2 / 2 / 2 (all `{1,2}`) | 8 | 72 | 16 |
| rule 60, w=2,T=2 identify | free | **1** | `{1}` | 2 | 1 / 1 / **2 (entropy)** | 8 | 40 | 32 |
| rule 2, w=3,T=3 identify | delay_copy | **2** | `{0,1}` | 3 | 2 / 2 / 2 | (not stored) | — | 130 |
| rule 2, w=3,T=3 identify | delay_swap | **2** | `{1,2}` | 3 | 2 / 2 / 2 | (not stored) | — | 130 |

Explicit trace tables for the optimal masks are in `results.json`; e.g. for
rule 6 fixed0 mask `{0,2}` there are 8 traces, each consistent with exactly
one `x0`, and for rule 60 free mask `{1}` there are 8 traces, each consistent
with one `x0` (64 trajectories = 8 states × 8 boundary streams).  For the
rule 6 witness, grouped sensors cost 2 while individual observations require
3 (counting bound: `2^2=4 < 8` states), so the grouped trace unit genuinely
differs from the individual baseline.  Trace decision table bits (72 for
rule 6, 40 for rule 60) and environment interface bits are separate from the
sensor count and runtime sensor reads (2 and 1 bits/step respectively).

### 4.2 Greedy baselines and held-out scans

Exact exhaustive enumeration is used for all claims; greedy baselines use
three cheap scores:
- `traces`: maximize number of distinct sensor traces;
- `pairs`: minimize ambiguous state/target pairs;
- `entropy`: maximize Shannon entropy of the trace distribution.

**Explicit greedy failure (proved by exact witness):**
Rule 60, `w=2, T=2`, free environment, `identify` task: exact minimum is
**1** sensor, uniquely `{1}`; `traces` and `pairs` greedy find `{1}` (cost 1),
but `entropy` greedy picks `{0}` first and then `{0,1}` (cost **2**, valid but
strictly suboptimal).  Rule 240 is the transpose/reflection analogue with the
same failure.  This refutes any claim that entropy greedy is universally
optimal for contextual grouped sensing, even for linear CA rules.

**Finite scans (exact, discovery/held-out split):**

| scan | rules/size | count with E-dependent optimal sets / persistence | greedy failures |
|---|---|---:|---:|
| quotient discovery | even rules, w=2,T=2 | 116 / 128 rules have different max class across free/fixed0/fixed3/alphabet03 | — |
| quotient held-out rules | odd rules, w=2,T=2 | 116 / 128 | — |
| quotient held-out size | odd rules, w=3,T=2 | 118 / 128 | — |
| sensor discovery | even rules, w=2,T=2, 10 envs | 105 / 128 rules; 124 unique same-cost different optimal sets | 2 (rules 60, 240 free entropy) |
| sensor held-out rules | odd rules, w=2,T=2, 10 envs | 117 / 128; 248 unique same-cost different sets | 2 (rules 15, 195 free entropy) |
| sensor held-out size | odd rules, w=3,T=2, 9 deterministic envs | 113 / 128; 91 unique same-cost different sets | 120 across 23 rules (traces/pairs/entropy, e.g. rule 13 parity exact2 vs greedy3) |
| control discovery | even rules, w=2,T=2, 7 envs | 836 feedback-cost change pairs over 121 rules; 1652 open-loop changes; 1585 gap changes | 281 greedy-policy failures over 101 rules |
| control held-out rules | odd rules, w=2,T=2, 7 envs | 1097 feedback-cost change pairs over 118 rules; 1640 open-loop changes | 114 greedy failures over 59 rules |
| control held-out size | odd rules, w=3,T=2, 6 envs | 651 feedback-cost change pairs over 106 rules; 656 open-loop changes | not evaluated |

Discovery/held-out split is rule-index parity and a larger block width; it is
a declared deterministic split, not an independent sample.  No exponent or
universal rate is inferred from these finite scans.

## 5. Closed-loop control and feedback cost as E varies

Control model: controller observes selected region cells at `t=0..T`; after
observing `x_t` it chooses additive mask `u_t` supported on the declared
actuator mask, and the coupled step is `x_{t+1}=F(x_t,b_t) XOR u_t`.  Sensor
observations do not include boundary input `b_t` unless determined by the
observed history.  Cost is worst-case sum of `popcount(u_t)` over all initial
coupled states and all environment branches.  Feedback is exact minimax DP
over beliefs of coupled states; open-loop is exhaustive sequence search over
all masks supported on the actuator set.  Every reported feedback policy is
reconstructed as an explicit observation-branch tree and verified by
exhaustive simulation over every environment branch (`verify_policy`).

### 5.1 Feedback cost changes with E

Rule 2, `w=2, T=2`, all initial states, target cell 0 = 1 at deadline,
full sensors (`mask=3`) and full actuators (`mask=3`):

| E | feedback min | open-loop min | greedy myopic feedback | policy decision nodes | policy table bits | env interface bits | DP states | verified |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| fixed0 | **1** | 1 (`[0,1]`) | **2 (suboptimal)** | 8 | 32 | 8 | 12 | true |
| free | **2** | 2 (`[1,1]`) | impossible (greedy None) | 10 | 50 | 32 | 12 | true |

Why: under fixed boundary the last-step update is known after observing the
state, so one repair flip suffices; under free boundary the last-step boundary
pair is an unobserved environment choice made at the deadline update, so one
intervention cannot set target cell 0 robustly; the optimal free policy spends
two flips to prepare/repair.  With sensor restricted to cell 0, the same 1 vs
2 change remains (`rule2_w2_T2_sensor_cell0`).  Held-out size check rule 2,
`w=3, T=2` reproduces 1 vs 2 with verified policies (policy table bits 96 vs
159, interface bits 16 vs 64).  The greedy myopic policy is strictly
suboptimal on fixed0 (cost 2 vs exact 1).

Rule 14, `w=2, T=2`, target cell 0 = 1, full sensors/actuators (feedback vs
open-loop gap changes with E):

| E | feedback min | open-loop min | gap | verified policy | open-loop sequence |
|---|---:|---:|---:|---|---|
| fixed0 | 1 | 1 | 0 | true | `[2,0]` |
| swap (stateless endpoint feedback) | 1 | 2 | 1 | true | `[2,1]` |
| ring1 (exterior zero) | 1 | **impossible** | feedback strictly necessary | true | None |
| free | **impossible** | impossible | no policy at any cost | — | None |

Rule 60 (GF(2)-linear), `w=2, T=2`, target cell 0 = 1, full sensors:
fixed0 feedback 1, open-loop impossible; swap feedback 1, open-loop 1;
free feedback impossible, open-loop impossible.  Thus both the optimal
feedback cost and whether feedback is necessary/admissible change with E.
Policy trees for all feasible feedback cases are stored explicitly in
`results.json` and verified; e.g. rule 14 ring1 has 8 decision nodes, 32
policy table bits, 25 env interface bits, 20 DP states.

### 5.2 Optimal actuator location changes with E

(i) **Open-loop placement** — rule 14, `w=2, T=2`, target cell 0 = 1,
installed actuator location subsets solved exhaustively:

| E | location 0 | location 1 | exact minimum installed locations | optimal location |
|---|---|---|---|---:|
| fixed0 | impossible | 1 (`[2,0]`) | 1 | **{1}** |
| fixed3 | 1 (`[0,1]`) | impossible | 1 | **{0}** |

Same region, same task, same cost 1, unique optimal actuator location changes
with the fixed boundary.  Open-loop sequences were independently simulated.

(ii) **Feedback placement with restricted sensor `{0}`** — rule 94,
`w=2, T=2`, target cell 0 = 1, sensor mask `1`, exact single-location table:

| E | location 0 | location 1 | optimal location | policy bits | env interface bits | verified |
|---|---|---|---:|---:|---:|---|
| fixed2 | 1 | impossible | **{0}** | 20 | 8 | true |
| ring1 | impossible | 1 | **{1}** | 16 | 25 | true |

Again cost 1 at both environments; the unique optimal actuator location
reverses between fixed-boundary and periodic-ring contexts.  Exhaustive
installed-location set search confirms minimum location count 1 for both.

## 6. Linear contextual rank, minimal replacement, and reversals

For a finite linear map `T` over GF(2), allowed input subspace `U` (basis
rows), and observed output quotient `W` (covector rows), define

```
r(T | U, W) = rank(W T|_U).
```

**Proved (finite-horizon linear context, arbitrary linear replacement):**
`r(T|U,W)` is the minimum rank of any linear map `S` on the same space with
`W S|_U = W T|_U`.
- *Lower bound:* `W S|_U` factors through `S|_U`, so
  `rank(W S|_U) <= rank(S|_U) <= rank(S)`.
- *Upper bound / construction* (`construct_minimal_replacement`): choose a
  linear section `s: Im(W) -> GF(2)^n` with `W s(y)=y`, set
  `S(u)=s(W T u)` on a basis of `U`, extend by zero on a complement of `U`.
  Then `W S|_U=W T|_U` and `rank(S)=rank(W T|_U)`.
- This statement is for **arbitrary linear replacements**; it does not claim
  minimality among quotients of `T` or among nonlinear/local/tensor
  preimages.  Brute-force minimum over all linear maps matches the formula
  exhaustively for `n=2` (all 16 `T`, coordinate subspaces) in
  `test_linear_minimal_replacement_exhaustive_n2`, and for the `n=3` reversal
  witness (`bruteforce_matches_formula: true`).
- Monotonicity: `U1 <= U2` and `W1 <= W2` (E1 exposes no more) implies
  `r(T|U1,W1) <= r(T|U2,W2)`; checked on 16 exact CA linear examples.

**Reversal with identical cut profiles (linear, n=3):** rules 170 and 240
have identical exact party cut profiles (rank 4, flat normalized squared
singular value 1/4 repeated 4 on each single-cell party cut) and identical
`g=0, e=(1,1,1)`.  For `U=span(e0,e1)` (cell 2 fixed zero):
- E0 observes output cells `{0,2}`: `r(rule170)=2`, `r(rule240)=1`.
- E1 observes output cells `{1,2}`: `r(rule170)=1`, `r(rule240)=2`.

The restricted output maps explain this directly: rule 170 is the left shift
`y=(x1,x2,x0)` and rule 240 the right shift `y=(x2,x0,x1)`; on
`x=(a,b,0)`, observing `(y0,y2)` gives `(b,a)` vs `(0,b)`, while observing
`(y1,y2)` gives `(0,a)` vs `(a,b)`.  **Strongest objection:** rules 170/240
are mirror shifts; the reversal is driven by labeled orientation relative to
the observation restriction.  We report it as an exact linear contextual
rank reversal, not as a multipartite-separation surprise.

**Nonlinear CA reversal with identical exact cut profiles (stronger):**
rules 1 and 127 on the 3-cell ring have identical exact one-step party cut
profiles (flattening rank 3 on every single-cell party cut, non-flat; `g` is
undefined for nonlinear rules).  Both are nonlinear in the CA convention,
non-bijective, and have equal one-step ring image size 2 — conventional
affineness/bijectivity/image-size do not separate them.  For `w=3, T=2`, all
initial states, endpoint outputs only:

| E | rule 1 class counts / bits | rule 127 class counts / bits |
|---|---|---:|
| fixed0 | `[4,4,1]` / **2** | `[1,1,1]` / **0** |
| fixed3 | `[1,1,1]` / **0** | `[4,4,1]` / **2** |
| free (uncontextual) | `[4,4,1]` / 2 | `[4,4,1]` / 2 |

Strict ordering reversal between E=fixed0 and E=fixed3: rule 1 has higher
contextual persistent bits under fixed0, lower under fixed3; the uncontextual
free quotient is identical (2 bits) for both rules.  This is a finite exact
CA-rule witness, not an infinite/asymptotic separation; other conventional
invariants beyond affineness/bijectivity/image size were not exhaustively
ruled out.

## 7. Comparison with full-state, uncontextual, observability/reachability
and cut/g baselines

- **Full state** (`w` persistent bits) is always a valid upper bound but is
  not tight: rule 90 `w=3` fixed0 has 0 contextual bits vs 3 full-state bits;
  rule 110 `w=2` fixed0 0 vs 2; rule 2 control fixed0 policy 32 bits vs full
  state controller baseline 8 entries × 4 bits = 32 bits, and the free policy
  is 50 bits (full state is reported separately in every metrics block).
- **Uncontextual quotient** is the free-environment quotient; it cannot see E.
  It equals the contextual quotient for free E, but is strictly larger than
  fixed/restricted/pattern contexts (rule 90 3 vs 1 vs 0 bits; rule 110 1 vs
  0; rule 1/127 free 2 vs fixed0/fixed3 2 vs 0).  Thus uncontextual
  minimization overestimates contextual memory and cannot predict the rule
  1/127 reversal.
- **Observability/reachability rank baseline:** for GF(2)-linear rules the
  fixed-boundary block linear part has observability/reachability rank
  computed in `baselines.py`.  For rule 60 `w=2,T=2` both ranks are 2 (full
  state rank); it does not determine the contextual feedback cost changes
  across fixed0/swap/free.  For rule 90 `w=3,T=2` fixed-boundary ranks are 3,
  while the contextual quotient under fixed0 with zero initial block has 0
  bits because the task and reachable initial set restrict behavior.  For
  nonlinear rules observability rank is marked not applicable.
- **Static cut profile and g** depend only on the region, not on E.  They are
  identical across the environments in every E-variation witness (rule 90
  fixed/free, rule 2 control, rule 6 sensors).  Rules 1/127 have identical
  exact cut profiles and identical free quotient yet reverse under E; rules
  170/240 have identical cuts and `g` yet reverse contextual rank under E.
  Conversely, rule 6 sensor witness is nonlinear so `g` is undefined; static
  party cut profiles are rank 4 non-flat, identical across fixed/ring/parity
  contexts but optimal sensor location differs.
- **Individual-cost baseline:** grouped sensor solutions beat individual
  observations in all witnesses where reported (rule 5/60 1 vs 2; rule 6/2
  w3 2 vs 3).  Individual observations are never cheaper than grouped in these
  scans, consistent with lane-7 counting results.
- **Greedy sensor placement** is not reliable (explicit rule 60/240 free
  failure; held-out failure counts in §4.2).  **Greedy myopic feedback** is
  also not reliable (rule 2 fixed0 exact 1 vs greedy 2; 281/896 discovery rule-environment cases suboptimal (114/896 held-out odd)).  Exact finite enumeration/DP is used for every
  claimed optimum; greedy is reported only as an inexpensive baseline.

## 8. Negative results, scope limits, and open risks

- **Linear rank is exact only for arbitrary linear replacements.**  The
  lower-bound/construction proof does not cover quantized/Boolean/nonlinear
  local preimages or tensor-network restrictions; no bridge from
  `r(T|U,W)` to nonlinear `C(R|E)` is claimed.
- **Linear reversal witness is mirror-shift driven.**  Rules 170/240 reverse
  only because the declared observation restriction breaks left/right
  symmetry; this is a valid exact contextual rank reversal but is the weakest
  interpretation of "two regions with identical cut profiles".  The nonlinear
  rule 1/127 pair is stronger (same cut profiles, nonlinearity,
  non-bijectivity, ring image size) but is still a finite `w=3,T=2`
  endpoint-output witness, and other conventional invariants could still
  separate the pair.
- **Coupled quotient counts environment state when q varies.**  For
  `ring1_all`, reachable coupled counts and class counts include the exterior
  configuration; its 3 bits are not a region-only replacement cost.  The
  open-stream quotient is the clean region-only contextual memory definition
  and is the one used for the monotonicity/zero/full sanity checks.
- **No asymptotic or held-out generalization claim.**  All scans are finite
  exact enumerations (`w<=3`, `T<=3`).  The discovery/held-out split is
  deterministic rule parity + size, not an independent statistical sample;
  those scans show environment dependence is not a single-rule artifact but
  do not establish scaling exponents.
- **Cost-model sensitivity.**  Interventions are single-cell additive XOR
  flips applied after the update; boundary inputs are unobserved at the action
  step unless determined by the observed history; cost is worst-case along a
  path.  Banked actuators, extra boundary observations, expected rather than
  worst-case cost, longer horizons, or a different sensor charging convention
  would change the numeric comparisons.  Policy/interface/preprocessing/runtime
  bit counts are one stated encoding convention, reported separately from the
  operational cost units and never silently added to them.
- **Cut/g baseline scope.**  Static cut profiles are computed on the closed
  n-cell ring one-step map; `g` is defined only for GF(2)-linear/stabilizer
  graph states and is explicitly `None` for nonlinear rules.  No tensor rank
  or restriction-price bound is asserted from these baselines.
- **Greedy negative result is finite.**  The explicit rule 60/240 entropy
  failure refutes universal greedy optimality; it does not characterize every
  possible greedy or warm-started heuristic.  Many held-out w=3 sensor/greedy
  failures occur under deterministic environments, confirming the failure is
  not only a free-environment artifact.
