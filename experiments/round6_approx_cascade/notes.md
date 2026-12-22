# Lane 8 — Approximate cascade and feedback error theory (Round 6)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Every number in this lane is an exact integer or
`fractions.Fraction` produced by finite table enumeration in
`experiments/round6_approx_cascade/`; results are stored in `results.json`.
No floating point, sampling, tolerance, or asymptotic extrapolation is used.

## 1. Declared model and error vector

### 1.1 Machines, cascades, feedback, and replacement convention

- **Component**: finite deterministic Mealy machine `R = (S, X, Y, delta,
  lambda, S0)` from `experiments.contextual_theory.model.MealyMachine`.
- **Replacement**: Round-5B `Candidate` (`R'.machine`, `initial_map:
  S0 -> states(R')`), same interface alphabets.  The paired start is
  `(s0, iota(s0))`; initial map may not depend on hidden environment state.
- **Open-loop cascade** `C = R2 o R1`: `R1: X -> Y`, `R2: Y -> Z`; the
  composite replacement is `R2' o R1'` with the product initial map
  `(iota1(s0), iota2(r0))`.  True and replacement runs are coupled on the same
  external word `w in X^T`.  `compose_cascade` / `compose_candidate` implement
  the exact product tables.
- **Feedback loop** `(R, E)`: `Environment` convention imported from
  `contextual_theory.model` (`x_t = omega(q_t,u_t)`, `y_t = lambda(s_t,x_t)`,
  `z_t = nu(q_t,u_t,y_t)`, `s_{t+1}=delta(s_t,x_t)`,
  `q_{t+1}=eta(q_t,u_t,y_t)`).  Replacement `R'` runs against the same `E`.
  `closed_loop_trace_distribution` gives exact laws of `x`, `y`, or `z`.
  `evaluate_closed_loop` is the Round-5B evaluator, kept as the single
  convention for closed-loop error vectors.
- **Parallel product**: flat tuple states/inputs/outputs, componentwise
  additive metric `additive_nested_distance`; `product_machine` and
  `product_candidate` build true/replacement products with matched maps.

### 1.2 Error quantities kept separate

For horizon `T >= 1`, explicit rational input law `Q` on `X^T` (exact
`InputLaw`, weights `Fraction` summing to 1), and paired initial starts:

1. `worst_step = max_{start,w,t} d(y_t,y'_t)` (discrete metric; binary in
   `{0,1}`);
2. `worst_trace = max_{start,w} sum_t d(y_t,y'_t)` and rate `/T`;
3. `distribution_tv = TV(P_Y, P_{Y'})` under `Q` (modeled mixture over the
   declared initial prior; worst-start TV also returned by the evaluator);
4. `expected_hamming = E_{start~prior, w~Q}[sum_t d(y_t,y'_t)]` and rate `/T`;
5. exact pointwise = `worst_trace == 0`.

For deterministic tables with a fixed start (all witnesses below), exact
relations used below are:

> `worst_trace = sup_Q expected_hamming(Q)` (put all mass on a worst word),
> and `sup_Q TV(Q) = 1` iff some input word has different output traces, else
> 0.  With multiple declared starts and a fixed initial prior, `sup_Q EH` is
> the maximum over words of the prior-averaged trace error, while the
> evaluator's `worst_trace` also maximizes over starts; the single-start
> statements are the ones used here.

So a component **worst-trace** error is a worst-case input-law statement,
while a component **TV** error at a particular law `Q` is much weaker: it can
be 0 while same-input expected Hamming is positive (parity/NOT witnesses) and
it is not a monotone scalar for pointwise error.

### 1.3 Derived amplification constant

For a deterministic machine `M` with fixed initial state(s) `s0` and horizon
`T`, define

```
A_T(M) = max_{u,v in X^T, d_H(u,v)=1} d_H(out_M(s0,u), out_M(s0,v)),
```

i.e. the largest output-trace Hamming distance caused by changing exactly one
input coordinate.  `amplification_constant` computes it exactly by enumerating
all words and one-coordinate neighbours; `amplification_report` returns the
maximizing word pair and per-coordinate influence profile.  `A_T(M) <= T`
always; `A_T(M)=0` when the output trace ignores all inputs in `[T]` (e.g.
unit delay at `T=1`).

## 2. Cascade perturbation theorem (worst-trace and expected Hamming)

### 2.1 Theorem 1 — exact perturbation constant and tightness

Let `R1, R1'` have paired starts, and let `Y=out_{R1}(w)`, `Y'=out_{R1'}(w)`
under the same external word `w in X^T`.  Let `M=R2` be the true downstream
machine, `M'=R2'` the replacement with paired initial states, and write
`e2_same(y') = d_H(out_M(s0,y'), out_{M'}(s0',y'))` (same-input downstream
error evaluated on the word `y'`).  Then for every `w`:

```
d_H(out_{M}(s0,Y), out_{M'}(s0',Y'))
    <= A_T(M) * d_H(Y,Y') + e2_same(Y').                        (1)
```

Proof.  Let the differing interface coordinates be
`j_1 < ... < j_k` with `k = d_H(Y,Y')`.  Form words
`Y^{(0)}=Y', Y^{(r)} = Y` on coordinates `j_1..j_r` and `Y'` elsewhere.
The triangle inequality gives
`d_H(out_M(Y), out_M(Y')) <= sum_r d_H(out_M(Y^{(r-1)}), out_M(Y^{(r)}))`,
and each term is a one-coordinate input change, hence `<= A_T(M)`.  Add the
same-input comparison `out_M(Y')` vs `out_{M'}(Y')` and apply the triangle
inequality.  QED.

Consequences:

- **Worst-trace bound**:
  `WT(C) <= A_T(M) * WT(R1) + WT_same(R2,R2')`, where the last term is
  `max_{y' in Y^T} e2_same(y')` (worst-case same-input downstream error over
  all interface words).  With `R2'=R2` the last term is 0.
- **Expected Hamming bound** (any external law `P`):
  `EH(C; P) <= A_T(M) * EH(R1; P) + E_{Q'}[e2_same(Y')]`, where `Q'` is the
  **replacement-induced** input law of `Y'` (not the true law of `Y`).
  This replacement-law term is necessary for stateful `R2'`; Section 4 gives
  an exact counterexample where true-law downstream error is 0 while the
  cascade error is `T-1`.
- **Tightness at `WT(R1)=1`**.  For any deterministic `M,T` with a maximizing
  pair `(u,v)` differing at coordinate `j`, choose a unary external input and
  `T`-state upstream machines whose output traces on the unique word are `u`
  and `v`, differing in output at exactly one state.  Then `WT(R1)=1` and
  `WT(C)=A_T(M)`, so no smaller single-symbol constant works.  For `j=1`
  only 2 upstream replacement states are needed (`R_init1_then_zero`).

### 2.2 Exact tight cascade table

Upstream: true `R_const0_unary` (1 state, output `0`) vs replacement
`R_init1_then_zero` (2 states, outputs `1,0,0,...`) on fixed unary word
`0^T`.  Component vector under the point-mass law is
`(step=1, WT=1, EH=1, TV=1)`.  Downstream exact (`R2'=R2`).  Table shows
`A_T` and cascade `worst_trace` / `EH` for `T=2..8` (`results.json`
`amplification_tightness`):

| `T` | wire `A_T`/WT | unit delay `A_T`/WT | window parity m=1 `A_T`/WT | window parity m=2 `A_T`/WT | immediate latch `A_T`/WT |
|---:|---:|---:|---:|---:|---:|
| 2 | 1/1 | 1/1 | 2/2 | 2/2 | 2/2 |
| 3 | 1/1 | 1/1 | 2/2 | 3/3 | 3/3 |
| 4 | 1/1 | 1/1 | 2/2 | 3/3 | 4/4 |
| 5 | 1/1 | 1/1 | 2/2 | 3/3 | 5/5 |
| 6 | 1/1 | 1/1 | 2/2 | 3/3 | 6/6 |
| 7 | 1/1 | 1/1 | 2/2 | 3/3 | 7/7 |
| 8 | 1/1 | 1/1 | 2/2 | 3/3 | 8/8 |

For every row `cascade worst_trace == A_T * WT(R1)` and
`cascade EH == A_T * EH(R1)` (point-mass law).  `wire`, `delay1`, window
parity and latch are all 2-state or smaller; the exact latch is
`R_latch_immediate01` (output = state OR input, transition = OR latch).  The
delayed latch `R_latch01` (output = state before transition, Round-5B
convention) has `A_T = T-1`; the immediate-output latch is the horizon-tight
`A_T=T` witness.

**Minimality (bounded scan).**  `minimality_scan` enumerates all 4 one-state
binary machines and all 256 two-state binary machines (initial state 0,
input/output alphabets `{0,1}`) for `T=1..4`:

- all 4 one-state machines have `A_T <= 1` for every scanned `T` (`2` constant
  machines have `A_T=0`, `2` nonconstant have `A_T=1`);
- two-state machines attain `A_T = T` for every `T=1..4`; counts with
  `A_T=T` are `128, 48, 28, 28`, and max `A_T` is `1,2,3,4`;
- distributions for `T=4`: `{0:60, 1:92, 2:40, 3:36, 4:28}`.

