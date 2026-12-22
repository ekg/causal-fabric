# Lane 6 — Composition and feedback invariance (Round 4)

Status labels follow the repository protocol: `proved`, `independently
reproduced`, `numerically supported`, `conjectural`, `refuted`.  Every number
below is an exact integer/boolean table computation produced by
`experiments/context4_composition/run_all.py` and stored in
`experiments/context4_composition/data/results.json`.  No floating point,
SVD tolerance, or statistical inference is used.

## 0. Model, interface, feedback, replacement classes, cost units

We reuse the finite deterministic Mealy region and feedback-environment model
of Round-3 lane 5 (`experiments/contextual_composition/machines.py`):

- a **region** is `R = (S, X, Y, delta, lambda, s0)` with total maps
  `delta : S x X -> S`, `lambda : S x X -> Y`;
- an **environment** is `E = (Q, Q0, U, omega, eta, zeta)` with
  `omega : Q x U -> X`, `eta : Q x U x Y -> Q`, `zeta : Q x U x Y -> Z`, and
  one-step delay convention
  `x_t = omega(q_t,u_t)`, `y_t = lambda(s_t,x_t)`,
  `z_t = zeta(q_t,u_t,y_t)`, `s_{t+1}=delta(s_t,x_t)`,
  `q_{t+1}=eta(q_t,u_t,y_t)`.

We add a unified **feedback controller** `C = (Q, Q0, U, g, eta, zeta)` with
`g : Q x U x Y -> X`.  A one-step fixed-point solution at `(s,q,u)` is a pair
`(a,b)` satisfying

```
b = lambda(s, a)          (region output equation)
a = g(q, u, b)            (feedback/controller equation)
```

and the step output/transition are `z = zeta(q,u,b)`,
`s' = delta(s,a)`, `q' = eta(q,u,b)`.  If `g` is independent of `b`, the
controller is **strictly causal (delayed feedback)** and the environment is
exactly the lane-5 environment (`omega(q,u)=g(q,u,b)`, `omega` has no `b`
argument).  If `g` depends on `b`, the loop is **algebraic (zero-delay)**;
`solution_set(R,C,s,q,u)` is the finite set of valid `(a,b)` pairs.

**Exact full-interface behavior equality** `R1 == R2` (same `X,Y`): for every
finite input word `w in X*`, the output words from the initial states are equal.
For deterministic total finite Mealy machines this is equivalent to equality on
all infinite streams and to existence of a bisimulation on paired reachable
states containing `(s01,s02)`; `core.behavior_equal` checks it by product BFS.
`E`-restricted behavior equality `R1 =_E R2` means `env_behavior_equal(R1,R2,E)`:
for every `q0 in Q0` and every finite external word `u in U*`, the external
`zeta` traces coincide (the paired runs may occupy different environment states
after differing raw outputs).

Three replacement classes are kept distinct:

1. **Arbitrary replacements** `Arb(E)`: any finite deterministic Mealy machine
   `R'` with the same interface alphabets `(X,Y)` and an initial state, valid
   iff `R' =_E R`.  `C_arb(R|E)` is the minimum number of states of `R'`
   reachable in the coupled product from declared initial pairs (reported with
   `ceil(log2)` bits separately).  On the small 1/2-state witnesses below, all
   one-state replacements are enumerated explicitly; if none is valid and `R`
   itself has two states, `C_arb=2` (the region itself is a valid 2-state
   replacement).
2. **E-congruence quotients** `Quot_E(R)`: partitions of context-reachable
   states satisfying the lane-5 E-congruence conditions for every `q in Q_E`,
   `u in U`, with exact response pair `(zeta,eta)` and successor congruence.
   `C_quot(R|E)` is the number of classes of the coarsest E-congruence
   (`contextual_cost` in lane 5, computed by partition refinement).
3. **Full-interface-equivalent replacements** `FullEq(R)`: arbitrary finite
   Mealy machines `R'` with `R' == R` on all interface input words.

All costs in notes are exact state counts and persistent bits
`ceil(log2(count))`; table-bit accounting in Section 6.3 is a separate declared
lookup-table unit and is never mixed with state bits.

---

## 1. Exact full-interface behavior equality is preserved by composition and well-defined feedback

### Theorem A (congruence of exact full-interface behavior equality)

Let `R1 == R2` have the same interface `(X,Y)`.

**(a) Parallel and cascade composition.** For any finite Mealy `S` with
matching interfaces:

- `R1 || S == R2 || S` and `S || R1 == S || R2` for the synchronous product
  `(state pair, input pair, output pair, componentwise delta/lambda)`;
- `R1 -> S == R2 -> S` and `S -> R1 == S -> R2` for the cascade
  `R1: X -> A`, `S: A -> Y` (intermediate output fed as input to the second
  component).

**(b) Strictly causal / delayed feedback.** For every lane-5 environment `E` on
`(X,Y)` (equivalently every feedback controller whose `g` ignores `b`),
`R1 =_E R2`; in fact the closed-loop `zeta` traces and environment state
trajectories coincide from every `q0 in Q0` and every external word `u*`.

