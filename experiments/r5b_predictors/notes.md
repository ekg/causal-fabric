# Round 5B lane 1 — Compact predictors of contextual cost

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted.
All computations in `experiments/r5b_predictors/` are exact integer/rational table computations
(no floating-point decisions, no SVD, no sampling for the exhaustive domains).  Held-out
statistics are exact lookup evaluations on a deterministic table hash split.  Machine-readable
outputs are in `experiments/r5b_predictors/results.json`; claims are in
`experiments/r5b_predictors/claims.tsv`.

## 0. Answer in one paragraph

For the declared finite deterministic Mealy model with a one-state open-loop context
`E = (A_E, mu)`, `C_arb` is an exact function of the `E`-restricted partial specification
(hence identical restricted behavior cannot have different `C_arb`), while `C_quot` is a
relative full-interface quotient quantity and is **not** a function of the `E`-restricted
response at all.  Every cheap summary tested — output image/histogram/entropy/rank, per-time
alphabet projection, finite-prefix Nerode/trace summaries, Hankel/cut ranks, finite-horizon
causal-state summaries, and their combinations — has explicit finite counterexamples with equal
summary value and different cost.  The strongest uniform negative result is the delay family
`D_k`: for any fixed horizon `H`, all `D_k` with `k >= H+1` have identical observed behavior on
words of length `<= H` yet `C_arb = C_quot = k` states, so no fixed-horizon behavioral summary
predicts either cost exactly on all finite machines.  The exact prediction that *does* hold is
structural rather than scalar: for total observation, the full Myhill–Nerode residual partition
of the observed behavior (equivalently a stabilized finite-depth partition, stabilized by depth
at most `|reachable states|-1`) determines `C_arb`; for free DC one needs the Paull–Unger
compatibility fixed point and minimum closed cover; for `C_quot` one needs the full-interface
behavioral equivalence classes represented on the active-reachable states.  In the restricted
linear/GF(2) class (zero initial state, linear tables, linear observation, linear-subspace active
inputs) the compact observability rank `rank(O_obs|_W)` predicts `C_arb` bits exactly and
`rank(O_full|_W)` predicts `C_quot` bits exactly (verified exhaustively on 4,688 regions and
52,032 context instances, 0 mismatches).

## 1. Declared model, costs, and feature horizons

### 1.1 Model and contexts

Reuse `experiments/context4_partial.semantics.MealyMachine` and
`PartialObservationContext`:

- Region `R = (S, A, B, delta, lambda, S0)`: total finite deterministic Mealy machine.
- Context `E = (A_E, mu)`: one-state open-loop partial-observation context with nonempty
  `A_E subseteq A` and observation map `mu : B -> labels union {DC}`; unbounded horizon
  (all finite words over `A_E`). `DC` is the free don't-care marker of Round 4 lane 2.
- Declared binary context panel (`fixtures.binary_context_panel()`), for `A=B={0,1}`:
  `E_full` (inputs `{0,1}`, identity observation), `E_fixed0` (input `{0}`, identity),
  `E_dc1_all` (inputs `{0,1}`, output 1 maps to `DC`), `E_const_all` (both outputs map to 0),
  `E_dc_all` (both outputs `DC`), `E_fixed0_dc1` (input `{0}`, output 1 is `DC`).

### 1.2 Exact costs

- `C_arb(R|E)` is the minimum number of states of an arbitrary total deterministic Mealy
  replacement (same interface `A,B`) with an initial map from `S0` that matches every specified
  (`not DC`) observed output along every word over `A_E`.  `C_arb = min_closed_cover` of the
  induced free-DC specification when a reachable cell has `DC`, and the minimum observed Mealy
  machine on the `A_E`-reachable states when no `DC` is present.  Cost unit reported as states
  and `persistent_bits = ceil(log2 states)` (0 for one state).
- `C_quot(R|E)` is the minimum number of coupled-reachable states of a full-interface Mealy
  congruence quotient of `R`, under `A_E`.  Every Mealy congruence is valid in every one-state
  open-loop context, and the coarsest congruence (ordinary full-interface behavioral
  equivalence) is the unique minimum quotient; hence `C_quot` states equals the number of
  distinct full-interface equivalence classes among the `A_E`-reachable states.
- Cost implementation cross-check: all `256` two-state binary tables x `6` contexts (`1,536`
  instances) agree exactly with Round-4 lane-2 `min_closed_cover` and
  `min_quotient_of_region` (`cost_solver_crosscheck` in `results.json`, 0 mismatches).

### 1.3 Compact summary feature groups (fixed declared horizons)