So in the next-state-mealy class, 2 states are minimal for any amplification
above 1; horizon amplification `T` starts at `T=2` and 2 states suffice.
This is bounded evidence (not a claim about all alphabets/state counts);
the state bound is structural: a machine with one state has output depending
only on the current symbol, so changing one input coordinate changes at most
that one output position (`A_T<=1`).

## 3. Memoryless downstream: sharp true-law bounds

### 3.1 Theorem 2 — memoryless exact contraction and approximate additivity

Let `M` be memoryless (single state or output `g:Y->Z` independent of state)
and `M'` memoryless `g':Y->Z`.

1. **Exact `M'=M`**: for every external word `w`, every paired start, and every
   `T`:
   `d_H(g(Y),g(Y')) <= d_H(Y,Y')` because a deterministic function is
   1-Lipschitz in Hamming trace metric.  Hence in all four regimes:
   `worst_step(C) <= worst_step(R1)`,
   `worst_trace(C) <= worst_trace(R1)`,
   `EH(C;Q) <= EH(R1;Q)`,
   `TV(C;Q) <= TV(R1;Q)`.
   Equality holds when `g` is injective on the trace support (wire), and all
   inequalities can be strict (`g` constant gives 0).
2. **Approximate `g'`**: for every coordinate,
   ```
   d(g(y_t), g'(y'_t)) <= d(y_t,y'_t) + d(g(y_t), g'(y_t)).
   ```
   Proof: if `y_t = y'_t` the left side equals the same-input downstream error
   on `g,g'`; if `y_t != y'_t` the left side is at most 1, which is
   `d(y_t,y'_t)`; the same-input term is nonnegative.  Summing and taking
   expectations gives true-law additive bounds:
   ```
   WT(C)  <= WT(R1)  + WT_same(R2,R2'; Q_true),
   EH(C)  <= EH(R1)  + EH_same(R2,R2'; Q_true),
   TV(C)  <= TV(R1)  + TV_same(R2,R2'; Q_true),
   ```
   where all downstream quantities are evaluated under the **true** induced
   input law `Q_true` (law of `Y`), and `WT_same` is the worst over the true
   support.  These are stronger than Theorem 1's replacement-law term for
   memoryless downstream.

**Exhaustive finite certificate.**  `memoryless_contraction_scan` checks all
256 two-state binary base machines × 4 one-state binary replacement maps
(1024 upstream pairs), external alphabet `{0,1}`, `T=2`, uniform iid law, and
all 4 binary memoryless exact maps `g` (4096 comparisons) plus all 16 pairs
`(g,g')` for arbitrary memoryless approximate downstream (16384 comparisons):

- exact-downstream violations: `worst_step 0, worst_trace 0, EH 0, TV 0`;
- approximate memoryless pointwise bound violations: 0; aggregate EH
  true-law bound violations: 0; TV true-law bound violations: 0.

**All-three-metrics tight binary witness.**  `memoryless_additive_tight_witness`
(`T=2`, uniform iid law on `{0,1}^2`) gives a single instance where every
memoryless true-law bound is an equality:

- upstream base: 2-state machine with transitions
  `(0,0)->0,(0,1)->1,(1,0)->0,(1,1)->0`, outputs `(0,0)->0,(0,1)->0,(1,0)->0,(1,1)->1`;
  replacement: 1-state identity map.
- downstream base: 1-state constant 0; replacement: 1-state identity.

| quantity | worst step | worst trace | EH | TV |
|---|---:|---:|---:|---:|
| upstream `R1` vs `R1'` | 1 | 1 | `3/4` | `1/2` |
| downstream `R2` vs `R2'` under true `Q` | 1 | 1 | `1/4` | `1/4` |
| cascade `C` vs `C'` | 1 | **2 = 1+1** | **1 = 3/4+1/4** | **3/4 = 1/2+1/4** |

The replacement-induced downstream law has `(WT=2, EH=1, TV=3/4)`, matching
the cascade error; the true-law bound is the sharp additive one.

## 4. Distributional TV vs expected Hamming / worst trace

### 4.1 Theorem 3 — TV data-processing bound for arbitrary memory

For arbitrary deterministic true downstream `M=R2` (any number of states,
**including unbounded memory**) and approximate deterministic `M'=R2'`, with
true induced input law `Q` on `Y^T` and replacement-induced law `Q'`:

```
TV(P_{C}, P_{C'}) <= TV(R1 error under P) + TV(R2 error under Q).     (2)
```

Proof.  Let `f:Y^T->Z^T` be the deterministic trace map of `R2` from its
paired initial state and `g:Y^T->Z^T` that of `R2'`.  Then true cascade law
is `f_*(Q)`, replacement cascade law is `g_*(Q')`.  By triangle inequality:

```
TV(f_*(Q), g_*(Q')) <= TV(f_*(Q), g_*(Q)) + TV(g_*(Q), g_*(Q'))
                    <= TV(f_*(Q), g_*(Q)) + TV(Q,Q'),
```