**(c) Well-defined algebraic feedback.** Let `C` be a feedback controller whose
`g` may depend on `b`.  Suppose the fixed-point equation has a unique solution
for every reachable paired state `(s1,s2)` (or, as verified in our finite
checks, for every state of both machines) and every `q in Q`, `u in U`.  Then
the deterministic closure machines `closure_machine(R1,C,q0)` and
`closure_machine(R2,C,q0)` have equal external behavior for every initial
`q0 in Q0`.

**(d) Relational preservation without uniqueness.** For *any* controller `C`
(possibly with 0 or multiple solutions), if `s1 ~ s2` is the full-residual
bisimulation relation for `R1 == R2`, then the sets of possible `zeta` traces
for every external word are identical:
`possible_trace_set(R1,C,s1,q,u*) = possible_trace_set(R2,C,s2,q,u*)` for every
`q in Q`, `u* in U*`.

### Proof

(a) For parallel composition, project any product input word to its two
component words; component behavior equality gives equal component output
words, hence equal output-pair words.  For a cascade, first observe that
`R1` and `R2` emit the same intermediate `A`-word on every `X`-word; feeding
that common word into the behaviorally equal second components gives equal
final `Y`-words.

(b) Induct on the external word length.  At time `t`, both runs start at the
same `q_t` (initially equal `q0`); `x_t = omega(q_t,u_t)` is the same interface
input to both regions.  Full behavior equality of `R1,R2` implies their
reachable states after the same input word are related by the residual
bisimulation, so `y_t = lambda(s1_t,x_t) = lambda(s2_t,x_t)`.  Hence
`z_t = zeta(q_t,u_t,y_t)` is equal and
`q_{t+1} = eta(q_t,u_t,y_t)` is the same for both.  The successor states are
again related by the bisimulation under the common input `x_t`, completing the
induction.  Strictly causal feedback is exactly the case `g(q,u,b)=omega(q,u)`
independent of `b`.

(c) Let `~` be a bisimulation on the reachable paired states of `R1 == R2`
(`s1 ~ s2` implies `lambda1(s1,a)=lambda2(s2,a)` and
`delta1(s1,a) ~ delta2(s2,a)` for all `a in X`).  At a paired state
`(s1,s2)` with `s1 ~ s2`, the solution sets satisfy

```
solution_set(R1,C,s1,q,u)
  = {(a,b) : b = lambda1(s1,a), a = g(q,u,b)}
  = {(a,b) : b = lambda2(s2,a), a = g(q,u,b)}
  = solution_set(R2,C,s2,q,u)
```

because `lambda1(s1,a)=lambda2(s2,a)` for every `a`.  Under the
unique-solution hypothesis both solution sets are the same singleton
`{(a_t,b_t)}`.  Thus the observation `zeta(q,u,b_t)` and next controller state
`eta(q,u,b_t)` coincide, and by the bisimulation the next region states
`delta1(s1,a_t) ~ delta2(s2,a_t)` are again related.  Induction on external
words gives equal closure behavior from the common initial `q0`.

(d) Without uniqueness, the equality of solution sets at paired states is
unchanged.  Define the set of possible traces recursively: for one step, union
`zeta(q,u,b)` over all `(a,b)` in the common solution set and recurse from the
paired successor states `(delta1(s1,a), eta(q,u,b))` and
`(delta2(s2,a), eta(q,u,b))`.  The bisimulation and common solution sets make
the two trace sets equal at every depth; induction on word length proves (d).
The set can be empty (no solution) or have several words (non-unique solution);
equality is preserved in either case.

### Finite certificates

`checks.preservation_checks` exhaustively enumerates all behavior-equal pairs
among the 256 two-state binary Mealy machines (148 behavior classes, 1512
equal pairs) and checks:

- parallel composition on both sides with 4 context machines: 12,096 checks,
  0 failures;
- cascade composition on both sides with 4 context machines: 12,096 checks,
  0 failures;
- delayed feedback in 4 environments (including feedback with raw-output `eta`
  and random feedback): 6,048 behavior checks and 6,048 quotient-cost checks,
  0 failures;
- unique-solution algebraic closure: 6,048 pair/controller checks, 3,784 pairs
  where the controller is globally well-defined for both machines, 0 closure
  failures;
- set-valued trace-family equality at depth 2 for all 1512 pairs and 4
  controllers (including ambiguous ones): 6,048 checks, 0 failures.

`checks.cost_invariance_check` adds 8 random environments × 1512 pairs:
12,096 E-restricted behavior checks, 12,096 quotient-cost checks, 12,096
arbitrary 1/2-state cost checks, all 0 mismatches.

---

## 2. Equal contextual realization cost under the same replacement class

### Theorem B (cost invariance)

