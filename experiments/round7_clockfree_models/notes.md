# Round 7 lane 2 — Clock-free interface models and exact clock-port costs

Owner: `lane-2-round7-clockfree-models`
(`experiments/round7_clockfree_models/`, `tests/test_round7_clockfree_models.py`).

All evidence is exact finite tables and integer arithmetic.  No floating point,
sampling, randomness or runtime extrapolation enters any decision.  Status
labels: proved, independently reproduced, numerically supported, conjectural,
refuted.  Every search here is bounded and its declaration count is recorded
in `results.json`; all solver runs finished with `search_complete = true` under
the declared node budget.

## 0. Answer in one paragraph

A region is modeled as a **time-invariant deterministic interactive
transducer** `M = (S, A, C, B, delta, lambda, S0, Q)` whose inputs are events
`(a,c) in A x C`, with no hidden global time index.  A no-clock region has a
singleton dummy clock alphabet `C=(0,)` with zero interface information; an
explicit clock port declares `C` and a clock word `c_0...c_{T-1}` supplied by
the environment; the free-clock layered baseline keeps the Round-3/5 layer
index free (zero charged clock information, `q_t` layer classes).  For every
witness and all 1,203 gap rows of the bounded CA scan, supplying distinct
phase symbols `c_t=t` recovers the layered behavior exactly with the same
state bits `ceil(log2 q)`, `q=max_t q_t`, and the same used program entries
`sum_{t<T} q_t |A|`; the clock port charges `T*ceil(log2 T)` stream-information
bits (or a generator with `ceil(log2 T)` state bits and `T` program entries),
and the full Cartesian table is `q|A|T` entries.  The no-clock optimum is the
Round-6 time-invariant minimum `N_T` with `ceil(log2 N_T)` state bits and
`N_T|A|` entries and zero clock bits.  Explicit clocks do not need `T`
distinct symbols: a 2-symbol clock can simultaneously achieve free-clock state
bits and compress the program table below both baselines (for example
`chain_family(3)` with word `001`: one state, 2 entries, 2 program bits, 3
clock stream bits, versus layered 3 entries/3 program bits and no-clock 3
states/3 entries/9 program bits; and CA rule 255 width 2 initial `{0,1}` at
`T=3` with word `011`: 2 states, 12 entries, 36 program bits versus 48 program
bits for both free-clock and time-invariant baselines, plus 3 clock stream bits).
Conversely explicit clocks can be strictly worse than both baselines on
program bits while saving state bits (`bit_equal_state_gap`: same 2 state bits
but 5 entries/20 program bits versus 4 entries/16 program bits), or strictly
worse than time-invariant (`split_residual_q_achieved`: 24 program bits versus
9).  There is therefore no universal total ordering: state bits, program bits
and clock-port information must be reported as separate components.
Composition (cascade), feedback (deterministic environment coupling) and
strict quiescence (absorbing input-insensitive states) are defined and
verified exactly, including preservation of `Q_left x Q_right` under cascade
and of declared quiescence under feedback.

## 1. Declared models and cost conventions

### 1.1 Clock-free interactive transducer

`M = (S, A, C, B, delta, lambda, S0, Q)`, finite nonempty `S`, `A`, `C`, `B`,
`S0 != empty`, `Q subseteq S`:

- `delta: S x A x C -> S`, `lambda: S x A x C -> B` total deterministic.
- **No clock:** `C = (0,)` singleton dummy; all behavior uses only `A` and the
  clock port carries zero information.
- **Explicit clock port:** `|C| >= 2`; the environment declares a clock word
  `c_0...c_{T-1} in C^T`, one symbol per interaction.  Validity at horizon
  `T` means exact output-trace equality against the source region for the
  declared clock word and every data word in `A^{<=T}` from every declared
  initial state.
- **Observation:** output symbol `b in B` on every interaction; no hidden
  terminal observation is used here.
- **Initial states:** `S0` nonempty; replacement validity is checked for every
  source initial state through an explicit initial map.
