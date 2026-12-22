# Round-9 lane `round9_renorm_frame` — frame transformations, covariance and non-invariance

Status labels used here: **proved** (structural proof stated below plus exact finite
checks; exact finite checks are supporting evidence, not a proof of asymptotics),
**refuted** (explicit finite exact witness where stated), **conjectural** (not used).
All arithmetic is exact integer / GF(2); no floating point, no SVD, no random seed.

Reproduce:

```
python3 -m experiments.round9_renorm_frame.run_all   # writes data/results.json + manifest.json
python3 -m pytest tests/test_round9_renorm_frame.py -q
```

`manifest.json` records `results_sha256` for `data/results.json` and `source_sha256`
for every owned source file including the test file.

## 1. Model conventions (declared)

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`, GF(2).
- Width-`w` block transducer (`w>=1`): state `x in {0,1}^w`, bit `i` is cell `i`
  (bit `0` leftmost). All initial rows `x` are allowed (initial set `all_rows`).
- Boundary model: **port boundary**; external boundary bits are arbitrary per-step
  input symbols (for the lab frame the two cells at positions `-1` and `w`). Ring
  simulations use periodic boundaries and are kept separate. No background row and
  no excluded initial state is used anywhere in this lane.
- Lab transition: `x'_{i} = f_R(x_{i-1}, x_i, x_{i+1})` with the external bits read
  at positions outside `[0,w-1]`. A boosted/frame-`v` transition reads stencil
  offsets `{v-1, v, v+1}` (Section 3.3).
- Output convention: current edge pair `y_t = (x_{t,0}, x_{t,w-1})`, encoded as
  integer `2*x_{t,0} + x_{t,w-1}` (for `w=1` both ports carry the same bit, so the
  realised alphabet has size 2). Timing is Moore-like inside a Mealy table: at time
  `t` the machine emits `y_t = lambda(x_t)` and then applies input `u_t` to reach
  `x_{t+1} = delta(x_t, u_t)`. Explicit frame-`v` input bit order: bit `k` of the
  input symbol is the external cell at position `ext_positions(w,v)[k]` (ascending
  spatial position).
- Behavioral quotient: Myhill–Nerode / Mealy partition refinement over all states
  (all states initial) and all input streams; `q` is the number of classes. For a
  finite horizon `h`, `equiv_h` keeps states with equal output sequences for all
  input words of length `h`; `q_h` is the number of `equiv_h` classes.
- Every frame transformation is declared explicitly: the induced machine and the
  cost vector both change as stated; no transformation is silently treated as free.

## 2. Cost vector (declared units, never collapsed)

`cost_vector(machine)` reports:

| field | definition |
|---|---|
| `q` | minimal states of the realization |
| `state_bits` | `ceil(log2 q)` |
| `input_alphabet_size` | `|U|` symbols per step (or per coarse block) |
| `input_bits` | declared interface bits per input symbol |
| `output_alphabet_size` | `|Y|` declared output symbols |
| `output_bits` | declared interface bits per output symbol |
| `transition_entries` | `q * |U|` |
| `output_entries` | `q * |U|` (one output symbol per state/input entry) |
| `program_bits` | `transition_entries*max(1,state_bits) + output_entries*ceil(log2|Y|)` (declared address encoding) |
| `interface_bits_step` | `input_bits + output_bits` |
| `clock_bits` | explicit phase bits supplied (0 if none; `ceil(log2 tau)` for stacked blocking) |
| `encoder_table_bits` | declared fine-to-coarse/observation encoder bits (0 for identity encoding) |

Boost rows additionally report the declared wiring charge
`moving_port_shift_ops_step = |v|` when the shifting charge is enabled; it is a
separate entry and is not a claim about physical energy.

## 3. Frame transformations and exact results

### 3.1 Time-origin shift `t -> t - s`