1. **Arbitrary replacement class.** Fix an environment `E`.  If
   `R1 =_E R2` (exact E-restricted external behavior equality), then a machine
   `R'` is valid in `E` for `R1` iff it is valid in `E` for `R2`, because
   validity is the pointwise equality `R' =_E R1` or `R' =_E R2` and
   `=_E` is an equivalence relation.  Hence the two admissible sets in
   `Arb(E)` are literally the same, and

   ```
   C_arb(R1 | E) = C_arb(R2 | E).
   ```

   In particular, by Theorem A(b,c), full-interface behavior equality implies
   `R1 =_E R2` in every context built from composition and well-defined
   feedback, so `C_arb` is invariant under all such contexts.

2. **E-congruence quotient class.** If `R1 == R2` on the full interface, then
   for every environment `E`,

   ```
   C_quot(R1 | E) = C_quot(R2 | E).
   ```

   *Proof.*  Fix `E`; let `X_E` be its active inputs and `P(E)` its
   experiment profile (the joined response partitions `pi_x(E)` on `Y`).
   For an input word `w in X_E*`, the derivative `h_w` of the full behavior
   function `B_R` is the residual `X_E* -> Y*` from the state reached by `w`.
   The set `H(R) = {h_w : w in X_E*}` of distinct reachable full residuals is
   determined by the full behavior function `B_R`; `R1 == R2` implies
   `H(R1)=H(R2)`.  Whether two states are E-congruent depends only on their
   full residual `h` and the profile `P(E)`: the depth-`k` E-response tree of a
   state is computed from the raw outputs `h(x...)` through the response
   partitions `pi_x(E)` and the successor residuals.  Two states with the same
   full residual have identical E-response trees and are E-congruent;
   conversely the coarsest congruence is equality of the E-response tree
   (finite-depth refinement stabilizes at the coarsest congruence).  Therefore
   the set of E-congruence classes realized by reachable states is
   `f_{P(E)}(H(R))`, whose cardinality depends only on `H(R)` and `P(E)`.
   Hence both machines have the same number of classes.  QED.

3. **No obstruction under full-interface replacement equality.** Suppose the
   replacement class is `FullEq(R)` (machines that reproduce all raw
   interface behavior, not merely `E`-observed behavior).  The ordinary minimal
   Mealy quotient of `R` has `n_min(R)` states, preserves full behavior, and is
   therefore a valid E-congruence quotient; every `R' in FullEq(R)` has at
   least `n_min(R)` states (classical Myhill-Nerode/Mealy lower bound).
   Consequently

   ```
   C_quot(R | E) <= n_min(R) <= |R'|      for every R' in FullEq(R),
   ```

   so a quotient of `R` is optimal and no strict quotient obstruction exists in
   this class.  This is the exact hypothesis under which the "quotient not
   optimal" phenomenon is impossible.

### Where invariance fails: observation differs / context-restricted equality

The theorem needs exact behavior equality on the interface used by the
composite or feedback.  Two distinct failures occur when only a restricted
observation is declared:

1. **Non-congruence of E-restricted equality under finer observation or
   composition.**  Let `R0` and `R1` be one-state regions with `X={0}`,
   `Y={0,1}`, `lambda(0)=0` and `lambda(0)=1`.  Under the coarse environment
   `E_coarse` (`omega=0`, `eta` constant, `zeta` constant 0) both have external
   trace `000000`, so `R0 =_{E_coarse} R1`, `C_quot=(1,0)`, `C_arb=(1,0)`.
   Under raw observation `E_raw` (`zeta=y`) the traces are `000000` vs
   `111111`; under the feedback environment `E_min` of Section 4 the traces are
   `111111` vs `010101`.  Thus E-restricted equal behavior is not preserved by
   a finer observer or by feedback whose `eta` reacts to raw output.  A
   replacement valid in `E_coarse` can fail in `E_raw` or in a composite context
   exposing the output.
2. **Conservative quotient splits on hidden raw responses.**  Lane-5's
   coarsest E-congruence includes the raw environment update `eta` in the
   response pair `(zeta,eta)`.  Two states can therefore be separated by
   counterfactual experiments at environment states `q in Q_E` that are not
   jointly reachable with those states, even when every external `zeta` trace
   from `Q0` is identical (`minimal_quotient_obstruction` below).

### Quotient-definition scope audit of Round-3 parity fixture

Round 3 lane 1 reported the canonical 4-state parity region as a strict
gap: arbitrary replacement 2 states (1 bit) versus minimal **full homomorphic
Mealy quotient** 4 states (2 bits).  In lane-5's **coarsest E-congruence**
model used in this lane, the parity response partition already merges the four
canonical states into two classes: `e_congruence_quotient_cost=(2,1)` for both
the region and the 2-state replacement, and `C_arb=(2,1)`; the two-state
replacement is valid in both the open-loop parity environment and its feedback
extension, with the same experiment profile as the open-loop singleton
environment.  The audit (`parity_feedback_scope_audit`) records both numbers:
full Mealy quotient `(4,2)`, E-congruence quotient `(2,1)`, profile equality
`True`, and `round3_full_quotient_gap_exists=True`.  Thus the Round-3 parity
example's gap is specific to the full-quotient class; the genuine
E-congruence gap requires raw-response splitting (Section 4).

