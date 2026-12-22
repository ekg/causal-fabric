# Round 8 lane C2 — Exact partial-observation / feedback models, solvers and witnesses

Owner: `lane C2` (`experiments/round8_partial_models/`,
`tests/test_round8_partial_models.py`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every decision here is exact finite
table/integer arithmetic; no floating point, sampling, randomness or
wall-clock timing enters `results.json`.  All bounded searches record
`search_complete = true` under their declared node budgets.

## 0. Answer in one paragraph

A region is modelled as a finite deterministic machine with two output
channels: a raw **interface output** `iface(s,a) in B` read by a deterministic
**feedback environment**, and a declared **observation** `obs(s,a) in O union
{DC}` compared against the specification (free `DC` compatibility).  The
environment is a finite Mealy protocol `(Q,Q0,I,emit,update)` whose emitted
region input set `Allow(q) = {emit(q,i): i in I}` can depend on its hidden
state — the declared **state-dependent environment semantics**.  A replacement
is coupled to the same environment and must match all concrete observations
(and terminal observations at finite horizon) for every initial pair and
external word.  Three replacement classes are solved exactly: stationary
(clock-free), layered (free clock), and clocked (explicit clock port).  Exact
finite certificates reproduce Round 4 and Round 7 baselines and add new
separations: (i) direct-spec exhaustive hierarchy reproduces 36/729 specs with
0/6 `C_arb < C_part` gaps (unique canonical S3 family, 2 vs 3 states); (ii)
Round 4 CA Rule 6 ring witness has projected quotient `[4,3,2]` (2 bits) vs
coupled-valid layered arbitrary profile `[2,1,2]` (1 bit, 12 used entries/48
program bits), Round 4's `[2,2,2]` certificate verified on 16/16 rollouts, and
a clock-free stationary 2-state replacement with only 8 used entries/32
program bits; open-block Cartesian and complete-observation baselines both
have exact minimum persistent cost 2 bits; (iii) Rule 207's prescribed
`[2,2,2]` gap is killed by exact coupled search (quotient `[3,2,2]`, no valid
layered replacement with max class count ≤2); (iv) a 2-state state-dependent
feedback domain (1024 declarations) has 44 cases where exact feedback context
cost is strictly below the open-loop Cartesian baseline, with a 1-state vs
2-state explicit witness; (v) clock models reproduce Round 7 toggle/chain
costs exactly and an exhaustive 72-declaration 2-state 1-input domain finds
exactly 4 bit-gap declarations (2 canonical toggle/chain families) at horizons
2 and 3, with 2-symbol nonconstant clock protocols recovering layered bits at
lower stream cost than the full phase word.  No universal ordering holds:
stationary can beat layered on entries under partial observation/feedback
(Rule 6), and explicit clock can be worse than both on program/stream cost.

## 1. Declared model and cost units

### 1.1 Region and feedback environment

A **Region** is
`R = (S, A, B, delta, iface, obs, S0, terminal)`:

- `S,A,B` finite nonempty; `delta: S x A -> S`, `iface: S x A -> B` total.
- `obs: S x A -> O union {DC}`; `DC` is a free don't-care (a concrete
  specification observation must match exactly; `DC` accepts any replacement
  observation, Round-4 free-DC semantics).
- `terminal: S -> O union {DC}` optional finite-horizon terminal observation
  (`None` is `DC` for all states); `S0` nonempty initial states.

A **FeedbackEnv** is `E = (Q, Q0, I, emit, update)` with nonempty `Q,Q0,I`,
`emit(q,i) in A`, `update(q,i,b) in Q`.  Its state-dependent available inputs
are `Allow(q) = {emit(q,i): i in I}`.  The synchronous closed-loop step on
external symbol `i` is

```
a  = emit(q, i)            # environment chooses region input
b  = iface(s, a)           # raw interface output
o  = obs(s, a)             # declared observation
s' = delta(s, a)
q' = update(q, i, b)       # feedback reads raw interface output
```

A replacement with initial map `iota: S0 -> U` is **valid at horizon T** iff
for every `s0 in S0`, `q0 in Q0` and every external word of length `T`, the
replacement coupled to `E` from `(iota(s0), q0)` matches every concrete
specification observation (and the terminal observation at layer `T`) under
free-DC compatibility.  `horizon=None` means all finite words; validity is
checked by cycle-safe BFS on the finite product `(s, q_spec, u, q_repl)`.
No precomputed trajectory set is assumed for coupled validity.

