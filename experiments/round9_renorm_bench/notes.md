# Round-9 lane `renorm-bench` — exact finite boundary-transducer benchmark

Owner: `round9-renorm-bench`. Round: `9`.
All numbers in this note are deterministic exact finite results from
`experiments/round9_renorm_bench/run_all.py`; bounded panels are supporting
evidence only and never an asymptotic theorem.

Reproduce (from the repository root):

```bash
python3 -m experiments.round9_renorm_bench.run_all
python3 -m pytest tests/test_round9_renorm_bench.py -q
python3 tools/verify_manifests.py
```

## 1. Model declaration (`proved`, definitional)

- Rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (same as
  `context.md`).
- Block transducer width `w >= 1`: state `x in {0,1}^w`, bit `i` is cell `i`
  (cell `0` left edge, cell `w-1` right edge). The declared initial-state set
  is **all `2^w` rows**.
- Boundary input alphabet `U` is declared per panel: `full4`
  (`(0,0),(0,1),(1,0),(1,1)`), `symmetric2` (`(0,0),(1,1)`), or `zero1`
  (`(0,0)`). Each symbol is the physical boundary pair `u=(u_L,u_R)` and
  carries two input ports (`input_interface_bits_per_step = 2`).
- One-step transition: `x'_i = f_R(l_i, x_i, h_i)` with
  `l_i = u_L if i==0 else x_{i-1}` and
  `h_i = u_R if i==w-1 else x_{i+1}`.
- Default output convention `current_edges`: `y_t = (x_{t,0}, x_{t,w-1})` as
  two 1-bit ports. For `w=1` both declared ports carry the same cell bit
  (two wires, two distinct symbols, effective rank 1).
- Horizon `T >= 0`: declared input words are **all** words `u_0,...,u_{T-1}`
  in `U^T`. State-output conventions observe `o(x_0),...,o(x_T)`;
  `post_edges` observes `o(x_1),...,o(x_T)` (initial output omitted, Mealy
  transition output).
- Field/arithmetic: Boolean / GF(2) bits, exact integer counts, deterministic
  ordering, no floating point, sampling, or wall-clock timing.
- Encoding: state integer `sum_i x_i 2^i`; quotient classes numbered by their
  first (smallest) original state.
- Horizon-`T` behavioral equivalence: states are equivalent iff every declared
  input word of length `T` produces the same output trace. The stabilized
  (refinement fixed point) partition is the minimal causal realization.

### Observation conventions (output / partition ablation)

| name | exposed cells | ports | note |
|---|---|---|---|
| `current_edges` | `(x_0, x_{w-1})` | `(1,1)` | default; `w=1` duplicates the bit |
| `edges_bundled` | `(x_0, x_{w-1})` | `(2,)` (1 for `w=1`) | same information partition, different port grouping |
| `left_edge` | `x_0` | `(1,)` | one port |
| `right_edge` | `x_{w-1}` | `(1,)` | one port |
| `edge_xor` | `x_0 XOR x_{w-1}` | `(1,)` | coarse-grained edge parity |
| `full_state` | all `w` cells | `(1,)*w` | discrete state exposure, separate ports |
| `full_bundled` | all `w` cells | `(w,)` | discrete state exposure, one bundled port |
| `post_edges` | `current_edges` after each input step | `(1,1)` | `o(x_1)..o(x_T)`, Mealy |

### Cost vector (components kept separate, never collapsed)

Each row of `data/cost_vectors.json` / `data/cost_vectors.csv` records:
`panel, rule, w, T, boundary_alphabet, alphabet_size, observation,
initial_observed, q_horizon, state_bits_horizon=ceil(log2 q_horizon),
q_stabilized, state_bits_stabilized, input_ports,
input_interface_bits_per_step, input_alphabet_bits_per_step=ceil(log2|U|),
output_ports, output_port_widths, output_interface_bits_per_step,
output_alphabet_size, output_symbol_bits, transition_entries_*,
transition_bits_*, output_table_entries_*, output_table_bits_*,
program_bits_table_*, program_bits_rule=8, encoder_table_bits_*=2^w*state_bits,
clock_bits=0, interface_bits_per_step`. `clock_bits=0` because the transducer
is autonomous and free-running; no clock/phase state or horizon counter is
included. Table/program bits are kept distinct from the local 8-bit rule table
and from the declared encoder table from microscopic rows to quotient classes.