- Exact positive result: for a **time-invariant** machine (`delta, lambda` independent
  of absolute time), `T_s` acts as the identity on the transition/output maps, hence
  on the Myhill–Nerode quotient and on the canonical minimal table. Finite check
  `myhill_nerode_horizon_stabilization`: 768 cases (all 256 rules, `w=1,2,3`), `q_h`
  at `h = n_states` equals the full Myhill–Nerode `q`, 0 failures. Stacked time
  blocking (a time rescaling of the same dynamics) preserves `q` in 2304 checks
  (`blocked_invariance_scan`: all 256 rules, `w=1,2,3`, `tau=1,2,3`), 0 failures.
- Non-invariance when the **time-invariance hypothesis is dropped**: explicit 2-state
  Mealy witness `time_varying_witness` (identity transitions, output `q` at absolute
  `t=0` and `0` afterwards): at origin 0 `q=2` (signatures `(0,0)` and `(1,0)`); at
  origin 1 `q=1` (both `(0,0)`). Exact CA-block witness
  `ca_time_varying_origin_shift`: periodically driven width-3 block with schedule
  `(Rule 90, Rule 0)`; at phase 0 the initial rows give 8 classes, at phase 1 they
  give 4 classes (expanded phase machine `q=12`).

### 3.2 Spatial mirror / reflection

- Mirror rule: `M(R)(l,c,h) = R(h,c,l)`. Exact enumeration of all 256 rules
  (`mirror_classification`): **64 symmetric rules** and **96 mirror pairs** (192
  asymmetric rules). Named pairs: `60 <-> 102`, `170 <-> 240`, `30 <-> 86`;
  symmetric examples include `0, 15, 51, 90, 150, 204, 255`.
- Exact isomorphism (Lemma 2): state reversal `rho(x)_i = x_{w-1-i}`, input swap
  `sigma(u_L,u_R)=(u_R,u_L)`, output swap `tau(y_L,y_R)=(y_R,y_L)` satisfy
  `delta_{M(R)}(rho(x), sigma(u)) = rho(delta_R(x,u))` and
  `lambda_{M(R)}(rho(x)) = tau(lambda_R(x))`. Exact check
  `mirror_isomorphism_scan`: 1024 morphism checks (all 256 rules, `w=1..4`) and
  1024 minimal-quotient count checks, 0 failures. Ring covariance
  `ring_mirror_covariance`: 10240 checks (all 256 rules, `n=3,4,5`), 0 failures.
- Non-invariance at fixed port labels for asymmetric rules: Rule 60 vs Rule 102 on the
  3-ring, `config=1`: `y_60 = 3`, `y_102 = 5` (`rule60_vs_102_fixed_frame_witness`).
  Mirroring swaps the port roles; all declared cost entries are unchanged
  (`cost_after_mirror`), and the minimal quotient is isomorphic.

### 3.3 Galilean boost `(i,t) -> (i - v t, t)`

Discrete lattice velocity `v in Z` (declared: non-integer boosts do not preserve the
lattice without interpolation and are not claimed).

- Exact covariance (Lemma 3): define `z_{i',t} = x_{i' + v t, t}`. Then
  `z_{i',t+1} = f_R(z_{i'+v-1,t}, z_{i'+v,t}, z_{i'+v+1,t}) = (F_R z_t)_{i'+v}`.
  That is, the boosted update is the lab update followed by the fixed output spatial
  shift `T_v`: `(T_v y)_i = y_{i+v}`. Exact ring check `ring_boost_covariance`:
  30720 checks (all 256 rules, `n=5,7`, `v in {-2,-1,0,1,2}`, 3 initial configs,
  4 steps), 0 failures.
- Radius / expanded neighborhood: the stencil has offsets `{v-1, v, v+1}` (span 3
  cells in every frame), but relative to the output site its radius is
  `r(v) = max(|v-1|, |v+1|) = 1` if `v=0`, and `|v|+1` if `v != 0`. Thus a
  non-zero boost is not a centred radius-1 ECA in fixed output coordinates unless the
  local rule ignores the out-of-range inputs. Exact classification
  `boost_standard_rule_scan` (all 256 rules):
  - `|v|=0`: 256 rules expressible (all); 64 satisfy `boost_v(R)=M(R)` (symmetric).
  - `|v|=1`: 16 rules expressible; 8 satisfy `boost_v(R)=M(R)` (for `v=1`:
    `{0,3,60,63,192,195,252,255}`; for `v=-1`: `{0,17,102,119,136,153,238,255}`).
  - `|v|=2`: 4 rules expressible; 4 satisfy `boost_v(R)=M(R)` (`v=2`:
    `{0,15,240,255}`; `v=-2`: `{0,85,170,255}`).
  - `|v|>=3`: only constants `0, 255` expressible.