Special cases:
- Round 4 open-loop context = singleton `Q`, `update(q,i,b)=q`,
  `emit(q,i)=i` for allowed `i in I`.
- Round 4 CA ring embedding = `Q` exterior cell configurations, singleton
  external input alphabet, `emit` reads the boundary pair from the exterior
  state (state-dependent), and `update` advances exterior cells using the
  block's emitted endpoint-pair interface output.

### 1.2 Replacement classes

- **StationaryReplacement** — clock-free time-invariant machine with explicit
  initial map (same input/interface alphabets; total tables).
- **LayeredReplacement** — free-clock layered machine with nonempty state sets
  `U_0,...,U_T`, per-layer total transition/interface/observation tables and
  terminal map, and initial map into `U_0` (Round-4 finite-horizon class).
- **ClockedReplacement** — time-invariant machine whose input includes a clock
  symbol from a declared alphabet `C` and clock word `c_0...c_{T-1}` (Round-7
  explicit clock port class).

### 1.3 Quotient classes

- **Projected layer-wise partition quotient** — sequence of state partitions
  per layer, constant on prescribed observation compatibility and deterministic
  on every exercised `(class,input)` pair; ignores the raw interface output
  (Round-4 trajectory quotient baseline; not automatically coupled-valid).
- **Interface-faithful layer-wise quotient** — additionally requires constant
  raw interface output per `(class,input)`; this is a coupled-valid baseline.
- **Stationary contextual quotient** — partition of unbounded reachable region
  states under exact context-exercised `(state,input)` pairs, with
  deterministic block transitions and observation compatibility; optionally
  interface-faithful.
- **Full-interface Mealy congruence quotient** — partition congruence
  preserving exact raw interface output and exact observation token (`DC` is
  its own token) on all inputs; standard partition refinement.

### 1.4 Cost accounting (components separate; no canonical scalar total)

For a replacement and horizon:

- `reachable_state_profile`: per-layer reachable replacement states (layered)
  or union over layers (stationary/clocked); `persistent_bits =
  ceil(log2(max profile))`.
- `used_entry_count`: distinct exercised replacement table keys `(u,a)` for
  stationary, `(u,a)` per layer for layered (sum), `(u,a,c)` for clocked.
- `full_table_entries`: full Cartesian entries on declared states and input
  (and clock) alphabet.
- `state_bits = ceil(log2(max reachable states))`; `iface_bits =
  ceil(log2(|iface outputs|))`; `obs_bits = ceil(log2(|observations| + (1 if
  DC is realized else 0)))`; per-entry width `entry_bits = state_bits +
  iface_bits + obs_bits`.
- `used_program_bits = used_entry_count * entry_bits`;
  `full_table_program_bits = full_table_entries * entry_bits`.
- Layered class charges **zero** clock information by definition (free layer
  index); stationary charges zero (no clock port); clocked charges
  `T * ceil(log2(|clock alphabet|))` stream information bits separately plus
  alphabet/symbol fields.  No weighted exchange rate between clock bits,
  state bits and table bits is asserted.

## 2. Exact solvers and certificates

### 2.1 Coupled rollouts and validity

`core.coupled_spec_trace` and `core.coupled_replacement_trace` perform exact
step-by-step closed-loop rollouts.  `core.check_coupled_validity` enumerates
every initial pair and external word for finite `T`, or explores the finite
product `(s,q_spec,u,q_repl)` for unbounded validity, returning the first
mismatch.  `core.replacement_rollout_table` records side-by-side rollouts and
is compared against the committed Round-4 Rule 6 rollout table in tests
(16/16 configurations, exact state/input/observation equality).

### 2.2 Layer-wise partition quotient DP

`solvers.minimum_partition_quotient` enumerates all state partitions per layer
(≤7 states per layer), filters local observation/interface compatibility on
exercised pairs and terminal labels, enforces deterministic successor blocks
per exercised `(block,input)` via closure across layers, and runs backward DP
on non-dominated suffix profiles minimizing `(max class count, sum class
counts, profile)`.  The Rule 6 DP result `[4,3,2]` with entries `[16,10]` is
independently cross-checked in tests by brute-force enumeration of all
`15^3 = 3375` partition sequences.

### 2.3 Arbitrary replacement search

`solvers.min_layered_replacement` and `solvers.min_stationary_replacement` /
`min_clocked_replacement` use deterministic DFS over replacement entry
assignments in canonical first-use state order:

- initial maps are restricted-growth canonical partitions;
- when a replacement entry is first exercised, branch over replacement next
  state and interface output;
- replacement interface outputs with the same environment successor are
  grouped (observations are a separate channel and do not drive the
  environment); this is exact;
- concrete specification observations required by occurrences of an entry are
  accumulated; conflicting labels reject the branch; a unique concrete label
  (or `DC` if none) is assigned after the search, which is lossless because
  observations do not affect environment dynamics;
- terminal observations accumulate per terminal replacement state and reject
  conflicts;
- state labels are introduced in first-appearance order, and a search for a
  profile succeeds only if every declared state is reached; profiles are
  searched in objective order `(max, sum, profile)`; node limits and
  `search_complete` are recorded.

`solvers.min_arbitrary_replacement_exhaustive` is an independent small-domain
solver enumerating all transition and interface-output tables for `k=1..K`
states and all initial maps; `core.check_candidate_exists_obs` determines
whether an observation table exists by exact product BFS (unbounded) or finite
horizon enumeration.  Used for exhaustive direct-spec domains and small
feedback domain checks; agreement between DFS and exhaustive minima is tested
on toggle/chain cases.

## 3. Round-4 comparisons

### 3.1 Direct-spec exhaustive hierarchy (1 input, outputs in `{DC,0,1}`)

`analysis.exhaustive_direct_spec_domain(n)` enumerates all transition tables
and observation tables over `n` states, all states initial, decodes with the
unbounded open-loop environment, and computes `C_arb` by exhaustive
replacement enumeration, stationary projected partition quotient `C_part`, and
full-interface quotient `C_full`.

| domain | total | `C_arb<C_part` gaps | canonical gap families | hierarchy distribution `(arb,part,full):count` |
|---|---:|---:|---:|---|
| n=2 | 36 | 0 | 0 | `(1,1,1):12`, `(1,1,2):16`, `(2,2,2):8` |
| n=3 | 729 | 6 | 1 | `(1,1,1):81`, `(1,1,2):180`, `(1,1,3):144`, `(2,2,2):90`, `(2,2,3):132`, `(2,3,3):6`, `(3,3,3):96` |

This independently reproduces Round 4's 36/0 and 729/6 counts.  All six
n=3 gaps are isomorphic to the direct spec `S3` (states 0,1,2; transitions
`0->0,1->2,2->1`; observations `DC,0,1`; initial `{0,1}`): explicit 2-state
replacement `A<->B` with outputs `0,1` and initial map `0,1 -> A` validates
unboundedly; stationary partition quotient and full-interface quotient both
need 3 states (1 bit vs 2 bits).  The n=2 distribution includes 16 cases with
`C_arb=C_part=1 < C_full=2` (hidden-output distinctions visible only to the
full-interface congruence).

### 3.2 Rule 6 CA coupled ring witness (w=2, h=2, N=4, all initials)

Region: Rule 6, open width 2, trace observation `none` (constant 0 concrete),
terminal observation `parity`; raw interface output endpoint pair (for w=2
bijective with block state).  Environment: homogeneous ring N=4, position 0,
initial exterior configurations all 4 (state-dependent boundary input; each
exterior state emits a distinct boundary pair).  16 exact specification paths,
reachable block states `[4,4,4]`, terminal parity labels `{0:0,1:1,2:1,3:0}`.

| model / baseline | class/profile | persistent bits | used entries | full entries | program bits | clock stream bits |
|---|---|---:|---:|---:|---:|---:|
| projected layer quotient | `[4,3,2]` | 2 | `[16,10]=26` | 28 | — | 0 |
| interface-faithful quotient | `[4,4,2]` | 2 | `[16,11]=27` | 32 | — | 0 |
| Round-4 coupled replacement | `[2,2,2]` | 1 | `[8,5]=13` | 16 | 52 | 0 |
| our layered coupled min (search max2) | `[2,1,2]` | 1 | `[8,4]=12` | 12 | 48 | 0 |
| our stationary coupled min | 2 states (`[2]`) | 1 | 8 distinct | 8 | 32 | 0 |
| clocked word `(0,0)` | 2 states | 1 | 8 distinct | 8 | 32 | 0 |
| clocked word `(0,1)` | 2 states | 1 | 13 distinct | 16 | 52 | 2 |

