# Round-9 lane W1 `renorm-model` — canonical model and exact reference primitives

Owner: `round9-renorm-model` (`experiments/round9_renorm_model/`,
`tests/test_round9_renorm_model.py`).  Status labels: **proved**,
**independently reproduced**, **numerically supported**, **conjectural**,
**refuted**.  This is a scoping/model milestone: it defines the Round-9
mathematical model, its exact cost tuple, and exact reference primitives with
small exact checks.  It makes **no frontier theorem or asymptotic claim**;
every finite scan below is supporting evidence only.

## 1. Deterministic Mealy machine interface

A machine is `M = (Σ_I, Σ_O, S, δ, λ, S_0)` with finite nonempty declared
input alphabet `Σ_I`, declared output alphabet `Σ_O`, nonempty finite state set
`S`, total deterministic transition `δ: S×Σ_I→S`, total deterministic output
`λ: S×Σ_I→Σ_O`, and nonempty declared initial-state set `S_0 ⊆ S`.  No clock
is implicit.  `MealyMachine.meta` records declared interface widths and
construction provenance; `validate_mealy` enforces totality, completeness,
alphabet membership, and initial-set containment.

## 2. Behavioral equivalence, minimal quotient, and cost tuple

### 2.1 Exact equivalence and quotient

- **Time-invariant behavioral equivalence** `s ~ s'` holds iff every finite
  input word produces the same output trace from `s` and `s'`.  It is computed
  exactly by partition refinement (`refinement_partition`), starting from the
  universal partition and refining by
  `(λ(s,u), class(δ(s,u)))_{u∈Σ_I}` until the class count stabilizes.  For a
  `q`-state Mealy machine every inequivalent state pair is separated by a word
  of length at most `q-1`, so `behavioral_equivalence_brute` over all words up
  to `q-1` is an independent exact reference for tiny machines.
- `minimize_mealy(M, restrict_reachable=True)` returns the minimal
  deterministic realization of the declared initial behavior: restrict to
  states reachable from `S_0`, then quotient by `~`.  With
  `restrict_reachable=False` it quotients the whole declared state set (an
  upper bound used for comparison).  Quotient well-definedness on transitions
  and outputs is checked over every class member, and idempotence and
  behavior-preserving replay are checked exactly.
- **Finite-horizon equivalence** `E_h` (`finite_horizon_partitions`) is the
  exact one-shot relation for a region of `h` transitions with optional
  terminal observation `g`: `E_0` compares `g`; `E_h` compares, for every
  input symbol, the emitted output symbol and the `E_{h-1}`-class of the
  successor.  This is exact over all input words without enumerating them.
  `E_h` need not be a congruence for a time-invariant machine (and is not for
  `next_edge` with a current-edge terminal observation); therefore the layered
  one-shot realization cost and the time-invariant `~`-quotient cost are
  reported separately.
- For all-rows declarations, `current_edge` output, and terminal edge
  included, `E_h` refines `E_{h-1}` and the layered peak state bits equal the
  `E_T` class bits on all rows; this is checked on all 256 rules, widths 1–4,
  horizons 0–2 (`layered_equals_horizon_checks = 3072`, 0 failures).

### 2.2 Cost tuple and clock conventions

`machine_cost` reports the following **separate** fields (never silently
collapsed):

- `state_count = q`, `state_bits = ceil(log2 q)` (0 for `q=1`);
- declared input/output alphabet sizes and symbol bits, effective emitted
  output symbols/bits, `interface_bits_per_step`, `interface_bits_per_symbol`;
- `transition_entries = output_entries = q·|Σ_I|`, `table_entries = 2q·|Σ_I|`;
- `program_bits` under the declared dense-table/direct-port-symbol encoding
  `PROGRAM_ENCODING` (`transition_entries·state_bits +
  output_entries·declared_output_symbol_bits`), plus `encoder_bits` (0 for
  declared identity wiring, parameterizable and always charged separately);
- `initial_set_size`, `initial_pointer_bits = ceil(log2 |S_0|)`;
- `clock_period`, `clock_phase_bits = 0` if time-invariant (`clock_period`
  `None`) else `ceil(log2 clock_period)`, with the explicit convention
  `CLOCK_CONVENTION`.

For the **layered finite-horizon** realization (Round-7 convention), per level
`t=0..T` let `q_t` be the number of `E_{T-t}`-classes on the exact-depth
reachable set `Reach_t(S_0)`.  Then
`layered_state_count = max_t q_t`, `layered_state_bits = ceil(log2 max_t q_t)`,
`layered_used_program_entries = Σ_{t<T} q_t·|Σ_I|`,
`layered_program_bits = layered_used_program_entries·(layered_state_bits +
declared_output_symbol_bits)`, `layered_full_table_entries = max_t q_t·|Σ_I|·max(T,1)`.
The free/layered baseline charges **0** clock bits by definition; an explicit
phase clock is charged separately as `clock_explicit_phase_stream_bits =
T·ceil(log2 max(T,1))` and `clock_explicit_phase_generator_state_bits =
ceil(log2 max(T,1))`.