- Rule 60 vs mirrored rule: `boost_{+1}(Rule 60) = Rule 102 = M(Rule 60)` exactly
  (`rule60_boost_equals_102`: 896 ring checks, 0 failures; also truth-table check in
  `boost_standard_rule_scan["1"]["rule60_maps_to"] = 102`). General `v=1` mapping:
  `R` must ignore `h` and `R'(l,c,h)=R(c,h,0)`; `v=-1`: `R` ignores `l` and
  `R'(l,c,h)=R(0,l,c)`; `v=2`: `R` depends only on `l`, `R'(l,c,h)=R(0,0,h)`;
  `v=-2`: `R` depends only on `h`, `R'(l,c,h)=R(0,0,l)`.
- Finite-region boundary motion and induced transducer: a boosted region fixed at
  `i' in [a,b]` is lab `[a+v t, b+v t] x [0,T)`. The lab time-0 dependency cone of
  the time-`(T-1)` slice is
  `[a + (v-1)(T-1), b + (v+1)(T-1)]`, of width `w + 2(T-1)` (independent of `v`)
  and shifted by `v(T-1)` relative to `v=0`. In boosted coordinates the state window
  stays width `w`; the external cells read by the stencil are
  `E(v) = {-1, w}` for `v=0`, `{w,...,w+v}` (`v+1` bits, all on the trailing side)
  for `v>=1`, and `{v-1,...,-1}` (`|v|+1` bits) for `v<=-1`. Hence
  `|E(v)| = 2` if `v=0`, else `|v|+1`, and with 2 output port bits
  `interface_bits_step = 4 + max(0, |v|-1)`. Exact moving-window simulation
  `boost_transducer_simulation`: 3360 checks (7 rules, `w=2,3`, `v in {-2..2}`,
  11-ring lab, moving extractor), 0 failures.
- Non-invariance of the minimal state count under boost: exact scan
  `boost_state_count_scan` (256 rules, `w=2,3`, `v in {-2,-1,0,1,2}`, 2560
  minimizations) finds **444 cases** where the boosted moving-window transducer's
  minimal `q` differs from `v=0`. Exact witness Rule 90, `w=3`:
  `v=0 -> q=8`, `v=1 -> q=4`, `v=-1 -> q=4`, `v=+2 -> q=8` with 3 external bits
  (`interface_bits_step=5`, `input_alphabet_size=8`). Mirroring is not the same as
  boosting: e.g. Rule 90 is mirror-symmetric (`M(90)=90`) yet
  `boost_{+1}(90)` is not a centred radius-1 ECA (`boost_standard_rule_scan`).

### 3.4 Time blocking `tau` (coarse steps / stacked outputs)

- Construction `block_power(M, tau, stacked=True)`: state set unchanged; block input
  is a word of `tau` input symbols (`|U|^tau`); block output is the stacked word of
  the `tau` outputs emitted along the block; transition is `delta^tau`.
- Lemma 4(a), **stacked full outputs**: the Myhill–Nerode classes of `M^{[tau]}`
  equal those of `M`; `q` and `state_bits` are invariant. Proof: a fine
  distinguishing word of length `n` extends to a multiple of `tau` and the differing
  prefix appears inside the stacked block output; conversely any block word is a fine
  word of length a multiple of `tau`. Exact check `blocked_invariance_scan`: 2304
  cases, 0 failures.
- Finite-horizon scaling: `q^{[tau]}_k = q_{tau*k}` (blocked horizon `k` coarse
  steps equals fine horizon `tau*k`). Exact check
  `finite_horizon_time_block_check`: 2048 cases (256 rules, `w=2,3`,
  `tau=2,3`, `k=1,2`), 0 failures.
