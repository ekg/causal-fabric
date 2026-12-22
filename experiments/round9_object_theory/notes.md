# Round-9 object-theory lane — definitions and identifiability limits

Lane owner: `round9-object-theory`. Owned files: `experiments/round9_object_theory/`
and `tests/test_round9_object_theory.py`. All evidence below is exact integer /
Boolean / finite-table arithmetic; there are no floating-point or tolerance
steps anywhere.

Status labels follow the Round-9 standard: **proved** (explicit argument here and
exact finite checks in `data/results.json`), **refuted** (explicit finite
counterexample to a stated naive claim), **conjectural** (clearly marked
speculation with no asymptotic claim). Bounded scans are never reported as
asymptotic theorems.

## 1. Declared model and conventions

- Local rule: ECA `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring of `N` cells (`ring_step`): positions mod `N`, initial rows all `2**N`.
- Moving frame: `frame = (a, width, speed)` selects at time `t`
  `R_t = { (a + speed*t + i) mod N : i = 0..width-1 }`.
  `a` is the position at `t = 0` of local coordinate 0 (leftmost core cell).
- Open-boundary moving-frame boundary transducer `T(rule, width, speed)`:
  - states: the `width` bits of the row on `R_t` (state int bit `i` = cell
    `a + speed*t + i`; declared initial-state set = all `2**width` states);
  - input ports: the old-frame relative positions outside the core needed by
    the radius-1 rule to compute `x_{t+1}` on `R_{t+1}`, namely
    `ext = [p in range(speed-1, width+speed+1) if p < 0 or p >= width]`
    ordered ascending, named `ext_p`. `len(ext) = 2` for `speed = 0` and
    `abs(speed)+1` otherwise (so `speed in {-1,0,1}` always has 2 input bits);
  - output readout (state-only, Moore-style): the core edge pair — one 1-bit
    port `edge` for `width = 1`, or two ports `edge_L, edge_R` =
    leftmost/rightmost core bits for `width >= 2`;
  - transition: apply the ECA rule to every position of `R_{t+1}`, using the
    state for positions inside `R_t` and the input ports for positions outside.
  - The transducer is time-homogeneous in frame coordinates (autonomous,
    `clock_bits = 0`). Construction does not depend on `a`; translation of the
    whole system is a coordinate gauge (checked jointly with the observation
    task in `translation_gauge_check`).

Transducer library (`transducers.py`): finite deterministic Mealy machines
`delta[q][u]`, `lam[q][u]` (output emitted on the transition consuming `u`),
declared ordered initial-state tuple, input/output port names whose symbol bit
`i` is port `i`. For our state-only readouts `lam(q,u) = o(q)` is independent
of `u`; output at step `t` is therefore the current readout of `q_t`.

Minimization: `~_h` is finite-horizon behavioral equivalence
(`q ~_0 q'` always; `q ~_h q'` iff `lam(q,u)=lam(q',u)` and successors satisfy
`~_{h-1}` for all `u`). `~_inf` is the stable refinement; the eventual quotient
is the minimal causal realization (unique up to isomorphism).

## 2. Definitions and exact decision procedures

### D1 — moving / persistent computational object

A *computational object* is a declared frame `(a,width,speed)`, declared
background/environment (here: a declared background input word, default all-zero
`b = 0`), and its moving-frame boundary transducer `T`. A *persistent mode*
under background `b` is a nonempty set of eventual quotient classes that is
periodic under `delta(.,b)`; it is *nontrivial* if at least one periodic class
has readout different from the declared null readout `0`. Exact procedure:
`eventual_partition -> quotient_machine -> periodic_classes -> persistent_report`.

### D2 — minimal-economy criterion and declared comparison unit

For a minimized realization with `q` behavioral classes, `n_in` input bits and
`n_out` output bits, the declared economy profile is the exact integer tuple

```
E = (q, state_bits, clock_bits, input_bits_per_step, output_bits_per_step,
     transition_entries, program_bits)
state_bits = ceil(log2 q)
transition_entries = q * 2**n_in
program_bits = transition_entries * state_bits
               + (q if output_is_state_only else transition_entries) * n_out
```