---

## 3. Algebraic feedback: ill-defined, non-unique, unique, delayed repair

Let `R_id` be the one-state identity region `lambda(a)=a` and `R_neg` the
one-state negation region `lambda(a)=1-a`, with `X=Y={0,1}` and `delta`
constant.  Let `C_id` have zero-delay feedback `a=b` (`g(b)=b`) and `C_neg`
have `a=1-b` (`g(b)=1-b`), both with `eta=0`, `zeta=b`, `U={0}`.

The exact solution sets at the initial state (`feedback_solution_counts`):

| region / controller | solution set | well-defined |
|---|---|---|
| `R_id`, `C_id` | `{(0,0),(1,1)}` (2 solutions) | no (non-unique) |
| `R_id`, `C_neg` | empty (0 solutions) | no (ill-defined) |
| `R_neg`, `C_id` | empty | no (ill-defined) |
| `R_neg`, `C_neg` | `{(0,1),(1,0)}` (2 solutions) | no (non-unique) |
| constant-0 region, `C_id` | `{(0,0)}` unique | yes (zero-delay can be unique) |

- `R_id` with `C_neg` illustrates an **ill-defined** algebraic loop:
  `b=1-b` has no Boolean solution; `possible_trace_family` for the one-letter
  word `(0,)` is empty.  Any full-interface equivalent copy of `R_id` is also
  ill-defined (Theorem A(d)); equality of behavior is not the issue — the
  closed-loop semantics does not exist.
- `R_id` with `C_id` illustrates **non-uniqueness**: each step has solutions
  `(0,0)` and `(1,1)`, so for external word `(0,)` the possible traces are
  `{(0,),(1,)}` and for `(0,0)` all four binary words.  A deterministic trace
  requires an extra resolution rule or a delay; cost is undefined without one.
  Theorem A(d) still preserves the **set** of possible traces.
- **Delay repair:** `delayed_negation_controller` stores previous output in
  the controller state (`Q={0,1}`, `g(q,u,b)=1-q`, `eta(q,u,b)=b`,
  `zeta=b`).  Its `g` is independent of `b` (strictly causal), the fixed-point
  solution is unique for both regions, and it produces deterministic traces:
  `R_id` trace `(1,0,1,0)`, `R_neg` trace `(0,0,0,0)`.  This is the explicit
  delay hypothesis: adding a one-step memory removes the algebraic loop.
- `checks.algebraic_pathology_scan` over 4 one-state binary regions × 4
  zero-delay controllers (`g` constant 0, constant 1, identity, negation;
  `zeta=b`, `eta=0`) gives solution-size histogram `0:2, 1:12, 2:2` out of 16
  cases, confirming that all three regimes occur in exact finite tables.

**Scope caveat.**  If one adds a deterministic resolution rule for
non-unique fixed points, any rule depending only on the solution values
preserves behavior equality because the solution sets are equal.  A rule that
uses internal state labels or machine representation need not; our declared
semantics uses either a unique solution, a delay, or set-valued traces.

---

## 4. Minimal quotient obstruction under feedback

### 4.1 Witness

Define the 2-state region `R_min` (`X={0}`, `Y={0,1}`):

| `s` | `lambda(s,0)` | `delta(s,0)` |
|---|---:|---:|
| 0 | 1 | 1 |
| 1 | 0 | 0 |

and the 2-state strictly causal feedback environment `E_min` (`Q={0,1}`,
`Q0={0}`, `U={0}`, `omega(q,0)=0`; `eta` and `zeta` tables):

| `(q,y)` | `eta(q,0,y)` | `zeta(q,0,y)` |
|---|---:|---:|
| `(0,0)` | 0 | 1 |
| `(0,1)` | 1 | 0 |
| `(1,0)` | 0 | 1 |
| `(1,1)` | 0 | 1 |

`E_min` has `omega` independent of `b`, so it is delayed/strictly causal and
well-defined.  Its `eta` routes on the raw output `y`; its `zeta` genuinely
depends on raw output at `(q=0,y=0 vs y=1)` but along the actual closed loop
both region and replacement emit `y=1` at `q=0` and `y=1` at `q=1`, giving
observed trace alternating `0,1,0,1,...`.

The one-state replacement `R1` has `lambda(0)=1` and self-loop.  Exact finite
facts (`minimal_quotient_obstruction_witness`):