Horizons are constants of the lane, not tuned to the held-out split:
`ALPHA_HORIZON=3`, `TRACE_SUPPORT_HORIZON=3`, `NERODE_HORIZON=5`, `HANKEL_MAX_PREFIX=2`,
`CUT_TOTAL_LENGTH=3`, `PREDICTIVE_HORIZON=2`, `CAUSAL_HISTORY=CAUSAL_FUTURE=2`;
the words simulated go up to length 4 and the maximum behavior horizon used by any summary is
`BEHAVIOR_HORIZON_MAX = 5` (from the depth-5 Nerode counts).

Feature groups (`summaries.FEATURE_GROUPS`):

| group | features |
|---|---|
| `output_image_entropy_rank` | output image size on reachable cells; initial/reachable label histograms; initial/reachable Shannon entropy (bits); initial/reachable output-matrix rank over GF(2) and Q; per-time marginal histograms/entropies for `t=1..3` |
| `per_time_alphabet` | set of possible observed labels at each `t=1..3` over all input words of length `t` |
| `finite_prefix` | number of distinct observed output traces of length 3; depth-`h` Nerode class counts for `h=1..5` (literal equality of observed output trees); stability flag `k_4 == k_5` |
| `hankel_cut` | GF(2) and Q rank of the scalar terminal-output Hankel matrix (rows/columns words of length `<=2`, `f(uv)` = observed label on the last step); GF(2)/Q rank at every time cut `t=0..3` of the length-3 response matrix `(u,v) -> f(uv)`; defined only for binary, no-DC observations |
| `causal_state` | number of predictive classes of reachable internal states by future output distribution over iid uniform active inputs for horizon 2; number of causal-state classes of observed output histories (length 2, future 2) by exact conditional future-output distributions; exact causal-state distribution; statistical complexity `H[causal state]` in bits; output-history entropy |
| `all_cheap_no_prefix` | union of the four groups above excluding `finite_prefix` |
| `all_cheap` | union of all five base groups |
| `all_cheap_plus_syntax` | `all_cheap` plus syntactic `|S|` and active-reachable state count |
| `all_cheap_plus_syntax_and_reachable_hist` | previous plus reachable label histogram and reachable-state-uniform output entropy |
| `all_cheap_no_prefix_plus_syntax` | `all_cheap_no_prefix` plus syntactics |

The finite-horizon causal-state summaries are intentionally truncated computational-mechanics
proxies; they are not claimed to be infinite-horizon epsilon-machines except when they stabilize.

### 1.4 Domains and deterministic split

All machine domains are deterministic Mealy tables over `A=B={0,1}`, singleton initial `{0}`:

1. `n1_n2_all_contexts`: all 4 one-state and all 256 two-state tables (`260` machines) crossed
   with the six contexts (`1,560` instances).  Exhaustive.
2. `n1_n2_n3_full`: all 4+256+46,656 = `46,916` machines under `E_full`. Exhaustive.
3. `n1_n2_and_n3_partial_sample_stride17`: all 260 one/two-state tables plus every 17th
   three-state table (`2,745` three-state tables; `3,005` machines total) under `E_fixed0` and
   `E_dc1_all` (`6,010` instances).  The n=3 part is a deterministic stride-17 sample; n=1,2
   are exhaustive.

Held-out split rule: `split = "train" if sha256(repr(machine_table_key))[0] % 10 < 7 else
"heldout"`.  It depends only on the machine table, so all contexts of a machine lie in the same
split.  Train/held-out counts: `1,056/504` (domain 1), `33,158/13,758` (domain 2),
`4,296/1,714` (domain 3).  Held-out predictor: exact lookup from `(machine-context key,
feature value)` to the train majority cost; unseen keys fall back to the global train majority.
No feature constant or split rule uses cost values.

## 2. Theorems

### Theorem 1 (Cost objects: `C_arb` is E-response-determined; `C_quot` is not)

1. For the declared model, `C_arb(R|E)` depends only on the induced partial specification
   `Spec(R,E)` (the `A_E`-reachable observed output table with `DC` wildcards).  Consequently
   `Spec(R1,E) = Spec(R2,E)` implies `C_arb(R1|E) = C_arb(R2|E)` (states and bits).
2. `C_quot(R|E)` is the number of ordinary full-interface Mealy behavioral equivalence classes
   represented among the `A_E`-reachable states of `R`.
3. `C_arb(R|E) <= C_quot(R|E)` states in the declared model, with equality when the context is
   interface-testing (e.g. `E_full` with injective observation and every input active) and
   strict inequality possible under hidden inputs/outputs or free `DC`.