- Lemma 4(b), **cost tuple changes** (`cost_after_time_block`, verified against
  exact machine costs in `cost_transformation_check`, 140 checks, 0 failures):
  `q` unchanged; `|U| -> |U|^tau`; `transition_entries` and `output_entries`
  multiply by `|U|^{tau-1}` (`4^{tau-1}` for a 2-bit boundary input alphabet);
  `output_alphabet_size -> |Y|^tau`; `input_bits -> tau*2`, `output_bits -> tau*2`;
  `interface_bits_step -> 4*tau` per coarse step (same per fine step);
  `program_bits` changes as `q*|U|^tau*(max(1,state_bits) + ceil(log2|Y|^tau))`;
  explicit phase bits `clock_bits = ceil(log2 tau)` if the block step is executed by
  a fine sub-clock (declared; a clock-free coarse generator instead keeps
  `clock_bits=0` and pays the larger table).
- Non-invariance counterexample for **coarse-boundary (decimated) observation**:
  retaining only the first output of each block (`stacked=False`) can strictly reduce
  `q`. Scan `decimation_reduction_scan` (`tau=2`, 256 rules, `w=2,3`, 512 cases)
  finds **46 reductions**. Exact CA witness: Rule 90, `w=3`, `tau=2`: fine `q=8`,
  decimated `q=4`; Rule 60, `w=3`, `tau=2`: fine `q=8`, decimated `q=4`. Explicit
  time-invariant Mealy witness `decimation_mealy_witness`: 5 states, fine `q=3`,
  stacked `tau=2` `q=3`, decimated `tau=2` `q=2` (fine classes
  `[0,1,2,1,1]`, decimated classes `[0,0,1,0,0]`).

### 3.5 Spatial block coarse-graining `pi: {0,1}^w -> alphabet`

- Given `pi`, the `pi`-observed machine `M_pi` has the same transitions and output
  `pi(state)` (Moore output). Candidate maps in `pi_functions`: `center`, `parity`,
  `left_cell`, `right_cell`, `left_half_parity`, `right_half_parity`.
- Lemma 5: `pi` descends to the fine Myhill–Nerode quotient `Q/equiv` iff `pi` is
  constant on every `equiv`-class. If it is constant, coarse-graining commutes with
  minimization: `min(M_pi)` is isomorphic to minimizing `Q/equiv` with induced
  output `pi` (verified in `coarse_grain_commutation_when_constant`: 2910 checks,
  0 failures; commuting reduction examples e.g. Rule 0, `w=2`, `center`: `q 4 -> 2`).
  If `pi` is not constant on some class, "minimize then coarse-grain" is ill-defined
  (one minimal state maps to two alphabet values), while `M_pi` is still a
  well-defined deterministic machine with its own minimal quotient.
- Exact scan `coarse_grain_commutation_scan`: 4608 cases (256 rules × `w in {2,3,4}`
  × 6 maps): 4114 constant on fine classes, **494 non-constant** (non-commuting).
  Exact witness `coarse_grain_witness_rule0_w3_center`: Rule 0, `w=3`,
  `pi=center` values `[0,0,1,1,0,0,1,1]`; fine classes
  `[0,1,0,1,2,3,2,3]`, fine `q=4`; class 0 contains state 0 (`pi=0`) and state 2
  (`pi=1`), so the coarse-grain-after-minimize map is not well-defined; the
  coarse-observed machine has `q=2` with classes `[0,0,1,1,0,0,1,1]`.
- Cost change (`cost_after_coarse_grain`, verified in `cost_transformation_check`):
  `q -> q_pi`, `output_alphabet_size -> |A|`, `output_bits -> ceil(log2|A|)` when the
  coarse observation replaces the port output, transition/output entries
  `q_pi*|U|`, `program_bits` per declared formula, plus declared encoder table bits
  `q_encoder*ceil(log2|A|)` (`q_encoder = |Q_fine| = 2^w` when the fine-to-coarse
  state encoder is tabulated separately).

### 3.6 Observation maps `g: Q -> O`

- Any `g` defines an observed machine `M_g`; observation monotonicity: if `g` factors
  through `h` then every `equiv_h`-class is contained in an `equiv_g`-class, so
  `q_min(M_g) <= q_min(M_h)`. Exact check `observation_monotonicity_scan`: 512 cases
  (all rules, `w=2,3`; full-state injective observation refines the edge-pair
  observation), 0 failures.