| quantity | value |
|---|---|
| region states / env states / alphabets `(X,Y,U)` | `2` / `2` / `1,2,1` |
| `E_min` strictly causal, well-defined | `True`, `True` |
| region closed-loop trace (6 steps) | `(0,1,0,1,0,1)` |
| one-state replacement trace (6 steps) | `(0,1,0,1,0,1)` |
| `env_behavior_equal(R_min, R1, E_min)` | `True` |
| `behavior_equal(R_min, R1)` (full interface) | `False` |
| valid one-state replacement count | `1` (of 4) |
| `C_arb(R_min | E_min)` | `(1,0)` states/bits |
| `C_quot(R_min | E_min)` | `(2,1)`, blocks `((0,),(1,))` |
| closure machine reachable states / trace match | `2` / `True` |
| raw observation `E_raw` (`zeta=y`): traces | region `(1,0,1,0,1,0)`, replacement `(1,1,1,1,1,1)` |
| raw observation valid one-state count / `C_arb` / `C_quot` | `0` / `(2,1)` / `(2,1)` |

Thus exact E-restricted behavior matches the 1-state replacement, yet every
quotient of `R_min` admissible in `E_min` has 2 classes: a quotient of `R` is
not optimal even though exact external behavior matches.  With raw-output
observation the gap vanishes (`C_arb=C_quot=(2,1)`), identifying the hidden
raw-response `eta` routing as the cause.

### 4.2 Minimality in the declared small domain

- **1-state region:** a one-state region has only one E-congruence class, so
  `C_quot=1`; any replacement has at least one state, so `C_arb>=1`; strict
  `C_arb<C_quot` is impossible.
- **1-state environment (`Q=1`):** with one environment state `eta` cannot
  depend on `y` and the feedback loop is open-loop.  In the minimal alphabet
  domain (`X` singleton, `Y={0,1}`, `U` singleton, 2-state regions), the active
  input is fixed and context-reachable states lie on one deterministic
  trajectory; the observed output stream is constant iff a one-state output
  map realizes it, and in that case every trajectory state has the same
  observed response and successor class, so `C_quot=1`.  Hence no strict gap.
  The finite scan `minimal_domain_gap_scan` checks all 16 two-state machines ×
  4 one-state environments = 64 cases: `0` gap cases.
- **Two-state environment (`Q=2, U=1`):** all 256 binary `eta,zeta` tables on
  `Q={0,1}` (with `omega=0`) are scanned for `R_min`: `62` environments have
  `C_quot>1` with a valid one-state replacement; `50` have output-dependent
  `eta`; `18` have nonconstant observed traces.  `E_min` is one of them.
- **State/alphabet minimum:** 2 region states and 2 environment states are
  therefore minimal; output alphabet must have at least 2 symbols (with `Y`
  singleton all responses are equal and the universal partition is a
  congruence, giving `C_quot=1`); input alphabets must be nonempty, so singleton
  `X,U` is minimal.

The minimality statement is scoped to these declared finite alphabet/state
domains; the 64-case Q=1 scan is a finite certificate matching the analytic
argument above.

### 4.3 Gap persists under parallel composition

Let `R2` be the 2-state region with inputs `{0,1}`, output `state`, input 0
keeping state and input 1 toggling, in the fully distinguishing environment
`E2` (cost `(2,1)`).  Take the synchronous product
`R_prod = R_min || R2` with product environment `E_prod = E_min x E2`.
`composition_quotient_gap_witness`:

- component costs `R_min`: `(2,1)`, `R2`: `(2,1)`;
- composite `C_quot=(4,2)` (4 product classes);
- product replacement `R1 || R2` has 2 states, is valid
  (`env_behavior_equal=True`), and no one-state composite replacement is valid;
  hence `C_arb=(2,1)`;
- the strict gap `C_arb<C_quot` persists under composition.

---

## 5. Observation-difference counterexample

`observation_difference_witness` uses one-state regions `R0` (`lambda=0`) and
`R1` (`lambda=1`) on `X={0},Y={0,1}`, and three observations:

| context | `R0` trace | `R1` trace | equal? |
|---|---|---|---|
| coarse `E_coarse`: constant `zeta=0`, `eta` constant | `000000` | `000000` | `True` |
| raw `E_raw`: `zeta=y` | `000000` | `111111` | `False` |
| feedback `E_min`: `eta` reads `y`, `zeta` depends on `q,y` | `111111` | `010101` | `False` |

Also `observed_behavior_equal(R0,R1,g) = True` for coarse map `g(0)=g(1)=0`.
This shows the exact declaration needed: E-restricted behavior equality is not
a congruence under finer observation, composition, or feedback whose internal
update reads the unobserved raw output.  It does not contradict Theorem A,
which assumes full-interface equality.

---

## 6. Revisiting additive/trimmed product bounds and table accounting

### 6.1 Additive state-count bound refuted; bit bound holds

`additive_bound_revisit` recomputes the lane-5 parallel witness:

- `R1` 2-state toggle in fully distinguishing `(0,1)` environment: `(2,1)`;
- `R2` 3-state cycle in fully distinguishing `(0,1,2)` environment: `(3,2)`;
- product: `C_states=6`, `C_bits=3`;
- state-count sum `2+3=5 < 6=2*3`: additive state-count inequality is false;
- bit sum `1+2=3 >= 3`: bit-additive inequality holds.