All three replacements verify on 16/16 coupled rollouts; the Round-4
replacement state/input/observation rollouts match the committed Round-4
table exactly (`round4_reference` flags all true).  The exact coupled layered
search over all profiles with max class count ≤2 complete (5,740 nodes) finds
`[2,1,2]`, lower sum than the Round-4 hand certificate `[2,2,2]`; the
persistent-bit minimum is 1 because terminal parity takes two concrete labels
(terminal lower bound ≥2 states).  A stationary 2-state replacement is also
coupled-valid and uses only 8 distinct entries/32 program bits; in this
partial-observation feedback setting the clock-free class is **cheaper** than
the free-clock layered class on entries/program bits (equal persistent bits),
and the explicit clock word `(0,1)` is more expensive than both (13 entries,
52 program bits, plus 2 clock stream bits).

**Baselines (exact coupled search):**

- **Open-block Cartesian** (same region, allowed boundary inputs all 4,
  external alphabet 4, singleton environment): 64 paths; projected quotient
  `[4,4,2]` (2 bits, used entries `[16,16]`, full 32).  Exhaustive layered
  search over all profiles with max class count ≤3 is complete with no valid
  replacement (31,822 nodes); direct profile `(4,4,2)` validates.  Hence the
  exact minimum max class count is 4 (2 bits): no persistent-bit separation.
- **Complete-observation ring** (same ring, trace `pair` = full block state for
  w=2, terminal `full`): quotient `[4,4,4]` (2 bits, used entries `[16,11]`).
  Exhaustive layered search with max class count ≤3 is complete with no
  replacement (terminal lower bound 4); direct `(4,4,4)` validates.  Exact
  minimum 4 states/2 bits: no separation.

Thus the Rule 6 separation requires both partial observation and the coupled
state-dependent ring environment; both studied baselines erase it.  All
Round-4 baseline quotient profiles match committed Round-4 values.

### 3.3 Rule 207 prescribed gap killed under coupled semantics

Rule 207, w=2, h=2, N=4, `initial_mode='ext_zero'` (singleton exterior state
0), trace `left`, terminal `full`: 4 exact paths, reachable block states
`(0,1,2,3) -> (1,3) -> (1,3)`, terminal labels `{1:1,3:3}`.  Projected
quotient `[3,2,2]` (2 bits), matching Round 4.  Exhaustive coupled layered
search over all profiles with max class count ≤2 is complete (288 nodes) and
finds no valid replacement, confirming that the prescribed `[2,2,2]` candidate
is spurious under exact coupled feedback semantics.

## 4. State-dependent environment semantics (new bounded search)

Domain: all 1024 declarations with 2 region states, inputs `{0,1}`, interface
outputs `{0,1}`, 16 transitions × 16 interface tables × 4 observation maps
(identity, hide0, hide1, hide-both), initial states both.  Exact environment:
`Q={0,1}`, `Q0={0}`, `I={0}`, `emit(q,0)=q` (state-dependent input),
`update(q,0,b)=b` (one-step feedback on raw interface output).  Baseline:
open-loop Cartesian environment with both inputs allowed.

| feedback quotient/arb vs open-loop quotient/arb | count |
|---|---:|
| feedback `(1,1)` vs open `(1,1)` | 832 |
| feedback `(1,1)` vs open `(2,2)` | 44 |
| feedback `(2,2)` vs open `(2,2)` | 148 |

44 declarations have exact feedback cost strictly below the open-loop
Cartesian cost; none has the reverse ordering in this domain.  Minimal
witness: states 0,1; all transitions `->0`; inputs 0,1; `iface(s,0)=0` for
both, `iface(0,1)=0`, `iface(1,1)=1`; observation = interface; initial both.
From `Q0={0}`, the environment emits input 0; both states emit interface 0,
so `update` keeps `q=0` forever: only pairs `(0,0),(1,0)` are exercised, all
observations are 0, and a 1-state replacement with 0 persistent bits is valid
in the feedback context.  With the open-loop Cartesian environment, pair
`(1,1)` is exercised and observation becomes 1, so the quotient needs 2
states (1 bit) and no 1-state replacement exists; the explicit 1-state
replacement fails at external word `[1]` with spec observation `1` vs
replacement observation `0`.  The full-interface quotient is 2.  This is an
exact minimal state-dependent semantics witness: hidden environment initial
state plus state-dependent input availability lowers the charged region cost.

## 5. Clock models and Round-7 comparison

### 5.1 Exact Round-7 cross-check