The last term is the declared transition-table encoding (state-indexed target
state indices plus output table, stored per state for state-only readouts and
per table entry otherwise). `clock_bits` is charged only for phase-indexed
layered realizations (`ceil(log2 h)` when `h > 1`). **No scalar total is
collapsed from the tuple.** Comparison is componentwise dominance
(`compare_profiles`); a candidate is *minimal-economy* in a declared candidate
family iff no member strictly dominates its profile componentwise
(`pareto_minimal_indices`). Cross-region comparisons are only made on a
**common declared task**: the same observation stream on the same declared
microscopic ensemble. The task used in the economy experiment is the ring
observation worldline `obs_positions_by_t = [(0,), (1,), (2,)]` for
`rule=184, N=6, horizon=3`, all `2**6` ring rows; admissible frames must
contain the observed site at every time, and every admissible frame and the
full microscopic row model realize the identical set of 8 output streams
(checked in `induced_task_layers` / `microscopic_task_layers`).

### D3 — sensors, actuators, memory, environmental dependencies

Let `T` be a boundary transducer with declared initial set `S` (default all
states) and port-decomposed alphabets.

- **Sensor channel** `p`: exact decision over *all finite input words* by BFS
  in the state-pair product `Q x Q`: exists `q in S`, inputs `u, u'` differing
  only at port `p`, and finite continuation `w` with different output traces
  from `(q, u w)` and `(q, u' w)`. Output is `{port: {is_sensor, witness}}`
  with `differ_step = 0` for immediate and `>= 1` for delayed sensing.
  Procedure: `sensor_channels`.
- **Actuator / state-controlled output port** `p`: exists `q, q' in S` and `u`
  with different output bit `p` (`depends_on_state`). Ports depending on the
  input but never on the state are `feedthrough`; ports depending on neither
  are `constant`. Exact classification + witnesses: `actuator_channels`.
- **Memory beyond immediate I/O**: let `io_sig(q) = (lam(q,u))_{u in U}` be the
  one-step input->output signature (for state-only readout this is the current
  output word). The `~_1` partition is equality of `io_sig`; the object has
  memory beyond immediate I/O iff the eventual partition strictly refines
  `~_1` (equivalently `q_eventual > q_io_signature_classes`), with a shortest
  finite distinguishing continuation witness. Reports
  `q_io_signature_classes`, `q_eventual`, `state_bits_eventual`,
  `state_bits_io`, `excess_memory_bits = ceil(log2 q_inf) - ceil(log2 q_io)`,
  and finite-horizon `q_h` sequence. Procedure: `memory_report`.
- **Environmental dependency of a declared persistent mode** `A` under
  background input `b` (quotient machine `Tq`): test (i) invariance
  `delta(A,b) subset A`; (ii) for every single input port `p`, whether
  `u = b xor 2**p` pushes some class in `A` out of `A`; (iii) the minimum
  Hamming weight `d(u xor b)` of any boundary perturbation that pushes some
  class in `A` out of `A`, with witness `(class, u, next_class, changed_ports)`.
  Procedure: `environment_dependency_report`. The accepting set `A` is always
  declared explicitly (for the rule-184 tracker experiments it is the quotient
  class of the declared particle-state representative).

### D4 — natural subsystem boundary criterion

Declared open-line microscopic model: `N` cells, zero padding, all `2**N`
initial rows, horizon `h`. A partition is a cut set `cuts subset {0..N-2}`
(cut `c` separates cell `c` and `c+1`). Each block `[a,b]` gets the induced
partial boundary transducer from actual microscopic trajectories (state = block
bits; readout = block edge pair, one port for width 1, two for width >= 2;
input ports = unpinned adjacent neighbor bits, fixed zero padding is a constant
not an interface channel), minimized in the phase-indexed layered replacement
class (backward residual refinement, partial domain equality, q_max = max
per-layer class count). Declared combined boundary-transducer/interface cost:

```
combined_state_interface_bits(P) = sum_blocks state_bits(block) + 2 * n_cuts(P)
```