- Mirror covariance with observations: observing the left port of rule `R` equals
  observing the right port of `M(R)`, because the mirror isomorphism swaps output
  ports. Time blocking with observation is either stacked (quotient preserved) or
  decimated (Section 3.4 counterexample). Boost changes the observed window: in the
  moving frame the observed ports are the edge cells of the moving window
  `[a+vt, b+vt]` (Section 3.3).

## 4. Lemmas with named hypotheses (short proofs)

- **Lemma 1 (time-origin shift).** *Hypotheses*: deterministic machine with
  transition/output maps independent of absolute time `t`; declared initial set
  unchanged by the shift (here `all_rows`). *Conclusion*: `T_s` induces the identity
  on the behavior function, hence on the Myhill–Nerode quotient and every cost entry
  of the minimal realization. *Proof*: by induction on input-word length, output
  sequences and states at time `t+s` equal those at time `t` shifted by `s`; the
  defining equivalence relation is over all input words and is independent of `s`.
  Dropping time-invariance makes `lambda_t` depend on `t`; then `equiv` can change
  (explicit witnesses in Section 3.1).
- **Lemma 2 (mirror covariance).** *Hypotheses*: radius-1 GF(2) CA, port boundary
  with swapped external positions, width `w`, all initial rows. *Conclusion*: the
  morphism `(rho, sigma, tau)` of Section 3.2 maps the transducer of `R` onto the
  transducer of `M(R)`; minimal quotients are isomorphic and cost entries are
  invariant except port labels. *Proof*: evaluate
  `f_{M(R)}(l,c,h)=f_R(h,c,l)` at the reflected neighborhood
  `(x_{w-(i)-1-1}, x_{w-1-i}, x_{w-1-i+1})`; reversal turns left/right stencil
  inputs into each other and commutes with the transition.
- **Lemma 3 (Galilean boost covariance).** *Hypotheses*: integer `v`; radius-1
  translation-invariant rule on `Z` or a periodic ring (no spatial boundary);
  exact global time coordinate. *Conclusion*:
  `z_{i',t}=x_{i'+vt,t}` obeys
  `z_{i',t+1}=f_R(z_{i'+v-1,t},z_{i'+v,t},z_{i'+v+1,t})`; on a ring the map is an
  invertible relabelling of space-time. *Proof*: substitute
  `i = i'+v(t+1)` into the lab update at `(i,t+1)` and use
  `x_{i'+v(t+1) +/-1,t} = z_{i'+v +/-1,t}`. For a finite moving region the same
  computation gives the stencil, the external bit set `E(v)`, and the time-0
  dependency cone of Section 3.3. Dropping the boundary-free/centred-output
  hypothesis gives non-invariance: std radius-1 `q_min` changes under boost in 444
  cases and `boost_{+1}(Rule 60) = M(Rule 60) = Rule 102`.
- **Lemma 4 (time blocking).** *Hypotheses*: deterministic Mealy/Moore machine, all
  states initial, full stacked block outputs, block inputs range over all words of
  length `tau`. *Conclusion*: `equiv` for `M^{[tau]}` equals `equiv` for `M`; `q` is
  invariant; the cost tuple changes exactly as in Section 3.4; for finite horizons
  `q^{[tau]}_k = q_{tau*k}`. *Proof*: a fine distinguishing word of length `n`
  extends to a multiple `k*tau` and the distinguishing prefix is part of the stacked
  output; conversely each block word is an arbitrary fine word of length `tau*k`.
  Replacing stacked outputs by a decimated coarse-boundary observation breaks the
  hypothesis and reduces `q` (Rule 90 `w=3`, `tau=2`: `8 -> 4`).