- **Quiescence / blocking:** a state `s` is quiescent iff it is absorbing and
  input-insensitive, `delta(s,a,c)=s` and `lambda(s,a,c)` is one constant
  symbol over all `(a,c) in A x C`.  Once a run enters such a state, all later
  events are blocked: state stays fixed and output is constant.  Declared `Q`
  is validated to be a subset of these intrinsic quiescent states.

### 1.2 Cost vector (never collapsed silently into one scalar)

For a machine `M` and declared clock word of length `T`, with reachable layers
`L_0,...,L_T` under that clock word and all data inputs:

- `reach = union_{t=0..T} L_t`; `state_bits = ceil(log2 |reach|)` (0 for one
  state).
- `used_program_entries` = number of distinct keys `(u, a, c_t)` over
  `u in L_t`, `t<T`, `a in A`.
- `program_bits = used_program_entries *
  (ceil(log2 |reach|) + ceil(log2 |B|))` (0-bit fields for singleton sets).
- `full_table_entries = |reach| * |A| * |C|` and the same bit formula (full
  Cartesian convention, reported separately).
- Clock port: alphabet size `|C|`, per-symbol information
  `ceil(log2 |C|)` bits, horizon stream information
  `T * ceil(log2 |C|)` bits, and a canonical phase generator (states `max(T,1)`,
  state bits `ceil(log2 T)`, `max(T,1)` program entries and
  `max(T,1)*(ceil(log2 T)+ceil(log2 |C|))` generator program bits).
- **Free-clock/layered baseline:** Round-3 residual classes `q_t` with
  `q=max_t q_t`; persistent bits `ceil(log2 q)`; layered table entries
  `sum_{t<T} q_t |A|` (plus uniform/per-layer bit counts); `0` charged clock
  information by definition.  The hidden phase, if it were charged at the
  explicit symbol rate, would be `T*ceil(log2 T)` stream bits.

### 1.3 Composition, feedback, quiescence semantics

- **Cascade `left >> right`:** both components share the outer clock port; on
  `(a,c)`, left emits `b=lambda_L(s,a,c)` and moves to `delta_L(s,a,c)`, and
  right reads `(b,c)`, emits `lambda_R(q,b,c)` and moves to `delta_R(q,b,c)`.
  States are `S_L x S_R`, initials `S0_L x S0_R`.  For total deterministic
  machines direct trace simulation equals the product construction.
- **Feedback `region || env`:** deterministic environment with states `Q_E`,
  external inputs `I`, external outputs `O`, emitting `(a,c)` to the region,
  reading `b`, emitting observation `o` and updating its state on `(i,b)`.
  Coupled state is `S x Q_E`, external inputs are `I`, outputs are `O`.
- **Quiescence under composition:** a cascade state `(s,q)` is quiescent when
  both components quiescent and outputs agree; checked empirically that
  `Q_L x Q_R subseteq Q_cascade` on all tested pairs.  Under feedback, a joint
  state is quiescent when the region and environment are quiescent and the
  observation is constant; the chain2 quiet-environment loop reaches the
  declared/all quiescent state `(1,1)` with output `0111...`.

## 2. Exact phase-clock recovery of layered behavior

**Construction (`recover_layered_with_phase_clock`).**  Take the Round-3
minimal layered residual realization with layer-`t` states `0..q_t-1`.  Set
the clock alphabet to `{0,...,T-1}` and clock word `c_t=t`.  Use one common
state set `0..q-1` (`q=max_t q_t`), let state `c<q_t` at clock symbol `t` read
the layer-`t` output row and jump to the layer-`t+1` class (terminal layer
transition arbitrary/self-loop).  Then:

- every layer-`t` residual class maps injectively to a distinct state, so the
  state count is exactly `q = max_t q_t`; the lower bound `K >= q_t` at each
  layer shows minimality;
- used entries are exactly `sum_{t<T} q_t |A|` because each layer has a
  distinct clock symbol, so keys never merge across layers;
- the full table over all `q` states, `|A|` data inputs and `T` clock symbols
  has `q|A|T` entries, showing the used-entry/full-table convention split;
- the clock port costs `T*ceil(log2 T)` stream-information bits, or a phase
  generator with `ceil(log2 T)` state bits and `T` entries; the layered
  baseline charges zero for the same index.