## 3. CA block transducer

`ca_block_transducer(rule, w, boundary_model, initial_states, output_convention)`
with the shared convention `f_R(l,c,h) = (R >> (4·l + 2·c + h)) & 1`, integer
state bit `i` = cell `i`, cell 0 leftmost = LSB, and:

- `port`: `u=(u_L,u_R)∈{0,1}^2`, `x_{-1}=u_L`, `x_w=u_R`; declared input bits 2;
- `open`: fixed zero ports, null input symbol; declared input bits 0;
- `ring`: ends connected `x_{-1}=x_{w-1}`, `x_w=x_0` (for `w=1` neighbourhood
  `(b,b,b)`); null input symbol; declared input bits 0;
- output conventions `current_edge` (default: `y_t=(x_{t,0},x_{t,w-1})`,
  ignores input) and `next_edge` (edge pair after transition); declared output
  port bits 2 for all models (for `w=1` both output ports carry the same bit,
  so the emitted output image has 2 symbols, reported separately from the
  declared 2-bit interface);
- initial-state declarations: `"all"` (all `2^w` rows, default), `"zero"`
  (background-zero singleton `{0}`), integer singleton, or explicit iterable.
  Reachability from the declared initial set is part of the minimal-realization
  cost; e.g. rule 0 with background zero collapses to 1 state while the
  all-rows quotient has 4 states for `w≥2`.

## 4. Composition, coarse-graining, temporal cascade, frame shift contracts

- **Spatial gluing** (`spatial_glue(m1,m2)`): for two port CA blocks with
  canonical port input/output pairs and standard state encoding, identify the
  left block's right external input with the right block's leftmost cell and
  the right block's left external input with the left block's rightmost cell
  (internal feedback).  Composite state is `s1 | (s2 << w1)`; composite input
  is the outer pair `(u_L,u_R)`; composite output is the outer pair `(left
  output of m1, right output of m2)`; composite initial set is the product.
  For equal rules and output conventions this equals
  `ca_block_transducer(rule, w1+w2, "port")`; heterogeneous rules are also
  defined and independently row-simulated.  Open/ring/non-CA components are
  rejected by contract.  Merging `w → 2w` followed by `minimize_mealy` is one
  spatial CRG step (`coarse_grain_spatial`).
- **Temporal cascade** (`temporal_cascade(m1,m2)`): requires identical shared
  state label set (the cross-section passed between time slabs) and nonempty
  initial-set intersection; composite input/output symbols are pairs
  `(u1,u2)`/`(o1,o2)` with `m1` acting first.  `ca_block_slab_transducer`
  time-blocks `T` physical steps into one slab symbol (input word of length
  `T`, output trace of length `T`, optional terminal edge pair); slab inputs
  are capped at `SLAB_INPUT_ALPHABET_CAP = 4096`.  Cascading slabs `T1` then
  `T2` and flattening nested symbols equals the `T1+T2` slab.  Minimizing a
  slab is one temporal CRG step (`coarse_grain_temporal`); the CRG iteration is
  declared as `compose -> minimize` at increasing scale.
- **Frame shift** (`frame_shift_transducer`): declared moving region
  `R_t = [a+v·t, b+v·t)` of width `w` for integer velocity `v`.  The causal
  cone of `R_{t+1}` from time `t` has `w+2` sites; for `v>0` the transducer
  consumes `v+1` incoming leading bits on the right, for `v<0` `|v|+1` on the
  left (declared spatial order), and for `v=0` it is exactly
  `ca_block_transducer(..., "port")`.  Output is the current or next moving
  window edge pair.  This is a frame/port contract; it charges incoming port
  bits, not translation energy.  Exact replay against a wide open-boundary
  direct line simulation validates the moving-window update for `v≠0`.

## 5. Hypotheses H1–H5: exact measurement definitions

The table in `core.HYPOTHESIS_DEFINITIONS` fixes, for each hypothesis, the
exact cost coordinates, scaling schedule convention `(k, w_k, T_k)` (default
dyadic `w_k=2^k`), and measurement expression:

| Label | Name | Exact measurement definition (summary) |
|---|---|---|
| H1 | constant | exact sequence `state_bits(k)` on the declared schedule; asymptotic claim would be bounded above by a constant. Finite-window proxy: spread `max-min`. |
| H2 | logarithmic | exact rationals `state_bits(k)/log2(w_k)` for dyadic widths (`state_bits(k)/k`); asymptotic claim would be bounded above and below by positive constants. |
| H3 | boundary-proportional | exact rationals `state_bits(k)/boundary_bits(k)` with `boundary_bits(k)=T_k·interface_bits_per_step + (2 if terminal edge)`. |
| H4 | rapid/full-state | exact rationals `state_bits(k)/w_k∈[0,1]` and `state_count(k)=2^{state_bits(k)}`; asymptotic rapid/full-state iff `liminf state_bits(k)/w_k>0`. |
| H5 | recursive summary | exact scale-normalized profile `P_k` of Fractions (`state_bits/w`, `state_bits/k`, `state_bits/boundary_bits`, `program_bits/w`, `program_bits/boundary_bits`); recurrence measured by `P_{k+1}==P_k` (necessary-condition cost-profile proxy; full quotient-transducer isomorphism under a declared rescaling map is left to sibling lanes). |