(2 declared boundary-channel bits per internal cut; global phase clock
`ceil(log2 h)` counted once for the whole region and reported separately;
full cost tuple including `sum_transition_entries` and `sum_program_bits` is
reported). Two search problems are reported separately: (a) full partition
family including the undivided region (`minimize_partition`), and (b) genuine
boundary family with `n_cuts >= 1` (`minimize_boundary`). Repeated minimization
(`stabilize`, `stabilize_boundary`) toggles single cuts, accepts only strictly
lower combined cost, breaks equal-cost ties lexicographically, and terminates
because the integer objective strictly decreases.

### D5 — identifiability / gauge

Behavioral equivalence of transducers is exact finite-horizon equality of
response trees (`behavioral_equivalent`, mode `set` = unindexed set of response
trees from declared initial states; mode `indexed` = ordered tuple). Gauge
freedom consists of state relabeling and inert state expansion
(`gauge_expansion`). Minimal behavioral profiles are invariant under gauge;
raw state counts, internal state graphs and all non-behavioral structural
predicates are not.

## 3. Theorems, propositions and proofs

**P1 (minimal-profile gauge invariance; proved).** If two finite Mealy machines
have the same input/output port sets and equal response sets from their declared
initial states over a sufficiently long horizon (a bound is
`n1 + n2 + 1` for finite Mealy machines), then their eventual partitions are
in bijection up to isomorphism (standard Myhill-Nerode argument: `~_inf` is the
intersection of finite-horizon equivalences; refinement stabilizes in finitely
many steps), hence their minimal quotients are isomorphic and all components of
`E` computed from the quotient are equal. The raw state counts need not be
equal (state splitting/merging by equivalent states). Verified exactly on the
latch/gauge-expansion/relabel witnesses (`data/results.json`
`identifiability.gauge`).

**P2 (sensor decision is exact and decidable on the finite product; proved).**
A port `p` is a sensor iff there is a reachable mismatch in the pair graph whose
vertices are pairs `(a,b)` with initial edges `(delta(q,u), delta(q,u'))` for
`q in S`, `u xor u' = 2**p`; a pair is accepting iff some common input `v` has
`lam(a,v) != lam(b,v)`. Any distinguishing finite word yields such a path, and
any path yields a word; the graph has at most `|Q|^2` vertices, so the BFS is
exact and terminating. Implemented in `sensor_channels`.

**P3 (memory-beyond-I/O test; proved).** `q_eventual > q_io` iff there exist
`q, q'` with equal one-step signature and different eventual classes; a
distinguishing word then exists and is found by pair BFS
(`distinguishing_word`). Since refinement only splits classes, `~_inf` refines
`~_1`, so `q_eventual >= q_io` always. Implemented in `memory_report`.

**P4 (behavioral non-identifiability of agency/function; proved).** Let `B(T)`
be the response-tree set from declared initial states. Any predicate
`Phi(T) = g(B(T))` that is a function of behavior is invariant on behavioral
equivalence classes. Therefore any predicate that differs between
behaviorally equivalent transducers is not a function of behavior and cannot be
decided by any input-output experiment on the declared interface. Witness:
`feedthrough_machine` (1 state, `y = a`) and `hidden_tracker_machine` (2 states,
`state' = a`, `y = a`) have equal response sets (`behavioral_equal_set = true`),
identical extracted sensor (`a`), actuator (`y` feedthrough) and memory (none)
verdicts, while their raw reachable state counts are 1 vs 2 and the structural
property "the raw internal variable tracks the input" differs (false vs true).
"Function" or "agency" can only be a declared behavioral predicate on a
declared interface/initial set/task; structural attributions are gauge
dependent. (Not a claim that behavioral predicates are uninteresting — only
that no experiment on the declared boundary can single out a gauge class.)