**Proof.** (1) is Round 4 lane-1 Theorem 1 specialized to a one-state open-loop context; the
free-DC closed-cover characterization is Round 4 lane-2 Theorem 2.1 (Paull–Unger fixed point).
(2) Any Mealy congruence of `R` preserves full-interface output words, hence is valid in every
one-state open-loop context.  The coarsest Mealy congruence is ordinary behavioral equivalence;
any finer quotient has at least as many classes on the same active-reachable states (splitting
classes cannot reduce their number, and every reachable coarse class meets at least one
active-reachable fine class), so the coarsest quotient attains the minimum.  (3) Every full
quotient valid in E gives an arbitrary replacement valid in E, so `C_arb <= C_quot`; strict
witnesses are `R_parity2` vs `R_parity4` under coarse parity observation (`C_arb` 2 states/1 bit
for both, `C_quot` 2 vs 4 states) and the two-state hidden-input fixture under `E_fixed0`
(`C_arb` 1 state/0 bits both, `C_quot` 1 vs 2 states).  `E_full` is interface-testing: equal
restricted observations recover full-interface behavior, so the two minima coincide.  ∎

The `E`-response determination does **not** hold for `C_quot`: `R_parity2` and `R_parity4`
under `E_parity_coarse` (`allowed_inputs={0}`, `mu(b)=b mod 2`) have identical observed output
trace `0,1,0,1,...` for every finite word (verified lengths 0..12 and periodic by induction),
identical `all_cheap` feature vector, yet `C_quot` 2 vs 4 states (`results.json::
fixtures.quotient_relative_pair`).  Therefore no summary computed from the `E`-restricted
response — even the complete infinite response — determines `C_quot`.

### Theorem 2 (Finite-prefix Nerode stabilization is an exact predictor of `C_arb` for total observation)

Let `E` have no `DC`, let `R_E` be the `A_E`-reachable states, and let `equiv_h` be equality of
observed output traces on all words over `A_E` of length `<= h` (equality of depth-`h` response
trees).  Let `k_h` be the number of `equiv_h` classes on `R_E`.

1. `k_h` is nondecreasing and stabilizes by `h <= max(1, |R_E|-1)`.  If `k_h == k_{h+1}` then
   `equiv_h` is the full Myhill–Nerode residual equivalence and
   `C_arb` states `= k_h`, `C_arb` bits `= ceil(log2 k_h)`.
2. For every `h`, `k_h <= C_arb` states, so an unstabilized `k_h` is a lower bound only.
3. For `C_quot`, the analogous statement holds for the full-interface refinement on all states
   (inputs `A`, raw outputs `B`): once the depth-`h` full-interface partition has the same class
   count at `h` and `h+1`, the number of its classes intersecting `R_E` is exactly `C_quot`
   states.

**Proof.** `equiv_{h+1}` refines `equiv_h` because the depth-`(h+1)` tree contains the depth-`h`
tree.  If a refinement round does not split any block (equal block count), applying the same
one-step signature operator again cannot split any block, so the partition is a fixed point and
therefore the coarsest congruence / Myhill–Nerode equivalence on reachable states (standard
partition-refinement theorem; Mealy residual classes from reachable states are in bijection with
replacement states of the minimal observed machine).  A partition of `m` reachable states starts
with one block and each strict refinement increases block count by at least one, giving at most
`m-1` strict increases (for `m=1`, the constant case stabilizes at `h=1`).  Since `equiv_h` is
coarser than the full residual equivalence, `k_h` is at most the number of residual classes, hence
a lower bound.  The `C_quot` argument is identical with `R`'s full interface, then restricting
counted classes to active-reachable states.  ∎

Exact finite verification: exhaustive over all `46,656` three-state tables under `E_full`, the
depth-`h` refinement stabilizes by `h <= 2`, `k_2 = C_arb states = C_quot states`, and every
early equality `k_h = k_{h+1}` equals the cost (`tests/test_r5b_predictors.py::
test_finite_prefix_stabilization_theorem_exhaustive_n3_full`, 0 failures).  On the `n<=3` full
domain this is why the `finite_prefix` group has held-out accuracy `1.000` and zero conflicts,
while every other non-prefix group has held-out accuracy `<1` and explicit collisions.

**Free-DC caveat.** With `DC`, compatibility is not transitive and a partition summary can
overcount the cover optimum.  The Round-4 `S3` fixture has `C_arb = 2` states / 1 bit
(closed cover `{0,1},{0,2}`) versus every partition quotient and the full-interface quotient
`3` states / 2 bits.  Thus finite-prefix partition counts are not a substitute for the
compatibility fixed point + minimum closed cover; deciding the latter is NP-hard in general
(Round 4 lane 2, graph-coloring reduction).

### Theorem 3 (Exact observability-rank prediction in the linear GF(2) class)

Let `S = F_2^n`, `A = F_2^m`, `B = F_2^p`, initial state `0`, and let

```
delta(s,a) = M s + N a,     lambda(s,a) = P s + Q a      (all over GF(2)).
```