- **Lemma 5 (spatial coarse-graining).** *Hypotheses*: deterministic machine with
  all states initial, state map `pi: Q -> A`, observation output `pi(state)`.
  *Conclusion*: `pi` descends to `Q/equiv` iff it is constant on `equiv`-classes;
  when constant, `min(M_pi)` and the minimization of `Q/equiv` with induced `pi`
  output are isomorphic. *Proof*: `pi` descends iff the relation `equiv` refines the
  kernel of `pi`; then output `pi` is well-defined on classes, and two classes are
  `equiv_pi`-equivalent iff they are `equiv`-equivalent under the fine output after
  quotienting (the quotient of the quotient is the quotient by the join). Without
  constancy the composition order is ill-defined (Rule 0 `w=3`, `center`).
- **Lemma 6 (observation monotonicity).** *Hypotheses*: `g = h' o h` for maps
  `h, h'`. *Conclusion*: `equiv_h` refines `equiv_g`, so `q_min(M_g) <= q_min(M_h)`.
  *Proof*: equal `h`-output streams for all input words imply equal `g`-output
  streams.

## 5. Non-invariance counterexamples (exact witnesses)

| claim refuted | witness | exact values |
|---|---|---|
| time-origin shift leaves quotient invariant for all machines | 2-state Mealy (`time_varying_witness`); periodic CA schedule `(90,0)` | `q: 2 -> 1`; CA `q: 8 -> 4` |
| mirror leaves the fixed-frame rule unchanged | Rule 60 vs Rule 102 on 3-ring at `config=1` | `y_60=3`, `y_102=5` |
| Galilean boost leaves the centred radius-1 rule / minimal state count unchanged | Rule 60 `v=1`: `boost(60)=102=M(60)`; Rule 90 `w=3`: `q(v=0)=8`, `q(v=-1)=4`, `q(v=1)=4` | exact; 444/2560 scan cases differ |
| time blocking leaves minimal state count invariant under coarse-boundary observation | Rule 90 `w=3`, `tau=2`; Mealy `decimation_mealy_witness` | `8 -> 4`; `3 -> 2` |
| spatial coarse-graining commutes with minimization | Rule 0 `w=3`, `pi=center` | fine `q=4`, class 0 has `pi=0,1`, `M_pi q=2`; 494/4608 scan cases non-constant |

## 6. Exact cost transformation rules (verified against computed machine costs)

`cost_transformation_check`: 140 cases (rules `0,60,90,102,170`, `w=2,3`,
`v=-2..2`, `tau=2,3`, all 6 `pi` maps), 0 failures.

| transform | `q` | `|U|` | `|Y|` | `input_bits` | `output_bits` | entries | `program_bits` | `interface_bits_step` | `clock_bits` | `encoder_table_bits` |
|---|---|---|---|---|---|---|---|---|---|---|
| time-origin shift (time-invariant) | same | same | same | same | same | same | same | same | same | same |
| mirror `R -> M(R)` | same | same | same | same | same | same | same | same | same | same |
| boost `v` (moving window) | exact `q_boosted` (may change) | `2^{|E(v)|}`, `|E(v)|=2` if `v=0` else `|v|+1` | same | `|E(v)|` | same | `q_boosted*|U'|` | per formula | `4+max(0,|v|-1)` | 0 | 0; wiring charge `|v|` separate |
| time blocking `tau` stacked | same | `|U|^tau` | `|Y|^tau` | `tau*in_bits` | `tau*out_bits` | `q*|U|^tau` | per formula | `tau*interface` per coarse step | `ceil(log2 tau)` (phase counter declared) | 0 |
| coarse-grain `pi` | `q_pi` | same | `|A|` | same | `ceil(log2|A|)` | `q_pi*|U|` | per formula | `in_bits+out_bits'` | 0 | `q_encoder*ceil(log2|A|)` |

## 7. Finite-check summary (all exact; `data/results.json`)