Encoding Round-6 witness Mealy machines as Regions with singleton ignored
interface channel and output channel as observations, all computed costs match
committed Round-7 values (`all_round7_comparisons_match = true`):

| case | layered bits / entries / program bits | stationary states / bits / entries / program bits | phase clock word -> states / entries / program bits / stream bits | best 2-symbol word -> states / entries / program bits / stream bits |
|---|---|---|---|---|
| toggle T=2 | 0 / 2 / 2 | 2 / 1 / 2 / 4 | `(0,1)` -> 1 / 2 / 2 / 2 | `(0,1)` -> 1 / 2 / 2 / 2 |
| toggle T=3 | 0 / 3 / 3 | 2 / 1 / 2 / 4 | `(0,1,2)` -> 1 / 3 / 3 / 6 | `(0,1,0)` -> 1 / 2 / 2 / 3 |
| chain family T=2 | 0 / 2 / 2 | 2 / 1 / 2 / 4 | `(0,1)` -> 1 / 2 / 2 / 2 | `(0,1)` -> 1 / 2 / 2 / 2 |
| chain family T=3 | 0 / 3 / 3 | 3 / 2 / 3 / 9 | `(0,1,2)` -> 1 / 3 / 3 / 6 | `(0,0,1)` -> 1 / 2 / 2 / 3 |

Every comparison flag (layered bits/entries/program bits, stationary
states/state bits/entries/program bits, phase states/entries/program bits/
clock bits, best 2-symbol states/entries/program bits/clock bits) matches
Round 7.  The clock cross-check uses finite-horizon stationary validity, which
coincides with Round 7's unbounded minimum on these witnesses.

### 5.2 Exhaustive 2-state 1-input clock domain

`analysis.exhaustive_clock_domain(h)` enumerates all 2-state, 1-input specs
over observations `{DC,0,1}` with initial sets `{0}` and `{0,1}`: 72
declarations per horizon, exact search over all 5 canonical clock words at
T=3 (2 at T=2).

| horizon | total | `layered bits < stationary bits` gaps | canonical families | clock words |
|---|---:|---:|---:|---|
| T=2 | 72 | 4 | 2 (toggle, transient chain) | `(0,0),(0,1)` |
| T=3 | 72 | 4 | 2 | `(0,0,0),(0,0,1),(0,1,0),(0,1,1),(0,1,2)` |

Canonical representatives up to state and concrete-output relabeling:
toggle `trans=(1,0), obs=(0,1), init=(0)` and transient chain
`trans=(1,1), obs=(0,1), init=(0)`.  Both have layered profile all ones
(0 bits) and stationary minimum 2 states (1 bit).  At T=3, clocked minimum
states by canonical word:

- toggle: `(0,0,0):2, (0,0,1):2, (0,1,0):1, (0,1,1):2, (0,1,2):1`;
- chain: `(0,0,0):2, (0,0,1):2, (0,1,0):2, (0,1,1):1, (0,1,2):1`.

All searches complete.  A 2-symbol nonconstant word recovers the layered
1-state cost with 3 stream bits versus 6 stream bits for the full 3-symbol
phase word, while necessarily failing for at least one canonical word whose
symbol repetition conflicts with required output phases; no clock protocol
dominates every cost component.

## 6. Minimal witness families and comparisons