**P5 (natural-boundary collapse; proved conditional + exact finite)**.
Suppose for every partition `P` the minimal state-bit count of the undivided
region satisfies `state_bits(union) <= sum_blocks state_bits(block)`. Then for
every genuine boundary `P` (`n_cuts >= 1`):
`combined(union) = state_bits(union) <= sum state_bits(block) < sum state_bits(block) + 2*n_cuts = combined(P)`,
so the undivided region strictly minimizes the declared additive combined cost
and no nontrivial boundary is selected. A product-simulation argument gives
the hypothesis when each block's residual state plus the interface sequence
suffices to simulate the union (each block transition uses only block state and
its external boundary inputs); we did not claim the hypothesis for all possible
block readout conventions. For the declared open-line N=5, h=3 scan over all
256 rules and 16 contiguous partitions each (4096 partition profiles), the
hypothesis held in 256/256 rules and there were 0 rules with any nontrivial
partition strictly beating the no-boundary baseline; `sum_block_state_bits >=
single_block_state_bits` held for every one of the 4096 partition profiles.
This **refutes** the naive claim that this declared additive combined boundary
cost selects nontrivial subsystem boundaries by itself (see claims OT-09/OT-10).

**P6 (translation gauge covariance; proved finite check).** On the ring,
simultaneously shifting the frame origin `a -> a+s` and every observation site
`p_t -> p_t + s (mod N)` conjugates the induced layered realization by a state
relabeling and output-symbol bijection, so all components of `E` are invariant.
Checked exactly for rule 184, `N=6, h=3`, `width=2, speed=1`, all 5 nonzero
shifts (`moving_frame.translation_gauge_check.all_shifted_profiles_equal =
true`). Shifting the frame without shifting the observation is a different task
and is not gauge.

## 4. Exact results

### 4.1 Moving-frame transducers (rule 184)

Closed form check (`rule184_width2_closed_form_check`): for `width=2, speed=1`,
ports `(ext_2, ext_3) = (u1,u2)`, state `(s0,s1)` (`q = s0 + 2*s1`),
`next = (u1 if s1 else s0, u2 if u1 else s1)`, output readout = `q`; 16/16
state-input pairs match by construction, 0 mismatches, outputs match current
edge pair.

Eventual profiles for rule 184 (`q`; `state_bits`; input/output bits; table
entries; program bits; nontrivial persistent mode under background 0):

| width | speed | input ports | output ports | q | sb | in | out | entries | program | persistent |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -1 | ext_-2,ext_-1 | edge | 2 | 1 | 2 | 1 | 8 | 10 | false |
| 1 | 0 | ext_-1,ext_1 | edge | 2 | 1 | 2 | 1 | 8 | 10 | false |
| 1 | +1 | ext_1,ext_2 | edge | 2 | 1 | 2 | 1 | 8 | 10 | **true** |
| 2 | -1 | ext_-2,ext_-1 | edge_L,edge_R | 4 | 2 | 2 | 2 | 16 | 40 | false |
| 2 | 0 | ext_-1,ext_2 | edge_L,edge_R | 4 | 2 | 2 | 2 | 16 | 40 | false |
| 2 | +1 | ext_2,ext_3 | edge_L,edge_R | 4 | 2 | 2 | 2 | 16 | 40 | **true** |
| 3 | -1 | ext_-2,ext_-1 | edge_L,edge_R | 7 | 3 | 2 | 2 | 28 | 98 | false |
| 3 | 0 | ext_-1,ext_3 | edge_L,edge_R | 8 | 3 | 2 | 2 | 32 | 112 | false |
| 3 | +1 | ext_3,ext_4 | edge_L,edge_R | 7 | 3 | 2 | 2 | 28 | 98 | **true** |
| 4 | -1 | ext_-2,ext_-1 | edge_L,edge_R | 12 | 4 | 2 | 2 | 48 | 216 | false |
| 4 | 0 | ext_-1,ext_4 | edge_L,edge_R | 15 | 4 | 2 | 2 | 60 | 270 | false |
| 4 | +1 | ext_4,ext_5 | edge_L,edge_R | 12 | 4 | 2 | 2 | 48 | 216 | **true** |