**Minimality.** Any product of two components each having `<=2` states/classes
has at most `4` classes, equal to `2+2`, so no additive state-count failure is
possible with component state counts below `(2,3)`; `(2,3)` is the smallest
integer pair with `ab > a+b` for `a,b >= 2` (`(2,3): 6>5`).  The bit form
follows generally from `ceil(log2(ab)) <= ceil(log2 a)+ceil(log2 b)` (checked
in lane 5 for `1..128`).

### 6.2 Trimmed cascade bound: conservative failure, operational artifact, rectangular repair

Let `R1 -> R2` be the lane-5 trimmed-failure cascade with open-loop alternating
environment `E` (`Q={0,1}`, `U={0}`, `omega(0,0)=1`, `omega(1,0)=0`, `eta`
alternates, `zeta` observes output).  Recomputed exact values
(`trimmed_bound_revisit`):

| quantity | value |
|---|---|
| conservative composite `C_quot(R1->R2 | E)` | `(3,2)` |
| trimmed induced costs (`induced_env_for_r1/r2`) | `R1:(2,1)`, `R2:(1,0)`, product bound `2` |
| trimmed bound fails? | `True` (`3 > 2*1`) |
| full-sibling induced costs | `R1:(2,1)`, `R2:(2,1)`, product bound `4`, bound holds |
| rectangular trimmed costs (defined below) | `R1:(2,1)`, `R2:(2,1)`, product bound `4`, bound holds |
| conservative context-reachable composite states | `((0,0),(1,0),(1,1))` (3 pairs) |
| actual coupled product states from initial | `(((0,0),0),((1,0),1))` (2 pairs) |
| actual coupled region states | `((0,0),(1,0))` |
| actual closed-loop trace prefix (u=0 repeated) | `(0,0,0,0,0,0,0,0)` |
| valid one-state composite replacements | `1` (of 4) |
| operational arbitrary cost `C_arb` | `(1,0)` (1 state, 0 bits) |

Interpretation.  The conservative inequality
`C(R1->R2|E) <= C(R1|E1_trim) C(R2|E2_trim)` is genuinely false in the lane-5
all-`q`/global-active-input congruence model.  However, the extra composite
class is caused by exploring both global active inputs from composite states
without respecting the environment's input trajectory: the conservative
composite reachability includes `(1,1)`, while the actual coupled run visits
only `(0,0)` and `(1,0)` when `q=0` emits input `1` and `q=1` emits input `0`
(and the final state outputs `0` on the actual trajectory).  The lane-5 trimmed
`R2` induced context had only active input `a=0` along its trimmed `(q,s1)`
pairs, so its component cost was 1, while the composite conservative
reachability split 3 classes.  Operationally the same composite admits a
1-state valid replacement (trace all zeros), so `C_arb=1 <= 2`; the witness is
not an operational failure of a trimmed bound and shows the need to state which
congruence/cost is being bounded.

**Theorem D (rectangular trimmed cascade bound, conservative model).**
Let `comp = cascade_product(R1,R2)` and `E` be a finite environment on
`(comp.inputs, R2.outputs)`.  Let `Q_E` be the lane-5 reachable environment
states, `X_comp` the active inputs of `comp`, and `S_comp` the context-reachable
composite states.  Let `S1_init,S2_init` be projections of `S_comp`; define

- `S1_rect`: closure of `S1_init` under `delta1(.,x)` for `x in X_comp`;
- `S2_rect`: closure of `S2_init` under `delta2(.,a)` for `a in R1.outputs`.

Build `E1_rect` with states `Q_E x S2_rect` (all initial), external input `U`,
`omega1((q,s2),u)=omega(q,u)`,
`eta1((q,s2),u,a)=(eta(q,u,lambda2(s2,a)), delta2(s2,a))`,
`zeta1((q,s2),u,a)=(a, lambda2(s2,a), zeta(q,u,lambda2(s2,a)))`; build
`E2_rect` with states `Q_E x S1_rect` (all initial),
`omega2((q,s1),u)=lambda1(s1,omega(q,u))`,
`eta2((q,s1),u,y2)=(eta(q,u,y2), delta1(s1,omega(q,u)))`,
`zeta2((q,s1),u,y2)=(y2, zeta(q,u,y2))`.  Then in the conservative
E-congruence model,

```
C_states(comp | E) <= C_states(R1 | E1_rect) * C_states(R2 | E2_rect),
C_bits(comp | E)  <= C_bits(R1 | E1_rect)  + C_bits(R2 | E2_rect).
```