## 2. Declared panels and caps

| panel | rules | widths | horizons | alphabets | observations | rows |
|---|---|---|---|---|---|---|
| `base` | all 256 | 1..3 | 0..3 | full4 | current_edges | 3072 |
| `selected_w4_w5` | 13 selected | 4..5 | 0..3 | full4 | current_edges | 104 |
| `wide_horizon_w4_w5` | 13 selected | 4..5 | 4..8 | full4 | current_edges | 130 |
| `ablation_conventions` | 9 selected | 2..3 | 0..2 | 3 alphabets | all 8 | 1296 |

Totals: **4602 cost-vector rows**, **1208 distinct configurations**;
selected rules are `0,30,60,90,102,110,128,150,170,184,204,240,255` for the
`w=4..5` panels, and `0,60,90,102,110,128,150,170,184` for the ablation panel.

Caps declared in `data/results.json`: direct exhaustive input-word signature
enumeration only when `|U|^T <= 256` (all `T<=3` rows with `|U|<=4`); rows in
`wide_horizon_w4_w5` have `T>=4` and are refinement-only (no signature
enumeration). Stabilization cap is `2^w + 1` rounds; every configuration
stabilized within the cap. No timing data are recorded.

## 3. Invariant checks (`proved` finite exact checks, 0 failures)

- Quotient bound: **4602 rows**, **13806 inequality checks**,
  `1 <= q_horizon <= q_stabilized <= 2^w`, 0 failures.
- Horizon monotonicity: **592** consecutive-depth checks, 0 failures.
- Minimization idempotence: **1208 configurations**; quotient transition and
  output well-definedness verified; re-minimizing the stabilized quotient
  returns the same class count and singleton classes; 0 failures.
- Bounded behavior replay: **1208 configs**, **325472 state-word checks**
  (every state x every input word of exact length 3, hence every word of
  length `<= 3`), raw trace equals stabilized-quotient trace; 0 failures.
- Refinement vs definition: **4444** `(config,T)` checks where exhaustive
  input-word signature partition equals the Moore/Mealy refinement partition
  (block-wise, not just counts); 0 failures.
- Additive rank formula agreement (`independently reproduced`): all **16
  affine rules**, `w=1..8`, `T=0..6`, full4/current_edges: **896 checks**, 0
  failures against
  `r = min(w,2)` for `a=c=0` (`min(w,1)` for `w=1`),
  `r = min(w,T+2)` for `a!=c`, `r = min(w,2T+2)` for `a=c=1`.
  Affine boundary-alphabet invariance: **512 checks** (`symmetric2`/`zero1`
  vs `full4`), 0 failures.
- Affine rule set: `0,15,51,60,85,90,102,105,150,153,165,170,195,204,240,255`.

## 4. Explicit failure cases

### 4.1 Non-affine rules vs extrapolated additive formula

Scan: every non-affine rule in `0..255`, `w=1..3`, `T=0..3`, full4,
current_edges; predicted state count is the additive formula applied to the
rule's linear ANF coefficients `(a,b,c)` (outside the affine theorem domain).
Result: **260 mismatches on 92 rules**, in both directions.

Representative exact witnesses:

| rule | w | T | q_horizon | linear-part formula | direction |
|---|---|---|---|---|---|
| 1 | 3 | 1 | 7 | 8 | `q < formula` |
| 4 | 3 | 1 | 7 | 4 | `q > formula` |
| 128 | 3 | 1 | 7 | 4 | `q > formula` |

Rule 128 (`f = l AND c AND h`) at `w=3,T=1` has initial edges `(x_0,x_2)` and
one-step edge outputs `u_L&x_0&x1`, `x1&x2&u_R`; state `x1` is invisible only
when `x_0=x_2=0`, giving 7 classes rather than the linear-part prediction 4.

### 4.2 Alternate output convention / port partition breaks the formula