Let the active input set `A_E` be a linear subspace `U <= F_2^m`, and let the observation map be
linear, `mu(b) = R b` for a `q x p` matrix `R`.  Define

```
W       = span{ M^k N u : k >= 0, u in U }              (reachable-state direction space)
O_full  = stack_{t=0..n-1}( P M^t )
O_obs   = stack_{t=0..n-1}( R P M^t ).
```

Then, with ranks over GF(2),

```
C_arb   states = 2^{ rank(O_obs |_W) },    C_arb   bits = rank(O_obs |_W),
C_quot  states = 2^{ rank(O_full|_W) },    C_quot  bits = rank(O_full|_W).
```

**Proof.** The state after a word `a_0,...,a_{t-1}` from `0` is
`sum_{j=0}^{t-1} M^{t-1-j} N a_j`, so the reachable set is the union of
`W_t = span{M^k N u : 0<=k<t, u in U}`; `U` is a subspace so `0 in U`, every finite combination
is realized by choosing the corresponding inputs at the matching positions, and Cayley–Hamilton
gives `W = W_n` for `t>=n`, an `M`-invariant linear subspace.  For two states `s,s' in W` and any
common future input word, input and feedthrough terms cancel, so the output difference at step
`t` is `R P M^t (s+s')`.  By Cayley–Hamilton, `O_obs(s+s')=0` for `t=0..n-1` implies
`R P M^t(s+s')=0` for all `t>=0`, so two reachable states have identical future observed
behavior iff their difference lies in `ker(O_obs|_W)`.  Hence the residual behaviors of reachable
states — and therefore the minimum deterministic Mealy state count for the observed response —
are the cosets `W / (W cap ker O_obs)`, of size
`|im(O_obs|_W)| = 2^{rank(O_obs|_W)}`.  The lower bound uses only distinct residual functions, so
allowing nonlinear deterministic replacements cannot beat it; a linear quotient attains it.  The
`C_quot` formula is the same argument for full interface outputs `P` (full-interface quotient
classes are cosets of `ker O_full`), restricted to the reachable `W`.  ∎

Exhaustive check (`fixtures.linear_theorem_check`, also
`tests/test_r5b_predictors.py::test_linear_feedthrough_and_observability_rank_theorem`):
all `4,688` linear regions with `n<=2`, `m=1`, `p in {1,2}` crossed with active subspaces
`{0}`, `{0,1}` and all linear observation maps (identity, coordinate projections, parity, zero)
give `52,032` context instances and `0` mismatches against the generic exact cost solvers.

**Raw scalar Hankel rank is not the observability rank.**  In the same linear class, take
`n=1, M=0, N=1, P=0, Q=1` (feedthrough: `lambda(s,a)=a`, state irrelevant).  `W=F_2`,
`rank(O_obs|_W)=0`, so `C_arb` is 1 state / 0 bits, while the scalar terminal-output Hankel rank
is 2 (`fixtures.linear_feedthrough`): feedthrough `Q` contributes suffix-only rows to the
Hankel matrix.  The exact compact predictor is the observability matrix restricted to the
reachable direction space, not the raw Hankel rank without separating feedthrough.

### Theorem 4 (No fixed-horizon behavioral summary predicts `C_arb` or `C_quot` exactly; delay family)

For `k >= 1`, define `D_k` with states `0..k-1`, initial `0`, inputs `{0,1}`, outputs `{0,1}`,
transition `s -> min(s+1, k-1)` on every input, and output `0` for `s < k-1`, `1` for
`s = k-1`.  Then:

1. Every `D_k` has `C_arb = C_quot = k` states (all states reachable and pairwise
   distinguishable by a future output prefix), hence `ceil(log2 k)` bits.
2. For any fixed horizon `H` and any `k >= H+1`, the observed output word on every input word of
   length `<= H` is the all-zero word; the depth-`h` Nerode class-count profile through any
   fixed horizon `<= H` is constant (`min(k, h+1)`), and all Hankel/cut/marginal/causal-state
   features with horizons `<= H` are identical for all `k >= H+1`.  Consequently **no function
   of the observed response truncated at horizon `H`** (including any combination of the
   tested compact features with horizons `<= H`) determines `C_arb` or `C_quot` exactly on all
   finite machines.  The declared `all_cheap` vector has maximum horizon 5; `D_6, D_7, D_8, D_9`
   have identical `all_cheap` vectors while their `C_arb`/`C_quot` bits are `3,3,3,4`.
3. The family also defeats a deterministic held-out lookup: training on `D_2..D_8` and testing
   on held-out sizes `D_9, D_12` predicts bits `3` (the `D_6..8` value) while the true values are
   `4` (`results.json::fixtures.delay_family.delay_heldout_lookup`).