`hypothesis_measurement_rows` and `hypothesis_finite_window_summary` output
exact rational sequences and equality booleans only; **no asymptotic
hypothesis is proved or refuted from a finite window**.

## 6. Exact evidence in `data/results.json`

All checks are exact integer/GF(2)/Boolean/Fraction arithmetic, deterministic,
and finished with zero failures (see `totals`):

- **Tiny Mealy validation:** exhaustive 256 machines (`q=2`, input size 2,
  output size 2) and 216 machines (`q=3`, input size 1, output size 2),
  plus 250 deterministic seeded random machines (seed `20240909`); refinement
  matches brute residual-behavior equivalence (`q-1` word bound) with 0
  failures.  Quotient replay checks: 3482 with 0 failures; minimization
  idempotence: 76 with 0 failures.
- **CA blocks:** 48 canonical ECA convention checks; 12288 block builds over
  all 256 rules, widths 1–4, all three boundary models, both output
  conventions, both initial declarations (`all`, `zero`), 0 failures;
  3072 time-invariant quotient checks (all rules, widths 1–4, all boundary
  models, `current_edge`, all rows) with idempotence/replay 0 failures;
  3072 bounded finite-horizon scans (`T=0..2`) with `layered_state_bits ==
  horizon_state_bits_all` 0 failures.  Exact witnesses include rule 0/204
  all-rows `w=4` quotient 4 states (2 bits) versus rule 0 background-zero
  quotient 1 state (0 bits), and rule 110 all-rows `w=4` quotient 16 states
  (4 bits).
- **Baseline cross-check:** for all 16 affine rules, widths 1–4, horizons
  0–3, `E_T` class counts equal `2^{formula_rank}` from
  `experiments/round9_coord_horizon/core.py` (256 checks, 0 failures).
- **Composition contracts:** spatial gluing equals direct merged block in 1536
  checks; heterogeneous gluing row simulation 11520 checks; background-zero
  glue initial sets 24 checks; slab temporal cascade flattening 80640 checks;
  spatial coarse-graining/merge 816 checks; temporal coarse-graining 144
  checks; frame-shift identity (`v=0`) 1024 checks; frame-shift direct-line
  replay 6080 checks; all 0 failures.
- **Hypotheses measurements:** exact rows for 12 selected rules × 3 declared
  schedules (132 rows) with normalized Fraction profiles; bounded supporting
  scan of all 256 rules on schedule `w=1,2, T=1` (512 rows).  These are
  finite supporting data only.

## 7. Limitations and open risks

- No asymptotic statement is made; finite windows and bounded scans are not
  proofs of H1–H5 regimes or universality classes.
- The finite-horizon `E_h` relation is exact for the declared one-shot region
  interface but is not generally a congruence; do not use it as a time-invariant
  transition quotient without the separate `minimize_mealy` construction.
- Cost coordinates are intentionally separate; any scalarization would be a
  new declared convention and must not be presented as canonical.  Clock/phase
  bits and encoder bits are charged separately and are zero only by their
  declared conventions.
- Spatial gluing and frame shifts are defined for the declared CA port
  contracts; general arbitrary transducers, ring/open gluing, time-blocking
  alphabets above the cap, and non-radius-one/other lattices are out of scope
  here.
- H5's cost-profile recurrence is only a necessary-condition proxy; full
  effective-transducer recurrence/isomorphism under a declared rescaling map
  is left to sibling lanes.
- Tiny-machine brute validation is exhaustive only for the stated small
  alphabets/sizes plus deterministic seeded samples; the partition-refinement
  theorem itself is standard and the finite scans are supporting evidence.

## 8. Next step

Sibling lanes can import `experiments.round9_renorm_model.core` as the shared
model: W2 can use `minimize_mealy`, `spatial_glue`, `temporal_cascade` for
quotient/composition algebra; W3/W4 can use `finite_horizon_region_analysis`,
`ca_block_slab_transducer`, and `hypothesis_measurement_rows` for additive and
nonlinear CRG scans; W5 can use `frame_shift_transducer` and the frame/shift
replay check; W6–W8 can use `MealyMachine`/`minimize_mealy`/cost helpers for
object transducers.  Independent adversarial audit of the cost conventions and
finite checks remains mandatory before synthesis.