| check | checks | failures |
|---|---|---|
| `mirror_isomorphism_scan` (raw morphism / minimal quotient) | 1024 / 1024 | 0 / 0 |
| `myhill_nerode_horizon_stabilization` | 768 | 0 |
| `ring_mirror_covariance` | 10240 | 0 |
| `ring_boost_covariance` | 30720 | 0 |
| `rule60_boost_equals_102` | 896 | 0 |
| `boost_transducer_simulation` | 3360 | 0 |
| `blocked_invariance_scan` | 2304 | 0 |
| `finite_horizon_time_block_check` | 2048 | 0 |
| `cost_transformation_check` | 140 | 0 |
| `coarse_grain_commutation_when_constant` | 2910 | 0 |
| `observation_monotonicity_scan` | 512 | 0 |
| `coarse_grain_commutation_scan` (cases / non-constant) | 4608 | 494 non-constant |
| `decimation_reduction_scan` (cases / reductions) | 512 | 46 reductions |
| `boost_state_count_scan` (cases / q differs from v=0) | 2560 | 444 differs |
| `frame_scale_table` rows | 72 | — |

## 8. Frame/scale comparison table (exact excerpt)

Full 72-row table in `data/results.json` (`frame_scale_table`). Example rows for
Rule 90 and Rule 60, `w=3`:

| rule | frame | tau | q | `input_alphabet` | `input_bits` | `output_alphabet` | entries | `program_bits` | `interface_bits_step` | `clock_bits` | encoder |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | lab `v=0` | 1 | 8 | 4 | 2 | 4 | 32 | 160 | 4 | 0 | 0 |
| 90 | mirror | 1 | 8 | 4 | 2 | 4 | 32 | 160 | 4 | 0 | 0 |
| 90 | boost `v=1` | 1 | 4 | 4 | 2 | 4 | 16 | 64 | 4 | 0 | 0 |
| 90 | boost `v=2` | 1 | 8 | 8 | 3 | 4 | 64 | 320 | 5 | 0 | 0 |
| 90 | lab `v=0` | 2 | 8 | 16 | 4 | 16 | 128 | 896 | 8 | 1 | 0 |
| 90 | lab `v=0` | 3 | 8 | 64 | 6 | 64 | 512 | 4608 | 12 | 2 | 0 |
| 90 | coarse `center` | 1 | 4 | 4 | 2 | 2 | 16 | 48 | 3 | 0 | 8 |
| 90 | coarse `parity` | 1 | 4 | 4 | 2 | 2 | 16 | 48 | 3 | 0 | 8 |
| 60 | lab `v=0` | 1 | 8 | 4 | 2 | 4 | 32 | 160 | 4 | 0 | 0 |
| 60 | coarse `center` | 1 | 4 | 4 | 2 | 2 | 16 | 48 | 3 | 0 | 8 |
| 60 | coarse `parity` | 1 | 8 | 4 | 2 | 2 | 32 | 128 | 3 | 0 | 8 |

For Rule 90 `w=3` all `q` entries are exact: `boost v=-2` gives 8 with 3 ext bits
(entries 64, program 320, interface 5); `v=-1` gives 4; `v=0` gives 8; `v=1` gives
4; `v=2` gives 8.

## 9. Scope, assumptions, limitations, open risks

- All positive statements are about the declared finite deterministic GF(2)
  block-transducer model with all initial rows and arbitrary port boundary streams;
  ring covariance checks are separate periodic-boundary exact checks.
- Exact finite checks support the lemmas but do not prove asymptotic/scale-limit
  statements. This lane makes no claim about generic complexity, matrix
  multiplication algorithms, CA runtime bounds, or physical energy; the boost
  `moving_port_shift_ops_step` charge is a declared wiring accounting entry, not an
  energy claim.
- Boost is declared for integer lattice velocity `v`; fractional velocities are
  excluded (no interpolation declared). The moving-window transducer exchanges
  boundary bits for window motion; a fixed lab initial window instead grows to
  `w+2(T-1)` cells shifted by `v(T-1)` (width independent of `v`).
- Coarse-graining `pi` is a declared state/row map; no canonical choice of `pi` is
  claimed, and the commutation result is conditional on `pi` being constant on
  Myhill–Nerode classes. The non-commutation count is a finite scan (`w<=4`), not an
  asymptotic statement.
- The time-blocking quotient invariance holds for stacked full outputs; decimated
  observation breaks it. Explicit clock-bit accounting for blocking assumes a phase
  counter; a clock-free coarse generator pays in table entries instead.
- `data/results.json` scan counts are exact for the listed bounded grids; independent
  adversarial replication and source novelty audit are handled by other Round-9
  lanes/coordinator.