**Finite verification.**  Every named Round-6 witness and every selected CA
block was checked against `layered_residual_realization` and Round-6
`minimum_stationary_states`; direct constructed phase-clock machines pass
exact trace verification.  In addition, all 1,203 gap rows of the bounded CA
scan were passed through the phase-clock solver: 1,203/1,203 have state count
`q`, entries equal to the layered entry count, and valid exact trace
verification.  All 768 two-state declarations at `T=2` and all 768 at `T=3`
also satisfy `phase_entries == layered_entries` and `phase_state_count == q`.

This proves (by the residual-class construction and injective layer lower
bound) the general recovery identity; the scans are finite exact certificates
for the implemented code.

## 3. Round-6 witness cost tables

Selected exact values (`A` entries are used-entry counts; `P` are program bits
using the declared `state_bits + ceil(log2 |B|)` encoding; `stream` is
`T*ceil(log2 |C|)`):

| witness | T | layered `q_t` | free bits / entries | no-clock `K` / bits / entries / P | phase `K` / bits / entries / P / stream |
|---|---:|---|---|---|---|
| `toggle_two_phase` | 2 | `[1,1,1]` | 0 / 2 | 2 / 1 / 2 / 4 | 1 / 0 / 2 / 2 / 2 |
| `toggle_two_phase` | 3 | `[1,1,1,1]` | 0 / 3 | 2 / 1 / 2 / 4 | 1 / 0 / 3 / 3 / 6 |
| `chain_family` | 3 | `[1,1,1,1]` | 0 / 3 | 3 / 2 / 3 / 9 | 1 / 0 / 3 / 3 / 6 |
| `chain_family` | 8 | `[1]^9` | 0 / 8 | 8 / 3 / 8 / 32 | 1 / 0 / 8 / 8 / 24 |
| `branch_hidden_phase` | 2 | `[1,2,1]` | 1 / 6 | 3 / 2 / 6 / 18 | 2 / 1 / 6 / 12 / 2 |
| `branch_hidden_phase` | 3 | `[1,2,2,1]` | 1 / 10 | 3 / 2 / 6 / 18 | 2 / 1 / 10 / 20 / 6 |
| `single_input_three_state` | 2 | `[2,2,1]` | 1 / 4 | 3 / 2 / 3 / 9 | 2 / 1 / 4 / 8 / 2 |
| `bit_equal_state_gap` | 2 | `[3,2,1]` | 2 / 5 | 4 / 2 / 4 / 16 | 3 / 2 / 5 / 20 / 2 |
| `split_residual_q_achieved` | 3 | `[3,3,2,1]` | 2 / 8 | 3 / 2 / 3 / 9 | 3 / 2 / 8 / 24 / 6 |
| `product_phase_family(3,2)` | 3 | `[2,2,2,1]` | 1 / 6 | 6 / 3 / 6 / 30 | 2 / 1 / 6 / 18 / 6 |

Explicit phase-clock full tables are `q|A|T` entries: e.g. `branch_hidden_phase`
`T=2` has 8 full entries versus 6 time-invariant full entries; the used-entry
convention charges 6 because only the reachable state-clock slots are queried.

### 3.1 Small explicit clock alphabets and Pareto frontier

Running the exact solver over all canonical restricted-growth clock words
(exhaustive for `T<=5`, selected 5 words for `chain_family(8)`):

- `toggle_two_phase`, `T=2`: only two canonical words `(0,0)` and `(0,1)`;
  the unique nonconstant word achieves 1 state, 2 entries, program bits 2 with
  stream 2.  Minimal horizon for a state-bit separation from no-clock.
- `toggle_two_phase`, `T=3`: word `(0,1,0)` gives 1 state, 2 entries, program
  bits 2, clock stream 3, strictly below both no-clock (4 program bits) and
  layered (3 entries, 3 program bits).
- `chain_family(3)`: `(0,0,1)` gives 1 state, 2 entries, program bits 2,
  stream 3, while `(0,1,2)` gives 1 state, 3 entries, program bits 3, stream 6;
  no-clock gives 3 states, 3 entries, program bits 9.  The 2-symbol word meets
  the exact entry lower bound `|A| * sum_c max_{t:c_t=c} q_t = 2`.