where the last inequality is data processing for the deterministic map `g`.
The first term is the same-input downstream TV error under the true law `Q`,
and `TV(Q,Q')` is the upstream component TV error under `P`.  QED.

Consequences and contrasts:

- TV is controlled by the component TV vector **without memory factors or
  horizon amplification**.  The immediate latch that amplifies worst-trace/EH
  by `T` does not amplify TV: in `rare_event_tv_eh` the upstream component has
  `TV=1/2`, and both wire and immediate-latch cascades have `TV=1/2` for every
  `T=1..6`, while latch worst-trace grows `1,2,...,6` and EH grows
  `1/2,1,...,3`.
- **True-law downstream error is enough for TV for arbitrary stateful
  deterministic `M'`**, unlike worst-trace/EH.  `true_law_stateful_failure`
  (delay downstream vs delayed-latch replacement, unary fixed word) has
  downstream true-law error `0` and replacement-law error `T-2`; cascade
  `TV=1` is bounded by `TV(R1)=1 + TV_true(R2)=0`, while cascade
  `WT=EH=T-1` violates the analogous true-law EH bound for `T>=3`.  The
  replacement-law bound `A_T*WT1 + WT_R2(Q') = 1+(T-2)=T-1` is tight for all
  `T=2..8`.
- **Input-law condition is essential.**  If downstream component error is
  measured under a declared law `Q0` instead of the true induced law `Q`, the
  TV bound can fail.  `rare_event_tv_eh` already shows extreme law dependence
  (same upstream pair: fixed-zero law gives component `WT=EH=TV=1`; rare-pair
  law gives `WT=1, EH=TV=1/2`); Section 7's feedback witness shows a stronger
  induced-law vs observed-observation failure.

### 4.2 Exact separation table: same upstream vector, wire vs latch downstream

`rare_event_tv_eh`: upstream true `R_wire01` vs replacement
`R_first_one_then_wire` (2 states: first output 1 then follow input).  Law:
`1/2` on `w0=0^T`, `1/2` on `w1=1 0^{T-1}`.  On `w0` the replacement output
differs at the first symbol; on `w1` it agrees identically.  Component vector
for every `T=1..6`: `(step=1, WT=1, EH=1/2, TV=1/2)`.

| `T` | wire cascade `(step, WT, EH, TV)` | immediate-latch cascade `(step, WT, EH, TV)` |
|---:|---|---|
| 1 | `(1,1,1/2,1/2)` | `(1,1,1/2,1/2)` |
| 2 | `(1,1,1/2,1/2)` | `(1,2,1,1/2)` |
| 3 | `(1,1,1/2,1/2)` | `(1,3,3/2,1/2)` |
| 4 | `(1,1,1/2,1/2)` | `(1,4,2,1/2)` |
| 5 | `(1,1,1/2,1/2)` | `(1,5,5/2,1/2)` |
| 6 | `(1,1,1/2,1/2)` | `(1,6,3,1/2)` |

Thus a single upstream error vector `(1,1,1/2,1/2)` is consistent with
composite `WT/EH` equal to itself (memoryless wire) or linear in horizon
(latch), while TV stays `1/2` in both.  At `T=4`, on `w0`:
wire true/replacement traces are `0000`/`1000`; latch true/replacement traces
are `0000`/`1111`.

### 4.3 Per-step discrepancy

Under the discrete metric every `worst_step` is in `{0,1}`.  Stateful
memory can turn a one-time input discrepancy into error at many later time
steps, but cannot make the *per-step* maximum exceed 1; all growth in the
tables is in `worst_trace`/`EH` (number of differing positions).  For exact
memoryless downstream, `step(C) <= step(R1)`; for approximate memoryless,
Theorem 2 gives `d_t <= d(y_t,y'_t)+same_input_error(y_t)`, so step error is
bounded by the sum (capped at 1 for binary outputs).

## 5. Bounded input-memory downstream

### 5.1 Theorem 4 — width-`m` window bound and tight family

Call `M` **`m`-window** if `output_t` is a function of only
`y_{max(0,t-m)},...,y_t` (equivalently, state after step `t` is determined by
the last `m` input symbols).  Changing input coordinate `j` can affect only
outputs `t in [j, min(T-1,j+m)]`, at most `min(T,m+1)` positions.  Hence

```
A_T(M) <= min(T, m+1),
WT(C)  <= min(T,m+1) * WT(R1) + WT_same(R2,R2'),
EH(C;P) <= min(T,m+1) * EH(R1;P) + E_{Q'}[e2_same(Y')],
```

with TV still governed by Theorem 3 (no `m+1` factor).