**Proof.** From initial state `0`, after `j-1` transitions the state is `min(j-1,k-1)`; thus
output step `j` is `0` iff `j < k` and `1` thereafter.  All output and input behavior on words
of length `<= H` is therefore identical for all `k >= H+1`; trace-support, per-time alphabet,
terminal-output Hankel/cut matrices of order `<= H` see only zero entries; depth-`h` state
signatures classify the final state, the preceding `h-1` states, and all earlier states
together, giving `min(k,h+1)` classes independent of `k` once `k >= h+1`; predictive output
distributions/history distributions of horizon `<= H` depend only on these depth-`H` signatures
and the deterministic output trace, so they also coincide.  State distinguishability and cost
formulas are immediate from the distinct future switch times.  ∎

### Theorem 5 (What information is sufficient and necessary)

Within the declared finite deterministic one-state open-loop model:

1. **`C_arb`, total observation (no `DC`)**: sufficient and minimal behavioral statistic is the
   full Myhill–Nerode residual partition of the `A_E`-observed behavior on reachable states;
   its class count is `C_arb` states.  Partition refinement computes it from the explicit induced
   transition table in polynomial time without enumerating response words, and stabilization
   at depth `h` certifies exactness (Theorem 2).  Fixed-horizon truncations cannot be exact
   uniformly over unbounded state counts (Theorem 4).
2. **`C_arb`, free `DC`**: sufficient exact information is the Paull–Unger compatibility fixed
   point together with a minimum closed cover of the reachable induced spec; partition
   equivalence data is insufficient (`S3`, 2-state cover vs 3-state partition).  General
   minimum closed cover is NP-hard (Round 4 lane 2).
3. **`C_quot`**: sufficient exact information is the full-interface behavioral equivalence
   partition of `R` (all interface inputs and raw outputs) plus active-input reachability; the
   count of represented classes is `C_quot` states.  This is not a function of the `E`-restricted
   response (Theorem 1 / parity2–parity4 witness), so no E-response-only summary — however
   expensive — determines it.
4. **No compact summary in the declared class**: no single scalar or fixed-horizon feature vector
   from the tested families (even the union `all_cheap`, even after adding syntactic state count
   and reachable histograms) predicts both costs exactly across all finite machines.  On the
   exhaustive bounded `n<=3` full-observation domain the depth-5 finite-prefix vector happens to
   be exact because it contains a stabilized Nerode partition (`h` beyond `|R_E|-1`), which is a
   bounded-state positive result, not a uniform compact predictor.

## 3. Exact empirical results

### 3.1 Held-out and collision summary

From `results.json::scans.domains` (exact lookup predictor trained on the deterministic 70%
split; collision counts are exact unordered pairs within a split with equal feature value and
different target bits):

| domain | group | feature keys | C_arb conflict keys / held-out pairs / accuracy | C_quot conflict keys / held-out pairs / accuracy |
|---|---|---|---|---|
| `n1_n2_all_contexts` | `output_image_entropy_rank` | 87 | 0 / 0 / 1.0000 | 7 / 4,353 / 0.7599 |
| | `per_time_alphabet` | 48 | 1 / 368 / 0.9544 | 8 / 4,928 / 0.6825 |
| | `finite_prefix` | 22 | 0 / 0 / 1.0000 | 4 / 4,878 / 0.7738 |
| | `hankel_cut` | 22 | 2 / 167 / 0.9901 | 8 / 5,967 / 0.6607 |
| | `causal_state` | 22 | 1 / 161 / 0.9861 | 6 / 5,200 / 0.7460 |
| | `all_cheap` | 106 | 0 / 0 / 0.9960 | 6 / 4,192 / 0.7738 |
| | `all_cheap_plus_syntax` | 130 | 0 / 0 / 0.9960 | 6 / 1,796 / 0.8651 |
| `n1_n2_n3_full` (E_full) | `output_image_entropy_rank` | 135 | 35 / 699,707 / 0.7936 | 35 / 699,707 / 0.7936 |
| | `per_time_alphabet` | 27 | 15 / 12,805,069 / 0.6141 | 15 / 12,805,069 / 0.6141 |
| | `finite_prefix` | 22 | 0 / 0 / 1.0000 | 0 / 0 / 1.0000 |
| | `hankel_cut` | 25 | 9 / 2,529,871 / 0.8611 | 9 / 2,529,871 / 0.8611 |
| | `causal_state` | 20 | 7 / 2,601,168 / 0.8714 | 7 / 2,601,168 / 0.8714 |
| | `all_cheap` | 595 | 0 / 0 / 1.0000 | 0 / 0 / 1.0000 |
| | `all_cheap_no_prefix` | 16 | 16 / 16,723 / 0.9941 | 16 / 16,723 / 0.9941 |
| | `all_cheap_no_prefix_plus_syntax` | 16 | 16 / 4,771 / 0.9941 | 16 / 4,771 / 0.9941 |
| `partial_sample_stride17` | `output_image_entropy_rank` | 108 | 4 / 1,645 / 0.9819 | 39 / 48,435 / 0.7345 |
| | `per_time_alphabet` | 35 | 4 / 1,645 / 0.9819 | 21 / 88,213 / 0.6517 |
| | `finite_prefix` | 25 | 0 / 0 / 1.0000 | 2 / 75,778 / 0.8868 |
| | `hankel_cut` | 8 | 3 / 24,550 / 0.9352 | 6 / 256,837 / 0.5683 |
| | `causal_state` | 23 | 0 / 0 / 1.0000 | 9 / 85,859 / 0.8279 |
| | `all_cheap` | 306 | 0 / 0 / 1.0000 | 6 / 36,550 / 0.8716 |
| | `all_cheap_plus_syntax` | 407 | 0 / 0 / 1.0000 | 10 / 4,330 / 0.9201 |
| | `all_cheap_no_prefix` | 183 | 0 / 0 / 1.0000 | 28 / 45,236 / 0.8238 |
| | `all_cheap_no_prefix_plus_syntax` | 278 | 0 / 0 / 1.0000 | 34 / 5,869 / 0.8722 |