| separation | smallest / exact certificate | quotient / baseline | replacement / alternative | evidence |
|---|---|---|---|---|
| arbitrary vs partition quotient (open-loop direct) | n=2 no gap (36 specs); n=3 unique S3 family (6/729 labeled copies) | partition 3 states/2 bits, full congruence 3 states/2 bits | arbitrary 2 states/1 bit | exhaustive bounded; explicit replacement |
| arbitrary vs partition quotient (CA coupled, partial obs) | Rule 6 w=2,h=2,N=4 all | projected quotient `[4,3,2]` 2 bits; interface quotient `[4,4,2]` 2 bits | layered `[2,1,2]` 1 bit; stationary 2-state 1 bit; Round-4 `[2,2,2]` 1 bit | exact coupled rollouts 16/16; exhaustive max≤2 |
| partial/coupled vs baselines | same Rule 6 source | open block Cartesian min 4 states/2 bits; complete observation min 4 states/2 bits | ring coupled 2 states/1 bit | exhaustive max≤3 complete + valid profile 4 |
| prescribed candidate killed | Rule 207 w=2,h=2,N=4 ext_zero | quotient `[3,2,2]` 2 bits | no coupled-valid layered max≤2 | exhaustive max≤2 complete (288 nodes) |
| exact state-dependent env vs open loop | 2-state, 2-input hidden env initial Q0={0} | open-loop quotient/arb 2 states/1 bit | feedback quotient/arb 1 state/0 bits | 44/1024 declarations; explicit invalid-open witness |
| free-clock vs clock-free | toggle T=2/3, chain T=2/3 | layered 0 bits (1 class/layer) | stationary 2/3 states (1/2 bits) | exhaustive 72-declaration domains; Round-7 agreement |
| explicit clock protocols | toggle T=3, chain T=3 | stationary 2 states/1 bit or 3 states/2 bits | 2-symbol word 1 state/2 entries/2 bits + 3 stream bits; phase word 3 entries/3 bits + 6 stream bits | exhaustive canonical words; Round-7 agreement |
| clock-free can beat free-clock under feedback/partial obs | Rule 6 ring T=2 | layered `[2,1,2]` 12 entries/48 program bits | stationary 2 states/8 entries/32 program bits | exact coupled search+rollouts |

## 7. Negative results and scope limits

- All searches are bounded to the explicitly listed finite domains and node
  limits; every reported search completed under cap, but no asymptotic or
  universal claim follows.  Full exact node/profile progress is stored where a
  search failed (`profile_progress`), e.g. open-block max≤3 (31,822 nodes) and
  Rule 207 max≤2 (288 nodes).
- The model has two output channels (`iface` to environment, `obs` to
  specification).  This matches the Round-4 CA split between endpoint
  interface outputs and declared trace/final observation classes, but differs
  from a single-channel `obs = mu(raw output)` model; absolute program bits and
  sum-minimal profiles depend on this declared encoding.  Persistent-bit Rule 6
  separation matches Round 4; our exact layered search finds a lower-sum
  `[2,1,2]` profile than Round 4's hand `[2,2,2]` certificate in this model.
- Stationary and clocked searches are **finite-horizon** valid at the stated
  horizon, not proved unbounded except where explicitly verified by unlimited
  BFS (Round-4 direct specs and feedback witnesses use unbounded BFS).  The
  Round-7 cross-check stationary costs coincide with Round-7 committed values
  on the tested witnesses; that is finite corroboration, not a theorem about
  all horizons.
- Projected partition quotients ignore raw interface outputs and are not
  automatically coupled-valid; interface-faithful quotients are reported
  separately.  Arbitrary replacement searches are always verified against the
  exact coupled semantics with no trajectory relaxation.
- In `min_arbitrary_replacement_exhaustive`, observation labels are derived
  from accumulated concrete requirements instead of enumerated because
  observation outputs do not drive the environment; this is exact for the
  declared model.  Interface outputs for a fixed environment successor are
  grouped inside DP/DFS for the same reason.  If an interface output had an
  additional external effect, these reductions would need revisiting.
- Cost comparisons depend on declared conventions (state bits + interface
  bits + observation bits per used entry; used vs full Cartesian entries;
  layered free clock zero charged by definition; clock stream bits separate).
  No scalar exchange rate is asserted.  Interface output alphabet width is
  charged in `program_bits`, so CA rules with 4 endpoint values pay 2
  interface bits; Round-7 single-output comparisons use singleton ignored
  interface and match.
- Deterministic total environments only; stochastic/nondeterministic
  environments, unbounded-horizon arbitrary replacement search beyond small
  exhaustive/state-BFS checks, and larger widths/horizons are outside the
  bounded domain.  Direct-spec domains are limited to 1 input and `{DC,0,1}`
  observations; feedback domain to 2 states/2 inputs with 4 observation maps.
- The search for arbitrary replacements is exponential in state set and
  entries; reported node counts and `search_complete` document every completed
  finite search.  No unbounded backtracking is used.

## 8. Reproduce

```bash
python3 -m experiments.round8_partial_models.run_all
python3 -m pytest -q tests/test_round8_partial_models.py
```

`run_all` regenerates deterministic `results.json` and `manifest.json` with
SHA-256 hashes of results and package sources; tests verify manifest hashes,
all exact certificates, independent brute-force quotient enumeration, Round-4
rollout cross-checks, Round-7 cost cross-checks, and solver agreement.  12
exact tests pass in ~1.6 s; `run_all` rebuilds in ~1.5 s.