Frame-persistence scan (`frame_persistence_summary`): rules 0..255, widths
1..3, speeds -1/0/+1 gives 2304 exact triples. Nontrivial persistent triples per
frame: width 1: 192 for each speed; width 2: 192 (-1), 216 (0), 192 (+1);
width 3: 192 (-1), 212 (0), 192 (+1). Across rules x widths: moving-only 108,
fixed-only 56, both 564, neither 40. For rule 184 width 1: speed -1 false,
speed 0 false, speed +1 true (the moving frame is necessary for persistence
under this declared criterion). This is a finite transducer-level comparison of
laboratory (speed 0), best moving (speed +1), and mismatched/worst frames
(speed -1); no asymptotic claim.

### 4.2 Minimal-economy comparison on a common task

`economy_comparison(rule=184, N=6, horizon=3, obs=[[0],[1],[2]], frames=all a,
widths 1..4, speeds -1/0/+1)`:

- 72 declared frames; 13 admissible (must contain the observed site at every
  time and have non-overlapping core+interface on the ring); 59 rejected
  (all speed -1 frames and misaligned speed 0/1 frames).
- All admissible candidates and the microscopic row model realize the same
  observation task: 8 distinct output streams across all 64 ring rows
  (`all_observable_streams_match = true`).
- Microscopic full-row model: `E = (8, 3, 2, 0, 1, 14, 56)` (`q_by_layer
  [8,4,2]`, clock 2 shared).
- Moving width-1 frame `a=0,w=1,v=1`: `E = (2, 1, 2, 2, 1, 24, 30)`
  (`q_by_layer [2,2,2]`).
- Pareto-minimal set = exactly `{microscopic_row, a=0,w=1,v=1}`. The width-1
  moving frame componentwise strictly dominates all 12 other admissible frames.
  It is **incomparable** with the microscopic row: fewer state bits (1 vs 3)
  and smaller program (30 vs 56), but it pays 2 input interface bits/step and
  more table entries (24 vs 14) because the microscopic row is closed and has
  no external interface. Hence the economy criterion yields a Pareto trade-off,
  not a single scalar winner; it isolates the moving width-1 frame as the
  unique minimal-economy genuine frame, while the undivided microscopic row
  remains minimal-economy under a state/table-heavy comparison.

### 4.3 Extraction results (sensors, actuators, memory, environment)

Rule 184 moving-frame objects (`ca_object_report`):

| object | q | sensors (all delayed, differ_step 1) | actuators | hidden memory | env min perturbation |
|---|---|---|---|---|---|
| w=1, v=+1, particle mode class of state 1 | 2 | ext_1, ext_2 | edge (state-controlled) | none (q_io=2=q_inf) | distance 1, essential `ext_1` |
| w=2, v=+1, particle mode class of state 1 ("10") | 4 | ext_2, ext_3 | edge_L, edge_R | none (q_io=4=q_inf) | distance 2 jointly (`ext_2`,`ext_3`), no single essential port |
| w=3, v=+1, particle mode class of state 1 ("100") | 7 | ext_3, ext_4 | edge_L, edge_R | **yes**, q_io=4, q_inf=7, excess 1 bit | distance 2 jointly |
| rule 204, w=1, v=0, state 1 | 2 | none | edge (state-controlled) | none | none (background preserves; no perturbation disrupts) |

Hidden-memory witness for rule 184, width 3, speed +1: states 1 (pattern `100`)
and 3 (pattern `110`) have the same current edge readout (symbol 1: left edge 1,
right edge 0) but different futures; shortest distinguishing word `[0,0]` gives
outputs `[1,1]` vs `[1,0]`. (The shortest witness found by `memory_report` is a
different pair `0` vs `2`, word `[3,0,0]`; both are in `results.json`.)

Toy machines (`toy_extraction_report`):

- `feedthrough` (1 state, `y=a`): sensor `a` immediate; actuator `y` is
  feedthrough; no memory beyond I/O.
- `hidden_tracker` (2 states, `state'=a`, `y=a`): identical verdicts (sensor
  `a`, feedthrough `y`, no memory); raw states 2 vs 1.
- `latch_accumulator` (2 states, `y=s`, `s'=s OR a`): sensor `a` delayed
  (`differ_step=1`), actuator `y` state-controlled, no hidden memory.