All 152 stored minimal/held-out counterexample pairs in `results.json` were independently
reconstructed and re-verified (feature equality and cost difference) in
`tests/test_r5b_predictors.py::test_results_json_heldout_statistics_and_minimal_pairs`.

Notes on the table:
- On `n1_n2_all_contexts`, C_arb bits are only 0 or 1, and some coarse groups happen to
  separate them at n<=2; the symbols fail at the next state count (see minimal pairs below).
- On `n1_n2_n3_full`, `finite_prefix` and `all_cheap` achieve held-out accuracy 1.000 because
  depth-5 counts contain a stabilized Nerode partition for all 3-state machines (Theorem 2).
  Their C_arb failure appears when the state bound exceeds the horizon: `all_cheap_no_prefix`
  fails already at 2 vs 3 states, and `all_cheap` fails at `D_6` vs `D_9` (Theorem 4).
- On the partial sample, every group (including `all_cheap`, `all_cheap_plus_syntax`, and
  `all_cheap_no_prefix_plus_syntax`) fails for `C_quot` with held-out accuracy `<1`.

### 3.2 Minimal counterexamples in the enumerated domains

All pairs below are exact serialized tables in `results.json` and independently reconstructed
and re-verified in `tests/test_r5b_predictors.py::test_results_json_heldout_statistics_and_minimal_pairs`.

| group / target | domain, context | state counts | cost bits | note |
|---|---|---|---|---|
| `output_image_entropy_rank` / `C_arb` | `n1_n2_n3_full`, `E_full` | 2 vs 3 | 1 vs 2 | minimal in n<=3 domain; no n<=2 pair |
| `per_time_alphabet` / `C_arb` | `n1_n2_n3_full`, `E_full` | 1 vs 2 | 0 vs 1 | minimal total states (1+2=3; no pair with total<3 can differ) |
| `hankel_cut` / `C_arb` | `n1_n2_n3_full`, `E_full` | 1 vs 2 | 0 vs 1 | minimal total states (1+2=3) |
| `causal_state` / `C_arb` | `n1_n2_n3_full`, `E_full` | 1 vs 2 | 0 vs 1 | minimal total states (1+2=3) |
| `all_cheap_no_prefix` / `C_arb` | `n1_n2_n3_full`, `E_full` | 2 vs 3 | 1 vs 2 | combination of output+alpha+hankel+causal |
| `all_cheap_no_prefix_plus_syntax` / `C_arb` | `n1_n2_n3_full`, `E_full` | 3 vs 3 | 2 vs 1 | same syntax size/reach count 3, still collision |
| `all_cheap` / `C_quot` | `n1_n2_and_n3_partial_sample_stride17`, `E_fixed0` | 1 vs 2 | 0 vs 1 | binary smallest n=1 vs2; C_arb 0 both |
| `all_cheap_plus_syntax` / `C_quot` | `n1_n2_and_n3_partial_sample_stride17`, `E_fixed0` | 2 vs 2 | 0 vs 1 | same syntactic size/reach count |
| `finite_prefix` / `C_quot` | partial sample, `E_fixed0` | 1 vs 2 | 0 vs 1 | observed input-0 behavior identical; hidden input-1 raw output differs |
| `all_cheap` / `C_arb` (unbounded) | `E_full`, delay family | `D_6` vs `D_9` | 3 vs 4 | identical `all_cheap` vector; smallest delay-family pair with bit difference; exhaustive n<=3 found no all_cheap C_arb collision, and no pair with both state counts <=6 can collide under full observation because depth-5 refinement stabilizes by n-1; n=4..8 tables were not exhaustively enumerated |
| `all_cheap_plus_syntax` / `C_quot` | `n1_n2_all_contexts`, `E_const_all` | 2 vs 2 | 0 vs 1 | same reachable count and syntax; raw output hidden by observation map |