- `branch_hidden_phase`, `T=3`: `(0,1,1)` gives 2 states, 6 entries, program
  bits 12, stream 3, versus no-clock 3 states/6 entries/18 program bits and
  layered 10 entries.
- `product_phase_family(3,2)`: `(0,0,1)` gives 2 states, 4 entries, program
  bits 12, stream 3; phase clock gives 2 states/6 entries/18 program bits;
  no-clock gives 6 states/6 entries/30 program bits.  Entries meet the exact
  lower bound 4.
- `bit_equal_state_gap`, `T=2`: phase clock has the same 2 state bits as
  no-clock but 5 entries/20 program bits versus 4 entries/16 program bits
  (plus 2 clock stream bits); explicit clock is strictly worse on program and
  clock, better on state count (3 vs 4 states), showing state count and bit
  count differ from program storage.
- `split_residual_q_achieved`, `T=3`: no-clock wins program bits 9 vs 24 with
  equal state bits 2 (free and no-clock both have 3 states; layered entries 8,
  no-clock entries 3).  A negative result for explicit clock program overhead.
- `chain_family(8)`: selected words include `(0^7,1)` with 1 state, 2 entries,
  program bits 2, stream 8; the phase word `(0..7)` has 1 state, 8 entries,
  program bits 8, stream 24; no-clock has 8 states, 8 entries, program bits
  32.  The 2-symbol clock compresses both state and program relative to
  time-invariant but pays 8 stream bits.

## 4. Small CA block witnesses

CA convention matches `experiments.contextual_ca.core`: `f_r(l,c,h) =
(r >> (4l+2c+h)) & 1`, boundary code `2L+R`, output `trace_label` of the
current configuration before update.

| CA block | T | `q_t` | free bits / entries | no-clock `K` / bits / entries / P | phase `K` / bits / entries / P / stream |
|---|---:|---|---|---|---|
| rule 51, `w=1`, pair, init `{0}` | 2 | `[1,1,1]` | 0 / 8 | 2 / 1 / 8 / 16 | 1 / 0 / 8 / 8 / 2 |
| rule 51, `w=1`, pair, init `{0}` | 3 | `[1,1,1,1]` | 0 / 12 | 2 / 1 / 8 / 16 | 1 / 0 / 12 / 12 / 6 |
| rule 255, `w=1`, pair, init `{0}` | 2 | `[1,1,1]` | 0 / 8 | 2 / 1 / 8 / 16 | 1 / 0 / 8 / 8 / 2 |
| rule 0, `w=1`, pair, init `{1}` | 2 | `[1,1,1]` | 0 / 8 | 2 / 1 / 8 / 16 | 1 / 0 / 8 / 8 / 2 |
| rule 255, `w=2`, pair, init `{0,1}` | 3 | `[2,1,1,1]` | 1 / 16 | 3 / 2 / 12 / 48 | 2 / 1 / 16 / 48 / 6 |
| rule 249, `w=2`, pair, init `{0}` | 3 | `[1,2,2,1]` | 1 / 20 | 4 / 2 / 16 / 64 | 2 / 1 / 20 / 60 / 6 |
| rule 231, `w=2`, pair, init `{0}` | 3 | `[1,2,3,1]` | 2 / 24 | 4 / 2 / 16 / 64 | 3 / 2 / 24 / 96 / 6 |

Rule 51 is NOT-center (`f = not c`), so width-1 state toggles `0<->1` with
pair output `0,3,0,...`: a periodic CA analogue of `toggle_two_phase`.  Rule
255 is constant 1 (and rule 0 constant 0 from init 1) giving a transient
CA analogue of `chain_family`.  Key richer CA tradeoffs:

- **Rule 255 `w=2`, init `{0,1}`, `T=3`, word `(0,1,1)`:** 2 states, 12
  entries, program bits 36, stream 3.  Both layered and time-invariant
  baselines have program bits 48 (layered: entries 16 with 1 state bit;
  no-clock: 3 states, entries 12, 2 state bits).  Explicit 2-symbol clock
  strictly beats both on program bits at charge 3 clock stream bits, and its
  entries meet the exact lower bound 12.