**Tightness**: `window_parity(m)` (state = last `m` inputs, output = XOR of
current plus last `m` inputs) has `A_T = min(T,m+1)` for all `T>=1` and
`m=1,2` verified exactly (`T=2..8`): a single first-step input change flips
every output whose window contains coordinate 1, exactly `min(T,m+1)` outputs.
Cascade error with the pulse upstream attains `min(T,m+1)` in every row of the
amplification table (`window_parity_m1=2`, `m2=3` for `T>=3`, capped at `T`
for small `T`).  Unbounded-memory immediate latch attains `A_T=T`; it has no
finite `m`.

**Delay nuance**: unit delay `R_delay1` has finite state memory 1 but
`A_T=1` (output `y_{t-1}` depends on exactly one coordinate), so the generic
`m+1=2` bound is not tight for pure delay.  `A_T(M)` is the exact constant;
`m+1` is a sufficient structural bound.

## 6. Reuse: parallel and sequential

### 6.1 Theorem 5a — parallel copies

Take `m` independent synchronous copies of a component/replacement pair with
flat tuple outputs, additive componentwise metric, and per-copy marginal input
law `Q`:

1. **Worst trace**: `WT(product) = m * WT(component)` when the product input
   alphabet is the full Cartesian product of per-copy words (choose each
   copy's worst word).  With a restricted correlated input law, the product WT
   is at most `m*WT(component)` and may be smaller; it is never larger.
2. **Expected Hamming**: `EH(product) = sum_i EH(copy i)` under additive
   metric (linearity of expectation; holds even if copy input laws are
   correlated, as long as marginals are the declared per-copy laws).
3. **TV**: `TV(P^{⊗m}, Q^{⊗m}) <= m * TV(P,Q)` by telescoping one factor at a
   time and data processing/identity `TV(P⊗R,Q⊗R)=TV(P,Q)` for a probability
   factor `R`; capped at 1.  Product TV is not additive in general.

Exact results (`parallel_reuse`, `results.json`):

- **Parity module** (`R_parity_accumulate`, 2 states, `y_t=s_t XOR a_t`) vs
  1-state `parity_map` (`output(a)=a`), `T=2`, uniform iid product inputs:
  component `(step=1, WT=1, EH=1/2, TV=0)`; product `m=1` same; `m=2`
  `(step=2, WT=2, EH=1, TV=0)`.  Exact persistent bits: `m` bits (2 copies:
  `2` bits, reachable 4 states) vs `0` bits for the approximate shared map
  (1 state).  Standalone module table bits are 8 (exact) vs 2 (approximate);
  a shared compiled program is paid once while state registers multiply.
  TV=0 while EH grows linearly in `m`.
- **NOT wires** (`wire01` vs `not01`), `T=2` uniform product:
  `m=1,2,3` -> `TV=0`, `EH=2,4,6`, `WT=2,4,6`, additive-metric `step=1,2,3`.
- **Constant-zero vs wire** parallel at `T=1` uniform:
  `m=1,2,3` -> `EH=m/2`, `WT=m`, `TV=1-2^{-m}` (`1/2, 3/4, 7/8`), exactly
  matching `1 - 2^{-m}` and strictly below `m*TV_component = m/2` for `m>=2`
  (`m=2: 3/4 < 1`; `m=3: 7/8 < 3/2`).  Product TV is subadditive and can be
  strictly subadditive; TV=0 component vectors still cannot bound EH growth
  across regimes.

### 6.2 Sequential reuse and cancellation

Reusing the same replacement in `m` sequential memoryless stages: true map is
`g^m`, replacement map `(g')^m`.  The component error vector gives no lower
bound and reuse error is not monotone in `m`.  `sequential_reuse_cancellation`
uses `wire01` (true identity) vs `not01` (`g'(a)=1-a`), `T=1`, biased law
`P(0)=1/4, P(1)=3/4`:

| stages `m` | `worst_step` | `worst_trace` | `EH` | `TV` |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | `1/2` |
| 2 | **0** | **0** | **0** | **0** |
| 3 | 1 | 1 | 1 | `1/2` |
| 4 | **0** | **0** | **0** | **0** |

Component vector is `(step=1, WT=1, EH=1, TV=1/2)`, yet the two-stage reuse is
pointwise exact because `NOT o NOT = id`.  The valid general upper bound for
`m` memoryless stages is `m` times the per-stage error (hybrid triangle
inequality), but it is very loose: errors can cancel entirely.  For stateful
stages, sequential reuse can also amplify, bounded by the composite
`A_T(M^m)` (at most `T`, potentially compounding per-stage factors until the
trace cap); no linear-in-`m` bound holds from the one-stage vector alone when
a stage has `A_T>1`.

## 7. Feedback loops

### 7.1 Sufficient conditions for open-loop reduction

If the environment's interface generation and observation do not depend on
its state (or the environment state is dynamically irrelevant), i.e.
`omega(q,u)=omega(u)` and `nu(q,u,y)=nu(u,y)` with state not feeding back into
inputs, then the closed loop is an open-loop composition with a fixed input
law.  If in addition the external observation is a function of the component
output trace alone (`nu` independent of `u` or matched by evaluating component
error on the joint input path), the open-loop Theorems 1–4 apply directly.
If `nu(q,u,y)` depends jointly on external `u` and component `y`, marginal
component output error alone does not bound observation error (even with no
state feedback); Section 7.3 gives an exact example under state feedback.

### 7.2 Feedback state amplification, masking, and conditioning

`feedback_amplification` uses region `R_const1_on_01` (1 state, output 1) vs
replacement `R_wire01` (1 state, output = input); environment
`E_feedback_latch` (2 states: `omega(q)=q`, `eta=OR-latch(y)`, `nu=eta`), and
`E_feedback_mask` (1 state: `omega=1` always, `nu=y`).  External word fixed
`0^T` under unary external alphabet.

| `T` | component on true feedback interface law `(step,WT,EH,TV)` | closed latch `(step,WT,EH,TV)` | closed mask `(step,WT,EH,TV)` | open-loop worst component `(step,WT,supTV)` |
|---:|---|---|---|---|
| 1 | `(1,1,1,1)` | `(1,1,1,1)` | `(0,0,0,0)` | `(1,1,1)` |
| 2 | `(1,1,1,1)` | `(1,2,2,1)` | `(0,0,0,0)` | `(1,2,1)` |
| 3 | `(1,1,1,1)` | `(1,3,3,1)` | `(0,0,0,0)` | `(1,3,1)` |
| 4 | `(1,1,1,1)` | `(1,4,4,1)` | `(0,0,0,0)` | `(1,4,1)` |
| 5 | `(1,1,1,1)` | `(1,5,5,1)` | `(0,0,0,0)` | `(1,5,1)` |
| 6 | `(1,1,1,1)` | `(1,6,6,1)` | `(0,0,0,0)` | `(1,6,1)` |
| 7 | `(1,1,1,1)` | `(1,7,7,1)` | `(0,0,0,0)` | `(1,7,1)` |
| 8 | `(1,1,1,1)` | `(1,8,8,1)` | `(0,0,0,0)` | `(1,8,1)` |

- True closed-loop interface inputs are `x=(0,1,1,...,1)`; on that true
  trajectory the component replacement differs at t=1 only, so its same-input
  error on the realized input law is `1` in WT/EH/TV.  Yet the environment
  latches the first-step output, changing its own state and external
  observation for all remaining steps: closed-loop WT and EH are `T` (one
  same-input error becomes horizon-long error).  At `T=1` there is no
  amplification (`1=1`); amplification starts at `T=2` and 2 environment
  states are used (state memory is necessary for this mechanism).
- The same machine pair in `E_feedback_mask` (always emits interface input 1)
  has closed-loop error 0 on every metric.
- **Open-loop worst-case** over all interface words is `WT=T` (all-zero word),
  while conditioning on the true feedback-induced interface law gives `WT=1`.
  Thus a component vector parameterized by an arbitrary law/horizon can be
  either `1` or `T` for the same pair; feedback requires conditioning on the
  closed-loop trajectory or an input-robust/worst-case bound, and even the
  true-trajectory vector does not control the closed-loop MH/EH because the
  environment state itself is reactive.

**Minimality**: one-state component pair suffices; 2 environment states are
needed for state memory (mask environment is 1 state and cannot amplify);
persistent amplification first appears at `T=2`.

### 7.3 Feedback joint-observation TV failure

`feedback_tv_observation_failure` uses `R_wire01` (identity) vs `R_not01`
(1-state NOT), environment `E_feedback_symmetric` (2 states:
`omega(q,u)=u XOR q`, `eta(q,u,y)=y`, `nu(q,u,y)=1[y == (u XOR q)]`), external
`u~uniform iid` on `{0,1}^T`.

| `T` | component under true induced interface law `(step,WT,EH,TV)` | closed observation `(step,WT,EH,TV)` | closed raw `y` TV |
|---:|---|---|---:|
| 1 | `(1,1,1,0)` | `(1,1,1,1)` | 0 |
| 2 | `(1,2,2,0)` | `(1,2,2,1)` | 0 |
| 3 | `(1,3,3,0)` | `(1,3,3,1)` | 0 |

- True closed-loop interface trace law is uniform over `2^T` words (the
  update is triangular and bijective on uniform external words).
- Open-loop under that true induced interface law, `wire` and `NOT` produce
  the same uniform output distribution over `2^T` words: **component TV=0**
  for all `T=1,2,3`.
- In the actual symmetric feedback loop, raw component output traces remain
  uniform in both runs (closed raw-`y` TV=0 for all `T`), but the environment
  observation `nu=1[y==x]` is `1^T` for the true wire and `0^T` for NOT:
  **closed observation TV=1**.  The observation couples component output with
  external input/state, so marginal component TV cannot control it.
- **Bounded negative / open**: `feedback_raw_y_bounded_search` exhaustively
  checks 12 memoryless ternary→binary component pairs (same uniform marginal)
  × all 729 environments `omega:{0,1}×{0,1,2}->{0,1,2}` with `q'=y`, uniform
  external words, `T=2,3`; it finds 0 cases with component TV under the true
  induced law 0 and closed raw-`y` TV positive.  This is a bounded negative,
  not a general theorem that raw-`y` feedback TV is always controlled.

## 8. What controls what: summary of sufficient/necessary conditions

| regime | component vector needed | memory dependence | tight constant / witness |
|---|---|---|---|
| pointwise per-step | upstream step (exact downstream) or upstream step + same-input step (memoryless approx) | none beyond {0,1} bound | binary step stays in `{0,1}`; trace carries growth |
| worst trace, open loop | upstream WT + downstream same-input worst; for stateful approx use worst over all interface words or replacement-induced law | `A_T(M)`; memoryless exact `1`, bounded window `<=m+1`, delay `1`, latch `T` | `WT_C <= A_T*WT_1+WT_2`; tight at `WT_1=1` (immediate latch T, window m+1, wire 1); latch exact vector `(1,0)` gives `T`; true-law stateful failure at `T=3` |
| expected Hamming, open loop | upstream EH + downstream same-input EH on the same induced law | same `A_T` factor; memoryless approximate true-law additive bound; stateful needs replacement-induced term or worst-case | `EH <= A_T*EH_1 + E_{Q'}[e2]`; memoryless all-three tight binary T=2 witness; rare-event latch `EH=T/2` vs TV `1/2` |
| TV, open loop | upstream TV + downstream same-input TV under the **true** induced input law | **none** (data processing; arbitrary stateful memory) | `TV_C <= TV_1+TV_2(Q_true)`; tight at `TV_1` with wire / `TV_2` with exact R1; fails if law `Q_true` replaced by wrong law or joint observation/feedback |
| feedback | no component-only bound from true closed-loop input law under state feedback or joint observation | environment state reactive | same pair closed 0 (mask) / 1 (T=1) / T (latch); component true-path WT=1 vs closed T; TV comp0 vs obs1 |
| parallel reuse | per-copy WT/EH bounds; TV subadditive | product metric additive; no memory factor from product itself | WT/EH additive `m`; TV `1-2^{-m}` ≤ mδ; TV=0 while EH linear |
| sequential reuse | per-stage memoryless bound `m*E` upper only; stateful composite `A_T(M^m)` | stage memory can compound until trace cap | NOT² exact despite component error1; odd/even cancellation |

**Minimal counterexamples**: (i) memoryful latch 2 states amplifies one WT
error to `T`, wire/delay 1; 1-state downstream scan `A_T<=1`; (ii) 2 states
upstream (1-state true + 2-state replacement) minimal for component WT=1 at
`T>=2`; (iii) true-law stateful approximate downstream failure first at
`T=3`; (iv) feedback amplification first at `T=2` with 2 environment states
and 1-state components; (v) feedback TV joint-observation failure already at
`T=1,2,3` with 1-state components and 2-state environment (at `T=1` the state
is initial but observation coupling already suffices); (vi) sequential
cancellation at `m=2` with 1-state binary NOT.

## 9. Exact finite checks and reproduction

Run from repository root:

```bash
python3 -m experiments.round6_approx_cascade.run_all
python3 -m pytest tests/test_round6_approx_cascade.py -q
```

| check | domain | exact result |
|---|---|---|
| memoryless contraction scan | 256 two-state base × 4 one-state replacement maps, `T=2` uniform, 4 exact downstream maps, 16 approx pairs | 4096 exact + 16384 approx comparisons, 0 violations |
| memoryless additive tight witness | binary `T=2` uniform, 3 metrics | all of WT `1+1=2`, EH `3/4+1/4=1`, TV `1/2+1/4=3/4` tight |
| amplification table | same upstream, five downstreams, `T=2..8` | wire/delay 1; window m1 2; window m2 min(T,3); immediate latch T; all equal `A_T*WT1` |
| `A_T` reports | `T=4` | wire 1, delay 1, window1 2, window2 3, latch 4; latch influence `(4,3,2,1)` |
| rare-event TV/EH | `T=1..6`, rare pair law | upstream `(1,1,1/2,1/2)`; wire identical; latch WT T, EH T/2, TV 1/2 |
| stateful true-law failure | delay vs delayed latch, `T=2..8` | true-law downstream 0; replacement-law WT T-2; cascade WT/EH T-1; true-law bound 1 fails for `T>=3`; replacement-law bound `1+(T-2)` tight all T; TV bound holds |
| feedback amplification/mask | const1 vs wire, latch/mask envs, `T=1..8` | true-path comp WT/EH/TV 1; closed latch WT/EH T, TV1; mask 0; open-loop worst T; amplification starts T2 |
| feedback TV observation | wire vs NOT, symmetric env, `T=1..3` | induced component TV0; closed obs TV1; raw y TV0; support 2^T |
| feedback raw-y search | 12 component pairs × 729 envs, `T=2,3` | 0 positive closed raw TV with component TV0 |
| parallel reuse | parity m1,2 T2; NOT m1..3 T2; const0 m1..3 T1 | parity TV0, EH 1/2,1, WT1,2, persistent bits 2 vs0; NOT TV0, EH/WT 2m; const0 TV 1-2^-m, EH m/2 |
| sequential reuse | NOT chain m1..4 T1 biased | errors 1,0,1,0; TV 1/2,0,1/2,0 |
| minimality scan | 4 one-state, 256 two-state binary machines, T1..4 | one-state max `A_T<=1`; two-state max `T`; counts `A_T=T`: 128,48,28,28 |

## 10. Residual risks, scope limits, prior art, and open questions

1. **Bounded T and alphabets.** All exact scans are finite: horizons
   `T<=8` for main tables, `T<=4` for the 256-machine `A_T` scan, binary/
   ternary alphabets, small state counts.  No asymptotic or universal
   state-count claim is inferred beyond the proved structural statements
   (`A_T<=T`, one-state `A_T<=1`, window `A_T<=m+1`).
2. **The amplification theorem uses `A_T(M)` computed on the exact initial
   state(s).**  With multiple declared initial states, take the maximum over
   the paired initial set (our witnesses use single starts; the proof is
   pointwise per start and extends by max/mixture).  Costs are table-bit
   accounting from the Round-5B evaluator, not circuit size, energy, or
   physical runtime.
3. **Stateful approximate downstream EH/WT need the replacement-induced law
   or a worst-case downstream error vector.**  True-law downstream error is
   sufficient for TV (Theorem 3) but not for EH/WT (explicit T=3 failure).
   Conversely, if one only has a downstream error measured under the true law
   and a stateful approximation, no such bound exists in general.
4. **Feedback control is only characterized structurally, not by a general
   closed-loop invariant.**  We prove open-loop reduction when environment
   state is irrelevant, and give minimal failure mechanisms (state feedback
   amplification, masking, joint observation TV failure).  Whether raw-`y`
   feedback TV can fail in larger alphabets/state spaces remains open; the
   bounded search found 0 counterexamples in its domain.  Raw observation
   feedback with reactive state is not covered by the open-loop TV theorem.
5. **Sequential stateful reuse amplification** is bounded by the composite
   constant `A_T(M^m)`; we did not enumerate a parameterized tight family for
   all `m` beyond memoryless cancellation and one-stage amplification.  The
   upper bound `m*E` for memoryless stages is valid but not tight due to
   cancellation.
6. **Prior art / novelty boundary.**  The ingredients are standard: triangle
   inequality and interpolation for Hamming trace bounds, data-processing for
   TV, Lipschitz/contractivity of memoryless maps, product-measure TV
   telescoping, simulation/prebisimulation notions for stateful cascades, and
   standard causal/feedback transducer composition.  The narrow contribution
   is the exact amplification constant `A_T`, the sharp regime/condition
   separation, minimal exact witnesses (pulse/latch, rare-event TV/EH,
   true-vs-replacement-law, symmetric feedback TV, parallel TV growth,
   sequential cancellation) and the bounded exhaustive certificates—not a new
   general complexity or communication theorem.
7. **Objection: “TV bound is just data processing.”**  Yes; the result is
   deliberately stated as an exact condition and contrasted with EH/WT where
   data processing does not apply.  The useful content is the regime split:
   TV is memory-insensitive and law-sensitive; worst-trace/EH are
   memory-sensitive and need `A_T`; feedback breaks even TV control because
   the observation/environment is not a fixed function of the component trace.
8. **Objection: finite witnesses are tautological.**  The proof of Theorem 1
   and Theorems 2–5 is algebraic for all finite machines/horizons under the
   stated hypotheses; the finite tables certify tightness, minimal boundary
   behavior, and exact Fraction values in the declared small domains.  No
   claim is made that the finite scans exhaust all machines of those state
   counts beyond the stated enumeration domains.