Specific simple witnesses:
- `per_time_alphabet`, `hankel_cut`, `causal_state` / `C_arb`: 1-state machine outputting `a`
  (0 bits) versus a 2-state machine whose state is temporarily hidden (outputs both symbols at
  all times under per-time projection; Hankel rank 2 and causal summaries 1 class both; costs
  0 vs 1 bit).  Machine tables are in `results.json::scans.domains.n1_n2_n3_full.groups`.
- `output_image_entropy_rank` / `C_arb`: 2-state vs 3-state both with image size 2, one-step
  initial histogram `(0:2)`, zero initial entropy, ranks 0/1/1/1, and identical marginal
  entropy profiles `(0, 0.8113, 0.5436)` and histograms, but `C_arb` 2 vs 3 states (bits 1 vs 2).
- Distributional/causal witness: `R_not_a` vs `R_parity_accumulate` under `E_full` have the
  exact same iid-uniform output process distribution for all lengths (uniform on `{0,1}^n`,
  support `2^n`, total variation 0 for lengths 1..4, triangular bijection), same causal-state
  count 1, causal-state distribution `(1,)`, statistical complexity 0, output-history entropy
  2 bits at length 2, same output image/histogram/entropy/one-step initial rank/Hankel rank 2,
  but `C_arb = C_quot = 1 state/0 bits` vs `2 states/1 bit` (`fixtures.distributional_pair`).
- Free-DC `S3`: `C_arb = 2` states/1 bit vs `C_quot = 3` states/2 bits and every partition
  quotient 3 states/2 bits (`fixtures.s3_free_dc`).
- Linear feedthrough fixture: `C_arb = 1` state/0 bits and observability rank 0 vs raw scalar
  Hankel rank 2 (`fixtures.linear_feedthrough`).
- CA static cut-spectrum collision (imported exact Round-3 engine): open block `w=2,h=1` rules
  90 and 150 have identical exact rational cut ranks on all seven four-party cuts
  `{left_wall:4, right_wall:4, bottom:4, top:4, left_wall+right_wall:16,
  left_wall+bottom:8, left_wall+top:8}`, yet under zero-boundary final-full observation their
  contextual quotient costs are `2` bits (`[4,4]`) vs `1` bit (`[2,2]`)
  (`fixtures.ca_cut_spectrum_90_150`).  This corroborates the Mealy cut-spectrum collisions.

### 3.3 Suite of negative results (what fails and why)

- **Output image / rank / entropy**: fail for `C_arb` at 2 vs 3 states (equal one-step image,
  histogram, initial entropy, initial/reach ranks, marginal entropy profiles) and fail for
  `C_quot` at 1 vs 2 states under `E_fixed0`; held-out accuracies 0.794 (`C_arb`, full n<=3)
  and 0.735 (`C_quot`, partial sample).
- **Per-time alphabet projection**: fails at minimal 1 vs 2 states for `C_arb` (0 vs 1 bit) and
  for `C_quot`; held-out accuracies 0.614 / 0.652.
- **Finite-prefix/trace/automaton summaries**: exact on the bounded n<=3 total-observation
  domain when depth reaches stabilization (a positive bounded-n theorem), but fail for `C_quot`
  under hidden raw outputs/inputs at 1 vs 2 states (held-out 0.887 partial sample) and fail for
  `C_arb` on unbounded state counts via `D_6` vs `D_9` (Theorem 4). With free `DC`, partition
  counts overcount the closed-cover optimum (`S3`).
- **Observability/Hankel ranks and cut spectra**: generic scalar Hankel rank fails even in the
  linear class due to feedthrough (`R_linear_feedthrough`); generic Hankel/cut summaries fail at
  minimal 1 vs 2 states (0 vs 1 bit) and held-out 0.861/0.568; CA cut spectra collide for rules
  90/150 with costs 2 vs 1 bits.  Only the restricted linear observability rank restricted to
  the reachable difference space is exact inside the linear class (Theorem 3).
- **Causal-state summaries**: fail for `C_arb` at 1 vs 2 states (0 vs 1 bit) and for the exact
  distributional pair with identical output process/causal states/statistical complexity; held-out
  accuracy 0.871 (`E_full`), 0.828 (`C_quot`, partial).  Distributional/causal-state equality
  is strictly weaker than pointwise exact response equality.