- **Rule 249 `w=2`, `T=3`:** phase clock saves a state bit (1 vs 2) and 4
  program bits (60 vs 64) at stream cost 6 bits; no 2-symbol word reaches
  both state count 2 and entries 16 (best 2-symbol words: 3 states/16 or
  20 entries).
- **Rule 231 `w=2`, `T=3`, word `(0,1,1)`:** 3 states, 16 entries (below
  layered 24), but 64 program bits equals no-clock 64, showing that a
  smaller state count need not reduce program bits.

No floating point or heuristic is used in any CA result.

## 5. Minimal witnesses and bounded exhaustive searches

### 5.1 Minimality facts

- `T=0`: no outputs are observed; every model uses 1 state, 0 entries, 0 bits.
- `T=1`: the phase clock word is `(0,)`, a singleton alphabet, so explicit
  clock, no-clock and layered state-bit/entry costs coincide exactly for every
  tested source (toggle, branch, chain2, rule 51).  No clock-port information
  or separation exists at horizon 1.
- `toggle_two_phase` at `T=2` is the minimal source/horizon where no-clock
  state bits exceed free-clock/explicit-phase state bits (1 vs 0); bounded
  brute force over all 1- and 2-state clocked candidates confirms minimum
  states 2 for constant clock and 1 for phase clock, with entry minima 2.
- `T=2` has no nonconstant-clock program-entry saving relative to layered
  tables: exhaustively over all 768 two-state, two-input, two-output sources
  and both canonical clock words `(0,0)`, `(0,1)`, `phase_entries_lt_layered =
  0`.  At `T=3` all 768 declarations have some nonconstant word with entries
  below the layered table; the minimal explicit-clock program-compression
  witness with one input is `chain_family(3)` (word `(0,0,1)`).
- Independent bounded brute force of all labeled clocked candidates (with
  explicit initial maps) matches the partition solver on: toggle `T=2`
  (18/4 machines), chain `T=3` (234/4), branch `T=2` (46,916/65,552),
  single-input `T=2` (682/516), bit-equal `T=2` constant (338,484; phase up to
  2 states no candidate), CA rule 51 `T=2` (65,552/256), CA rule 255 `w=2`
  `T=3` no 1-state candidate (256).  All bounded flags are false; no
  sampling.

### 5.2 Bounded CA scans

- **Open CA blocks (`scan_open_ca_blocks`):** all 256 rules, widths 1
  (`T=2,3,4`) and 2 (`T=2,3`), five observations
  (`pair,left,right,parity,none`), initial sets `(0,)` and `(0,1)`: 12,800
  exact declarations.  1,203 have a free-vs-stationary gap, with maximum bit
  gap 1 and state gap 2.  Distribution by `(q,N,b_free,b_stat)`:
  `q=1,N=1` 4,632; `q=1,N=2` 287; `q=2,N=2` 5,783; `q=2,N=3` 640;
  `q=2,N=4` 47; `q=3,N=3` 221; `q=3,N=4` 229; `q=4,N=4` 961.
  Phase-clock recovery on all 1,203 gap rows: 1,203/1,203 state count = `q`,
  1,203/1,203 entries = layered entries, 1,203/1,203 trace verification valid;
  974 have phase state bits below no-clock state bits and 592 have phase
  program bits below no-clock program bits.
- **Autonomous rings (`scan_ring_ca_blocks`):** N=1,2, all 256 rules,
  `T=2,3`, five observations (`full,parity,site0,ends,none`): 5,120 exact
  declarations, **0 gaps** (distribution `q=N=1` 1,024; `2` 2,688; `3` 224;
  `4` 1,184).  For input-free deterministic rings the residual class count is
  nonincreasing in layer and time-invariant and layered optima tested coincide;
  this is a finite negative result, not a general theorem for larger rings.