*Proof.*  Map each context-reachable composite state `(s1,s2)` to the pair
`([s1]_{E1_rect}, [s2]_{E2_rect})`.  Suppose two composite states
`(s1,s2),(s1',s2')` have the same pair of classes.  For any `q in Q_E`,
`u in U`, put `x=omega(q,u)` (active in `X_comp`).  - By E1 congruence for
`s1,s1'` at context `(q,s2)` (which exists because `s2 in S2_rect` and `Q_E x
S2_rect` are the E1 states), `lambda1(s1,x)=lambda1(s1',x)=a`, and the
successor `delta1` classes agree.  - E2 congruence for `s2,s2'` at context
`(q,s1)` (exists because `s1 in S1_rect`) gives equality of
`lambda2(s2,a)=lambda2(s2',a)=y2`, of `zeta(q,u,y2)`, and of the environment
next state `eta(q,u,y2)` (since `zeta2=(y2,zeta)` and `eta2` carries
`eta(q,u,y2)`), plus agreement of the `delta2` successor classes.  Hence the
composite immediate observation and next environment state agree, and the next
composite state has the same component-class pair.  The mapped relation is
therefore an E-congruence on reachable composite states; the coarsest
E-congruence has no more classes, proving the state-count bound and the bit
bound via ceiling-log subadditivity.  QED.

`checks.rectangular_trim_bound_check` on 300 random two-state binary cascades
and random environments: 0 rectangular-bound failures, 0 full-sibling-bound
failures, 98 strict rectangular bounds, and 13/300 cases where the rectangular
bound is strictly smaller than the full-sibling product bound.  The bounds are
upper bounds, not exact equality (the lane-5 `m65` cascade already has
composite cost 1 versus product bound 4; see lane-5 notes).

### 6.3 Interface/table-bit accounting audit

Lane 5's declared table-bit model:

- full machine table `nS * nX * (ceil_log2 nS + ceil_log2 nY)`;
- quotient runtime `ceil_log2 c + c * nXa * (ceil_log2 c + ceil_log2 nY)`;
- state encoder `P: S -> [c]`: `nS * ceil_log2 c` (0 for identity
  `c=nS` under the identity-wiring convention);
- external interface map table reported separately.

We noticed the full-machine formula omitted the state-register bits while the
quotient runtime included `ceil_log2 c`.  `table_bit_accounting_consistent`
therefore reports both the lane-5 no-register full table and the register-
consistent total `full_table + ceil_log2 nS`; a replacement with `c=nS`
(identity) then has `runtime = full_total` (14=14 in the small witness below),
whereas the no-register comparison falsely made identity look 2 bits more
expensive.

**Small flip witness.**  The 4-state, 1-input, binary-output region `R_flip`
with transitions `0->1->2->3->3` and outputs `1,1,0,0` has context quotient
classes `{0},{1},{2,3}` (`C=(3,2)`).  Exact accounting:

| convention | bits |
|---|---:|
| full table (lane-5, no register) | 12 |
| full total with state register | 14 |
| quotient runtime for `c=3` | 11 |
| state encoder `P` for `c=3` (`4*2`) | 8 |
| quotient total | 19 |

So the quotient runtime alone (`11 < 12`) looks cheaper than the full table,
but after the encoder it is `19 > 14` (and `>12`): accounting flips the verdict.
Identity `c=4` gives runtime 14, encoder 0, total 14 = full total with register.

**R6 revisit.**  Using lane-5 `gluing_region`/`gluing_environments`, coarse
context `C=(2,1)`, glued context `C=(5,3)`, `Y` has 4 symbols, coarse port map
to 2 symbols costs 4 bits, full port map costs 8 bits:

| object | full / map convention | bits | verdict |
|---|---:|---:|---|
| full R6 (`|S|=6, |X|=2, |Y|=4`) | no register 60; register 63 | — | — |
| coarse `c=2` | runtime 13 + encoder 6 = 19 | `19<60`, `19<63` | cheaper |
| coarse `c=2` + map 4 | 23 | `23<64`, `23<67` | cheaper |
| glued `c=5` | runtime 53 + encoder 18 = 71 | `71>60`, `71>63` | more expensive |
| glued `c=5` + map 8 | 79 | `79>68`, `79>71` | more expensive |

Thus the lane-5 R6 verdicts (coarse replacement cheaper; glued replacement
more expensive after encoder; same with optional external maps) are unchanged
under the consistent state-register convention.  The table-bit model is a
declared lookup-table accounting convention, not circuit complexity or
physical energy; if identity wiring or external maps are declared free, the
qualitative R6 verdicts are unchanged (`71>63`, `19<63`).

---

## 7. Exact finite checks and reproduction

All checks are in `experiments/context4_composition/checks.py`; explicit
witnesses are in `witnesses.py`; `run_all.py` writes `data/results.json`.