- **Combinations**: `all_cheap_no_prefix` fails for `C_arb` at 2 vs 3 states (held-out 0.994);
  `all_cheap_no_prefix_plus_syntax` fails at 3 vs 3 states (same syntax count/reachability);
  `all_cheap` fails for `C_arb` at `D_6` vs `D_9` and for `C_quot` at 1 vs 2 states
  (`E_fixed0`); `all_cheap_plus_syntax` and `..._and_reachable_hist` still fail for `C_quot` at
  2 vs 2 states (`E_const_all` / `E_fixed0`), held-out accuracy 0.865/0.920.  Adding syntactic
  state counts or reachable histograms does not rescue prediction.

### 3.4 Positive restricted-class exact predictors

1. **Total observation, full finite machine information** (Theorem 2): partition refinement to
   stabilization (depth `<= |R_E|-1`) gives exact `C_arb`; on bounded state count `n<=N` the
   depth-(`N-1`) Nerode count profile is an exact compact predictor (verified exhaustively for
   `n<=3`).
2. **Linear GF(2) class** (Theorem 3): observability rank restricted to the controllable
   subspace `W` gives exact `C_arb`/`C_quot` bits; verified on 4,688 systems / 52,032 instance
   contexts, 0 mismatches.
3. **Trivial/full contexts**: `E_dc_all`/`E_const_all` give `C_arb=1` state/0 bits for every
   region; `E_full` makes `C_arb = C_quot =` ordinary Mealy minimization; `E` interface-testing
   gives cost equality `C_arb = C_quot` (Theorem 1).

## 4. Limitations and open risks

- **Scope:** one-state open-loop partial-observation contexts only; no feedback/stateful
  environments, no finite-horizon layered cost, no probabilistic/approximate replacement
  classes.  `C_arb` formulas rely on Round-4 free-DC closed-cover semantics with total
  transitions; UNDEF/abort semantics is not analyzed here.
- **Finite evidence:** exhaustive domains are `n<=2` across six contexts and all `46,656`
  three-state tables under `E_full`; partial-context n=3 results use a deterministic stride-17
  sample (`2,745` tables).  No asymptotic claim is made; held-out accuracies are exact counts on
  these finite domains, not generalization bounds.
- **Minimality scope:** "minimal counterexample" pairs are minimal in the declared enumerated
  domains (`n<=3`, plus specific structural arguments for the delay family and the 1 vs 2 state
  binary bounds).  Pairs with total states `>3` involving unenumerated `n>=4` tables are not
  exhaustively ruled out, except where Theorem 2's stabilization bound proves no collision
  exists for `n<=6` under `all_cheap`; the smallest delay-family bit-difference pair is `D_6` vs `D_9` (total 15 states), while n=4..8 tables were not exhaustively enumerated, so no global minimality beyond the delay family and n<=3 domain is claimed.
- **Linear theorem:** stated for linear (zero-offset, zero-initial) regions with linear
  observation map and linear-subspace active inputs.  Affine offsets, arbitrary active input
  subsets, and nonlinear observation maps are outside the proved theorem; exhaustive checks
  cover `n<=2, m=1, p in {1,2}` only.
- **Causal-state summaries** are finite-horizon truncated versions (`H=2,L=2` for output
  histories; `H=2` for state predictive partitions), not full infinite-horizon epsilon-machines;
  the distributional counterexample uses exact all-length output distributions, so the negative
  conclusion is stronger than the truncated feature alone.
- **CA cut fixture** uses the existing `experiments.contextual_ca` exact quotient engine for the
  declared CA block context (`w=2,h=1`, zero-boundary final-full); its cost unit is the CA
  layer-quotient persistent bits, not the lane's Mealy `C_arb`/`C_quot`; it is included only as
  an independent cut-spectrum collision witness.
- **Run time:** full `python3 -m experiments.r5b_predictors.run_all` takes ~40s on this machine;
  `pytest tests/test_r5b_predictors.py` takes ~15s (recomputes small domains, linear theorem,
  and exhaustive n=3 finite-prefix check; loads committed n=3 results for the large scan).

## 5. Reproduction

```
python3 -m experiments.r5b_predictors.run_all       # writes results.json (~40s)
pytest -q tests/test_r5b_predictors.py             # 10 tests, ~15s
```

Key artifacts:
- `experiments/r5b_predictors/core.py` — exact costs, partition refinement, closed cover,
  binary machine enumeration.
- `experiments/r5b_predictors/summaries.py` — declared feature definitions/groups.
- `experiments/r5b_predictors/linear.py` — linear observability-rank theorem/check.
- `experiments/r5b_predictors/fixtures.py`, `fixtures_results.py` — named witnesses.
- `experiments/r5b_predictors/scan.py` — deterministic domains, split, collisions, held-out.
- `experiments/r5b_predictors/results.json` — machine-readable results and serialized pairs.