- **Model separation scans (`model_separation_scan_two_state`):** all 768
  two-state, two-input, two-output, all nonempty `S0` declarations at `T=2`
  and `T=3`, each with all canonical clock words (2 at `T=2`, 5 at `T=3`):
  768/768 bounds hold, constant equals Round-6 `N_T`, phase state count
  equals free `q`, phase entries equal layered entries; phase state bits are
  below constant in 96 (`T=2`) and 48 (`T=3`) declarations.

## 6. Composition, feedback and quiescence evidence

- **Cascade:** `chain2 >> converter` (horizon 3): 1 trace check (singleton
  data alphabet), 0 mismatches, cascade states 4, quiescent states `(1,1)`,
  quiescence preserved; composition layered counts `[1,1,1,1]`, composition
  no-clock 2 states/1 bit/2 entries.  `branch >> converter` (horizon 2):
  4 trace checks, 0 mismatches, cascade states 6, quiescent states `(1,1)`,
  `(2,1)`, quiescence preserved; composition layered `[1,1,1]`, no-clock 3
  states/2 bits/6 entries.
- **Clocked cascade:** phase clock `(0,1)` with left `chain2` and right
  converter; both minimal clocked components have 1 state; cascade has 1
  state, 1 trace check, 0 mismatches, product bound holds, both recoveries
  valid.
- **Feedback:** transparent probe environments around toggle and branch give
  5 trace checks, 0 mismatches, coupled sizes 2 and 3, quiescent states
  `(1,0),(2,0)` for branch.  Stateful previous-output feedback on toggle gives
  coupled trace `0,1,0,1` matching the independent step-by-step trace.  Quiet
  environment around `chain2` reaches joint quiescent `(1,1)` at index 1,
  output trace `0,1,1,1`, declared quiescent equals all intrinsic quiescent.
  Clocked feedback with branch phase-clock `(0,1)` and clock-exporting
  environment: 4 trace checks, 0 mismatches, region recovery valid, coupled
  4 states.
- **Feedback closed-loop cost:** stateful toggle loop at `T=3` has layered
  `[1,1,1,1]` (0 bits, 3 entries), no-clock 2 states (1 bit, 2 entries),
  valid exact trace replacement — feedback semantics and cost accounting
  compose as declared.

## 7. Negative results and scope limits

- Explicit clock ports do not universally reduce cost: `bit_equal` and
  `split_residual_q_achieved` have larger program bits under phase clock than
  no-clock, and full-table clocked machines are larger when unreachable
  state-clock slots are charged.
- Ring CA scan found zero free-vs-stationary gaps for N<=2, T<=3.
- The bounded open-block scan does not claim that every rule/width/horizon has
  a gap; 1,203 of 12,800 declarations do under these initial/observation
  choices.
- Program bits use an explicit fixed-width per-entry encoding
  (`state_bits + output_bits`); counting transition and output tables
  separately, decision-tree program compression, or different header/format
  constants would change absolute program bits by declared conventions, while
  the exact entry counts and state counts are reported independently.
- Strict quiescence requires constant output over all clock symbols; a
  phase-clock machine whose output depends on the active phase generally has
  no strict quiescent state (e.g. toggle/branch phase machines report 0).
  Protocol-relative terminal quiescence, a dedicated idle/halt clock symbol,
  and blocked-event quiescence for arbitrary interfaces are not modeled beyond
  the declared strict semantics.
- The clock-port cost is reported as alphabet/stream information and a
  canonical phase generator separately from region state/program bits; no
  weighted scalar exchange rate between clock bits, state bits and program
  bits is asserted.
- Feedback environments are deterministic total; stochastic or
  nondeterministic environments and partial-observation replacement are
  outside this lane.
- Searches are bounded to the listed families; solver node budget is 500,000
  for witnesses and 100,000–200,000 in scans (all complete here), and brute
  force is capped where stated.  Larger widths/horizons or different initial
  sets could produce larger gaps or additional tradeoffs; the phase-clock
  recovery construction and lower bounds are general for the declared finite
  deterministic model.

## 8. Reproduce

```
python3 -m experiments.round7_clockfree_models.run_all
python3 -m pytest -q tests/test_round7_clockfree_models.py
```

`run_all` writes deterministic `results.json` and `manifest.json` with
SHA-256 hashes of the results and all source files.  Tests: 18 exact tests.