- `delay2_memory` (4 states `(v,h)`, `y=v`, `(v',h')=(h,a)`): sensor `a` delayed
  (`differ_step=2`), actuator `y` state-controlled, hidden memory yes
  (`q_io=2`, `q_inf=4`, excess 1 bit, witness word `[0,0]`).
- `geometric_delay(3)` (8-state 3-bit shift register, readout oldest bit):
  `q_inf=8`, `q_io=2`, state bits 3 vs 1, excess 2 bits.

### 4.4 Natural subsystem boundaries (N=5, horizon=3, all 256 rules)

Exact scan over 256 rules x 16 contiguous partitions (4096 partition profiles),
`data/results.json natural_boundaries`:

- **Collapse of the additive objective**: 256/256 rules have the undivided
  region optimal; 0 rules have any nontrivial partition with strictly lower
  combined cost than the no-boundary baseline; 0 rules have a nontrivial
  partition with `sum_block_state_bits < single_block_state_bits`; 0 rules have
  a multi-cut partition strictly beating the best single cut. (`P5`.)
- **Genuine boundary family** (nonempty cuts): best single-cut position is cut
  0 (lexicographically first minimizer) for 249 rules and cut 3 for 7 rules
  (rules 3, 16, 64, 136, 140, 191, 239, all left-right asymmetric so the
  dynamics breaks reflection; cut 0 and cut 3 are the two edge cuts, while
  interior cuts are never strictly better among single cuts in this scan).
  Sample rule 184: no-boundary combined 5, best single cut 7 (all four cuts
  tie), no multi-cut improvement. Rule 204: no-boundary 2, best single cut 5
  (cuts 0 and 3 tie).
- **Repeated minimization**: full-family stabilization from coarsest and finest
  starts both reaches no cuts for 256/256 rules. Within the genuine boundary
  family, best-single-cut start reaches a global nonempty optimum for 256/256
  rules, but finest start lands in a suboptimal fixed point for 7/256 rules
  (rules 3, 16, 64, 136, 140, 191, 239; the greedy descent trajectory is
  start-dependent). For rule 184 the boundary-family path from `[0,1,2,3]` is
  combined 13 -> `[0,1,2]` 11 -> `[0,1]` 9 -> `[0]` 7, which is optimal here.
- The global phase clock `ceil(log2 3) = 2` bits is a partition-independent
  additive constant and is excluded from the minimization objective, reported
  on every profile.

### 4.5 Identifiability limits and negative controls

- **Gauge / observational equivalence**: `latch_accumulator` (2 raw states),
  `gauge_expansion(latch,2)` (4 raw states; inert cyclic counter) and
  `relabel_machine(latch,[1,0])` (2 raw states). `behavioral_equivalent` is
  true in `set` mode for the expansion and in `indexed` mode for the
  relabeling; all three minimal quotient profiles are equal
  (`q=2, state_bits=1`, etc.) while raw state counts differ 2 vs 4. This is
  gauge freedom: the minimal behavioral profile is identifiable, the raw
  internal representation is not.
- **Agency/function limit witness** (`P4`): feedthrough vs hidden tracker are
  behaviorally equal (`set` mode) and have identical sensor/actuator/memory
  verdicts, while raw reachable states are 1 vs 2 and the non-behavioral
  property "raw internal state tracks input" is false vs true.
- **Negative control — trivial region with identical boundary cost**:
  rule 184 width-1 moving frame speed +1 vs fixed frame speed 0. Both profiles
  are exactly `(q=2, state_bits=1, clock_bits=0, in=2, out=1, entries=8,
  program=10)`. Under background 00, speed +1 has periodic quotient classes
  `[0,1]` with outputs 0 and 1 (nontrivial persistence true), speed 0 has only
  periodic class `[0]` with output 0 (false). `profiles_equal = true`,
  `persistence_status_differs = true`. A cost-only comparison cannot separate
  the persistent object from the trivial transient region.