| check | domain | result |
|---|---|---|
| full behavior-equality classes | all 256 2-state binary Mealy machines | 148 classes, 1512 equal pairs |
| parallel/cascade preservation | 1512 equal pairs x 4 contexts x both sides | 12,096 + 12,096 checks, 0 failures |
| delayed feedback preservation & quotient cost | 1512 pairs x 4 envs | 6,048 + 6,048 checks, 0 failures |
| unique algebraic closure preservation | 1512 pairs x 4 controllers; 3,784 defined pairs | 6,048 checks, 0 closure failures |
| set-valued trace family preservation (depth 2) | 1512 pairs x 4 controllers | 6,048 checks, 0 failures |
| cost invariance arbitrary/quotient | 8 random envs x 1512 pairs x 256 machines | 12,096 each, 0 mismatches |
| rectangular trimmed cascade bound | 300 random cascades/envs | 0 failures; 98 strict; 13 cheaper than full |
| algebraic pathology scan | 4 one-state binary regions x 4 zero-delay controllers | size histogram `0:2, 1:12, 2:2` |
| minimal-domain gap scan | 16 2-state machines x 4 Q=1 envs; 256 Q=2 envs | Q=1: 0 gaps; Q=2: 62 gaps, 50 feedback, 18 nonconstant |
| minimal obstruction witness | R_min 2 states, E_min 2 states | `C_quot=(2,1)`, `C_arb=(1,0)`, exact behavior equal |
| composition gap witness | R_min || R2 | `C_quot=(4,2)`, 2-state replacement valid, no 1-state |
| observation difference | 1-state constant outputs | coarse equal; raw/feedback differ |
| additive bound revisit | toggle x cycle | 6 > 2+3 states, bits 3 <= 1+2 |
| trimmed/rectangular revisit | lane-5 open-loop cascade | trimmed 3>2*1 conservative; rectangular 4>=3; operational C_arb=(1,0) |
| table accounting audit | small flip + R6 | verdicts unchanged; flip 11<12 runtime, 19>14 total |

Reproduce from the repository root:

```bash
python3 -m experiments.context4_composition.run_all
python3 -m pytest tests/test_context4_composition.py -q
python3 seed.py        # unchanged; global seed checks still pass
```

`experiments/context4_composition/data/results.json` contains the exact
machine-readable tables and integer results.

---

## 8. Residual risks, caveats, and open questions

1. **Conservative congruence vs operational semantics.**  The nonzero-cost
   quotient obstruction `C_arb=1 < C_quot=2` explicitly uses the lane-5
   E-congruence that includes `eta` (raw output routing) and quantifies over
   `q in Q_E` and global active-input reachability.  Under a weaker trace-based
   quotient or actual coupled-run cost, the witness collapses to 1 class
   (as the raw-observation and operational trimmed calculations show).  This
   is not a defect in the theorem but fixes the scope of "quotient not
   optimal": it is a property of the declared conservative quotient class.
2. **Full behavior equality vs E-restricted equality.**  Theorem A/B require
   full-interface exact equality for contextual congruence.  E-restricted
   equality preserves arbitrary replacement cost by definition (same validity
   set) and preserves quotient cost only if the context observes enough to
   determine the residual response classes; counterexamples in Section 5 show
   both failures.  Do not use the collapse theorem for coarse observations
   without checking this.
3. **Algebraic feedback semantics.**  Unique solution is a strong hypothesis
   checked on all states in the closure checks; a weaker reachable-pair unique
   hypothesis also suffices by the proof.  Non-unique loops require a resolution
   rule not included in the finite model; if a rule depends on state labels,
   behavior equality need not preserve selected traces.  Set-valued preservation
   is proved and checked, but no cost is attached to multivalued semantics.
4. **Minimality scope.**  The 2-state region / 2-state environment minimality
   is proved for the declared small alphabet domain (singleton `X,U`, binary
   `Y`, Q=1 analytic + 64-case scan) and checked exhaustively for Q=2 with
   those alphabets; it is not a claim over all larger alphabets or arbitrary
   environments.  The Q=1 no-gap argument relies on a singleton active input
   and deterministic trajectory; larger input alphabets could behave
   differently.
5. **Trimmed bound interpretation.**  The rectangular trim theorem is proved
   under the conservative E-congruence model with all states of the trimmed
   contexts as initial states and closure under all raw outputs/active inputs;
   the 300-trial random check is a finite certificate, not a proof.  Operational
   cascade/product bounds still require separate validity of product
   replacements; our small witness has `C_arb=1` and shows the conservative
   trimmed failure does not transfer to operational cost.
6. **Table accounting is convention-specific.**  Lookup-table bits depend on
   whether state registers, active vs all inputs, identity encoders, and
   external port maps are charged.  We report no-map/map and register/no-register
   variants for R6 and the small witness; no circuit-complexity or physical
   energy claim is made.
7. **Bounded finite checks.**  All exhaustive/random domains are declared small
   finite sets (2-state binary machines, random small environments/cascades).
   The theorems are the general statements under their hypotheses; finite
   checks verify exact instances and catch implementation errors but do not
   establish asymptotic claims.
8. **Round-3 parity scope.**  The minimal E-congruence obstruction in this lane
   is not the canonical parity fixture; the parity fixture's gap only appears
   under the strict full-Mealy homomorphic quotient class of Round-3 lane 1.
   Any report should keep those quotient definitions separate.