Scan: 16 affine rules, `w=1..4`, `T=0..3`, full4, compared against the
`current_edges` additive formula (256 checks per convention):

| observation | formula mismatches |
|---|---|
| `current_edges` (control) | 0 |
| `edges_bundled` (same information partition) | 0 |
| `left_edge` | 144 |
| `right_edge` | 144 |
| `edge_xor` | 208 |
| `full_state` | 64 |
| `full_bundled` | 64 |
| `post_edges` | 172 |

Exact witnesses: rule 170 `w=3,T=1` predicts 8 from the current-edge formula,
but gives `left_edge` 4, `right_edge` 2, `edge_xor` 4, `post_edges` 2;
rule 90 `w=3,T=0` predicts 4, but `full_state`/`full_bundled` expose all 3
cells giving 8. Control: rule 170 `w=3,T=1` gives 8 under both
`current_edges` and `edges_bundled`.

Port-partition cost effect at fixed partition: rule 170 `w=3,T=1` has
`q=8` under both `current_edges` and `edges_bundled`; `output_ports` changes
from 2 to 1 while `output_interface_bits_per_step`, `output_alphabet_size`,
and table bits stay identical (`program_bits_table_horizon=112`,
`encoder_table_bits_horizon=24`, `clock_bits=0`).

### 4.3 Boundary alphabet affects nonlinear quotients but not affine ones

Affine rules are invariant across `full4/symmetric2/zero1` (512 checks, 0
failures) because inputs cancel in differences. For non-affine rules, the
scan over `w=1..3,T=0..2` finds **178 mismatches** across alphabets. Rule 128
`w=3,T=1` gives `q_full4=7`, `q_symmetric2=7`, `q_zero1=4`: the zero boundary
removes the input contrast needed to distinguish `x1`.

### 4.4 Horizon-limited partition is not a congruence until stabilization

Exact witness: rule 170, `w=3,T=1`, `post_edges` gives `q_horizon=2` while
the stabilized quotient has `q_stabilized=4`. For non-stabilized finite
horizons, transitions of same-class states need not stay in the same class;
idempotence is checked on the stabilized quotient (and holds, 0 failures).

## 5. Quotient examples (full4, current_edges)

| rule | w | q(T=0,1,2,3) | q_stabilized | stabilization round |
|---|---|---|---|---|
| 0 | 3 | 4,4,4,4 | 4 | 0 |
| 60 | 4 | 4,8,16,16 | 16 | 2 |
| 90 | 4 | 4,16,16,16 | 16 | 1 |
| 102 | 4 | 4,8,16,16 | 16 | 2 |
| 110 | 4 | 4,12,16,16 | 16 | 2 |
| 128 | 4 | 4,9,11,11 | 11 | 2 |
| 150 | 4 | 4,16,16,16 | 16 | 1 |
| 170 | 4 | 4,8,16,16 | 16 | 2 |
| 184 | 4 | 4,9,15,15 | 15 | 2 |
| 204 | 4 | 4,4,4,4 | 4 | 0 |
| 240 | 4 | 4,8,16,16 | 16 | 2 |
| 255 | 4 | 4,4,4,4 | 4 | 0 |

## 6. Limitations / open risks

- All panels are bounded (`w<=5`, `T<=8`; affine formula scan `w<=8,T<=6`);
  **no asymptotic scaling claim** follows. These data support, but do not
  replace, structural proofs.
- The additive formula agreement is a reproduction of the
  `round9_coord_horizon` current-edge convention under generic partition
  refinement, not an independent asymptotic theorem.
- The linear-part extrapolation for non-affine rules is an explicitly
  out-of-domain test constructed to exhibit failures; failure direction
  depends on the chosen linear ANF coefficients and is not an invariant.
- `zero1` is a closed boundary control (no external input choice); its
  interface bits are still reported as 2 physical boundary ports while
  `input_alphabet_bits_per_step=0`, declared separately.
- Bounded replay covers all words of length exactly 3 with the declared
  alphabets; it is a finite certificate for those words, while full
  stabilization is established by exhaustive refinement up to the cap.
- No adversarial replication or source novelty audit is performed in this
  lane (separate Round-9 lanes).