- **Economy-profile collision scan**: 2304 transducers (rules 0..255, widths
  1..3, speeds -1/0/+1) collapse to **6 distinct economy profiles** (profiles
  depend only on width and, at width 3, on `q in {5,6,7,8}`; they do not
  identify rule or speed). There are 726148 equal-profile unordered pairs;
  254000 of them have differing nontrivial-persistence status across all 6
  profile groups. The rule-184 width-1 pair is the minimal explicit witness.
  This refutes cost-profile-only identification of dynamics/persistence.

## 5. Limitations and open risks

- All scans are exact but bounded: rule 184 ring `N=6, h=3`, frame widths 1..4,
  speeds -1/0/+1; natural boundaries open-line `N=5, h=3`; profile scan widths
  1..3. No exponent, asymptotic, or universality claim is made.
- The open-boundary object transducer (all boundary input streams free) is a
  strictly stronger domain than the ring-restricted induced transducer used in
  the common-task economy comparison; both are reported separately and are not
  conflated. In the common-task comparison the declared replacement class is
  phase-indexed layered with a global clock; a time-homogeneous replacement
  could have a different cost profile.
- Readout convention matters: the canonical object readout is the state-only
  current edge pair. With a next-row (Mealy) output convention, e.g. rule 184
  width 2 would merge states `01` and `11` in the eventual quotient; our
  reported numbers are for the declared current-edge (Moore-style) convention.
  For width 1 the two edge ports are identified as one 1-bit port to avoid
  paying for a duplicated wire; this is declared.
- The "natural boundary" combined objective is a declared scalar combination
  (`state_bits + 2*n_cuts`) of an explicitly reported tuple. Other declared
  weights/readouts can give different optima; the collapse result is for this
  objective and the exact scan, plus a conditional argument.
- Environmental dependency requires a declared accepting set (persistent mode)
  and background input. Different persistent-mode declarations (e.g. all
  nonzero classes vs a single particle class) change the reported dependency
  support; see the rule-184 width-2 contrast.
- "Agency" and "function" are not given semantics beyond the declared
  behavioral predicates; P4 only proves non-identifiability of non-behavioral
  attributions.
- Primary-source novelty audit is owned by the Round-9 source-audit lane; this
  note does not claim literature novelty.

## 6. Reusable API names for sibling lanes

- `transducers.py`: `Mealy`, `make_mealy`, `partition_at_depth`,
  `eventual_partition`, `quotient_machine`, `cost_profile`, `compare_profiles`,
  `pareto_minimal_indices`, `layered_cost`, `layered_profile_fields`,
  `behavioral_equivalent`, `behavior_tree`, `distinguishing_word`,
  `sensor_channels`, `actuator_channels`, `memory_report`,
  `persistent_report`, `environment_dependency_report`.
- `objects.py`: `eca`, `external_relative_positions`,
  `moving_region_transducer`, `ring_step`, `frame_positions`,
  `induced_task_layers`, `microscopic_task_layers`, `economy_comparison`,
  `frame_family`.
- `boundaries.py`: `open_line_step`, `block_task_layers`, `block_cost`,
  `RuleBoundaryScan`, `rule_boundary_report`, `all_rules_boundary_scan`.
- `cybernetics.py`: toy machines (`feedthrough_machine`,
  `hidden_tracker_machine`, `latch_accumulator_machine`,
  `delay2_memory_machine`, `geometric_delay_machine`), `gauge_expansion`,
  `relabel_machine`, `toy_extraction_report`, `ca_object_report`,
  `trivial_vs_object_pair`, `profile_collision_scan`,
  `identifiability_report`.

## 7. Reproduction

```
python3 -m experiments.round9_object_theory.run_all
python3 -m pytest tests/test_round9_object_theory.py -q
```

`run_all.py` writes `experiments/round9_object_theory/data/results.json` and
`experiments/round9_object_theory/manifest.json` (`results_sha256` and
`source_sha256` over all owned source files including this note, `claims.tsv`
and the test file). Full run takes about 1 second on this machine.

## 8. Claim summary

Machine-readable ledger: `experiments/round9_object_theory/claims.tsv`
(IDs `OT-01`..`OT-15`; integration prefixes with `R9OBJTH-`).
