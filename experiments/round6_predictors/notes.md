# Round 6 lane 3 — Compact predictors and query/communication lower bounds

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted.
All computations in `experiments/round6_predictors/` are exact integer/table arithmetic
(no floating point, SVD, sampling, or unbounded search). Machine-readable outputs are
in `experiments/round6_predictors/results.json`; claims are in
`experiments/round6_predictors/claims.tsv`.

## 0. Answer in one paragraph

The unrestricted exact-prediction problem has no cheap summary in any of the declared
access models: on `n`-state total deterministic binary Mealy machines, any deterministic
table-query algorithm predicting exact `C_arb` or `C_quot` needs `n` queries in the worst
case (and `n <= Q(n) <= 4n`; exact minimax at `n=2` is `6`), and an `n=k+1`-state INDEX
family proves that deterministic one-way communication from the bit-holding party to the
selector-holding party needs exactly `k = n-1` bits for either cost. On the restricted
unary-context class (one active input, singleton initial state, total observation on the
active-reachable trajectory), there is a genuinely cheap exact predictor: the observed
output stream has a minimal preperiod `p >= 0` and period `q >= 1`, the two-integer summary
`(p, q)` has at most `2*ceil(log2(n+1))` bits, is computable with at most `2n`
table-entry queries, and satisfies `C_arb states = p + q` (bits `ceil(log2(p+q))`); when
the full interface is also unary, `C_quot states = p_raw + q_raw` from the raw output
stream, with equality `C_arb=C_quot` under injective observation. Small exact boundaries
show why the restrictions matter: free `DC` breaks literal `p+q` (`2` vs `C_arb=1`),
hidden inputs break prediction of `C_quot` from the unary stream (`1` vs `2` states), and
a 3-dimensional affine/nonzero-initial linear GF(2) machine breaks both the Round-5B
zero-initial rank formula (`1` vs `4` states) and its naive difference-span generalization
(`8`/`3` bits vs `4`/`2` bits).

## 1. Declared model and explicit definitions of "cheap"

Reuse the Round-5B exact model (`experiments/r5b_predictors/core.py`): a finite total
deterministic Mealy region `R = (S, A, B, delta, lambda, S0)` and a one-state open-loop
partial-observation context `E = (A_E, mu)` with unbounded horizon; `DC` is free don't-care.
`C_arb(R|E)` is the minimum states of an arbitrary total deterministic replacement valid in
`E` (observed Mealy minimum when no `DC` appears on active-reachable cells, minimum closed
cover otherwise); `C_quot(R|E)` is the number of ordinary full-interface Mealy equivalence
classes represented among the `A_E`-reachable states; bits `= ceil(log2 states)`, `0` for
one state. All costs in this lane are computed by exact `cost_summary`.

"Cheap" is ambiguous unless the access model is declared, so we fix five explicit notions:

1. **Size-cheap summary (central):** a map machine -> `s(n)` bits. With unrestricted
   centralized computation, `ceil(log2 n)` bits always suffice because cost states lie in
   `{1..n}`; therefore a size-only lower bound is trivial and not claimed. Size lower
   bounds below are one-sided/distributed (model 3).
2. **Query-cheap:** a deterministic oracle algorithm that reads transition/output table
   entries one at a time, with worst-case `q(n)` queries.
3. **One-way-cheap:** Alice holds one declared part of the table description, Bob holds the
   other part and knows the public constants; Alice sends one deterministic message of
   `s(n)` bits, Bob outputs the exact cost.
4. **Horizon-cheap:** the summary may use the observed response only on words of length
   `<= H` (or simulate at most `H` steps). Round 5B's delay family already gives the
   negative result; the unary chain here gives the matching `H >= n-1` witness.
5. **Time-cheap:** polynomial time in the explicit table size. Without `DC`, exact
   `C_arb` and `C_quot` are polynomial-time computable by partition refinement; with free
   `DC`, exact `C_arb` is NP-hard by the Round-4 lane-2 graph-coloring reduction
   (`experiments/context4_partial/notes.md` §6), inherited here as a conditional time
   lower bound.

**Full prefix tables are not counted cheaply without analysis.** For binary inputs and
`n` states, the depth-`(n-1)` observed behaviour tree contains `sum_{t=0}^{n-1} 2^t =
2^n - 1` input words and requires up to `n(2^n - 1)` simulation steps; even the stabilized
depth-`(n-1)` Nerode count profile is exponential in `n`. In the unary context the prefix
of horizon `H` is only `H` symbols (linear, not logarithmic), and the unary chain below
shows `H >= n-1` is required to separate `n`-state from smaller machines. Our unary
summary `(p,q)` has only `2*ceil(log2(n+1))` bits and is exact for the unbounded horizon.

## 2. Theorems

### Theorem 1 (Unary-context exact compact predictor) — proved

Let `R` be a finite total deterministic Mealy machine with singleton initial set
`S0={s0}` and let `E=(A_E,mu)` have singleton active input `A_E={a}`. Assume observation
is total on the active-reachable trajectory (no `DC` label appears among
`mu(lambda(s_t,a))`, where `s_0=s0`, `s_{t+1}=delta(s_t,a)`). Let

```
y_t = mu(lambda(s_t, a))         (observed output stream)
r_t = lambda(s_t, a)             (raw output stream)
```

and let `(p,q)` be the minimal preperiod and period of `y` (`p>=0` minimal, then `q>=1`
minimal, such that `y_{t+q}=y_t` for all `t>=p`). Let `n=|S|`. Then:

1. `C_arb(R|E) states = p + q`, and `C_arb(R|E) bits = ceil(log2(p+q))`.
2. `p + q <= n`; the summary `(p,q)` fits in `2*ceil(log2(n+1))` bits and is computed by
   a deterministic algorithm making at most `2n` table-entry queries:
   follow `s_0,s_1,...` until the first repeated state (at most `n` distinct states),
   reading `delta(s_t,a)` and `lambda(s_t,a)` at each visited state; state preperiod
   `mu` and cycle length `lam` satisfy `mu+lam <= n`, and `(p,q)` is obtained by testing
   the bounded ranges `0<=p<=mu`, `1<=q<=lam`.
3. If additionally `|A|=1` (no hidden interface inputs) and the raw stream has minimal
   preperiod/period `(p_raw,q_raw)`, then `C_quot(R|E) states = p_raw + q_raw` and bits
   `= ceil(log2(p_raw+q_raw))`. If `mu` is injective on active-reachable raw outputs,
   `(p,q)=(p_raw,q_raw)` and `C_arb=C_quot`.

**Proof.**
(1) Since `A_E={a}`, every future input word has the form `a^k`. The observed residual
behaviour of a reachable state `s_t` on all continuations is exactly the suffix
`y[t:] = (y_t,y_{t+1},...)`. With no `DC`, the exact minimum replacement state count
equals the number of distinct observed residual behaviours among active-reachable states
(standard Mealy minimization / Round-5B Theorem 2 without `DC`).

We count distinct suffixes of an eventually periodic stream with minimal `(p,q)`. The
states `s_t` visited by the trajectory have preperiod `mu` and cycle length `lam` with
`mu+lam <= n`; the output stream from index `mu` is `lam`-periodic, so a finite `(p,q)`
exists with `p<=mu`. For `t,u >= p`, `y[t:]=y[u:]` iff `q | (u-t)`: if
`d=u-t` then `y_{t+j}=y_{u+j}` for all `j`, so `d` is a period of the purely periodic
tail `y[p:]`; since `q` is its minimal period and for an infinite periodic word the
periods are exactly the multiples of the minimal period, `q|d`; conversely `q|d` gives
suffix equality. Thus there are exactly `q` suffix classes among positions `>=p`. No
suffix at `t<p` equals another suffix: if `y[t:]=y[u:]` with `t<u`, then `d=u-t` is a
period of `y` from `t`, so `y` is purely periodic from `t`; if `u>=p`, `y[t:]` equals the
purely periodic suffix `y[u:]` and is purely periodic from `t`. In either case `p` would
not be minimal. Hence the suffix-class count is exactly `p+q`.

(2) `y` from `mu` is `lam`-periodic, and `y[p:]` is a cyclic shift of the primitive period
block of `y[mu:]`; the minimal period `q` of `y[p:]` equals the minimal period of
`y[mu:]` and divides any period of that tail, in particular `q | lam` and `q <= lam`.
Together with `p<=mu`, `p+q <= mu+lam <= n`. Encoding two integers in `0..n` takes
`2*ceil(log2(n+1))` bits. The trajectory algorithm reads two entries per distinct visited
state and visits at most `n` states; the period search over `0<=p<=mu`, `1<=q<=lam`
checks only the direct finite preperiod and one full `lam`-block of residues, so it is
exact. ∎

(3) With `|A|=1`, a full-interface input word is also just `a^k`, and full-interface
equivalence of reachable states is equality of raw suffixes `r[t:]`. The identical suffix
argument gives `p_raw+q_raw` represented classes, which is `C_quot` by Round-5B Theorem 1
(full-interface behavioral equivalence is the coarsest Mealy congruence). Injectivity of
`mu` makes `y[t:]` equality equivalent to `r[t:]` equality; rank/count equality follows.
∎

**Relation to the Round-5B linear rank theorem (positive context, not reproved here).**
Round-5B proved that for zero-initial zero-offset GF(2)-linear regions with linear
observation and linear-subspace active inputs, `C_arb bits = rank(O_obs|W)` and
`C_quot bits = rank(O_full|W)`, where `W = span{M^k N u}`; that rank is a
`O(log n)`-bit summary computed in polynomial time from an `n^2`-bit matrix description,
even though the explicit Mealy table has `2^n` states. The query lower bound below is on
explicit tables, so it does not contradict the succinct-description linear theorem; the
affine counterexample in §3.3 shows the zero-initial/zero-offset hypothesis is necessary
for the rank formula.

### Theorem 2 (Deterministic query lower bound) — proved

Let `n >= 2` and consider the class of all `n`-state binary total deterministic Mealy
machines with full observation `E_full` (all inputs `{0,1}` active, identity raw
observation) and initial state `0`, accessed by deterministic single-entry queries to
`delta(s,a)` and `lambda(s,a)`.

1. Any algorithm that outputs exact `C_arb states` or `C_arb bits` on every `n`-state
   machine requires at least `n` table-entry queries in the worst case. The same holds
   for `C_quot states`/bits.
2. Consequently `n <= Q(n) <= 4n`, where the upper bound reads all `2n` transitions and
   `2n` outputs and runs Mealy minimization; no `o(n)`-query exact predictor exists.
3. Restricting the same argument to unary active input `{a}` gives `n <= Q_unary(n) <= 2n`
   for `C_arb` (and for `C_quot`), with upper bound `2n` from Theorem 1's trajectory
   algorithm.

**Proof.** Define the `n`-state chain machine `M_n` on states `0..n-1`:

```
delta(i,0) = min(i+1, n-1),   delta(i,1) = i,
lambda(i,0) = 0,              lambda(i,1) = 1 iff i = n-1.
```

All states are reachable from `0` by input `0`. For `i<j<n-1`, the word
`0^{n-1-j}1` outputs `1` from state `j` (after reaching `n-1`) and `0` from state `i`
(which has not reached `n-1`); for `j=n-1` the word `1` outputs `1` from `n-1` and `0`
from any `i<n-1`. Hence all `n` states are pairwise distinguishable, so
`C_arb(M_n)=C_quot(M_n)=n`.

For each `s in {0,...,n-2}`, let `M_n^{(s)}` differ from `M_n` only at
`delta(s,0)`, setting it to `0`. Then the reachable subset is `{0,...,s}`, all its
outputs on both inputs are `0`, and the subset is closed; all reachable states are
full-interface equivalent, so `C_arb=C_quot=1`. Let `M_n^{(lam)}` differ from `M_n` only at
`lambda(n-1,1)`, setting it to `0`; again every raw output is `0`, so all states are
equivalent and `C_arb=C_quot=1`.

Thus `M_n` differs from a machine with different `C_arb` and different `C_quot` in each
of the `n` single entries `{delta(0,0),...,delta(n-2,0),lambda(n-1,1)}`. If a
deterministic algorithm makes fewer than `n` queries on `M_n`, one such entry `e` is
unqueried; on `M_n` and on the corresponding variant the entire answer transcript is
identical, so the algorithm returns the same value although the true costs `n` and `1`
differ. Contradiction. The unary chain is the same construction with a single input `a`:
`delta(i,a)=min(i+1,n-1)`, `lambda(i,a)=1` iff `i=n-1`; its raw/observed stream is
`0^{n-1}1^infinity`, so `(p,q)=(n-1,1)` and costs `n`; the same `n` entries lowered to
`0` make the machine constant-stream with costs `1`. ∎

Exact small values from bounded exhaustive decision-tree minimax (implemented in
`bounds.py`): for `n=2` full binary machines the exact optimal worst-case number of
queries is `6`; for unary machines it is `3` at `n=2` and `6` at `n=3`, matching the
`2n` upper bound at `n=3`.

### Theorem 3 (One-way communication lower bound: INDEX family) — proved

For `k >= 1`, let `n=k+1`. Define the family `M_{x,i}` indexed by Alice input
`x=(x_1,...,x_k) in {0,1}^k` and Bob input `i in {1,...,k}`:

```
states 0..k, inputs {0,1}, outputs {0,1}, initial 0,
public: delta(0,1)=0;  delta(j,0)=0, delta(j,1)=j  for j=1..k;
        lambda(0,0)=lambda(0,1)=0;  lambda(j,0)=0, lambda(j,1)=x_j  for j=1..k;
Bob's entry: delta(0,0)=i.
```

Then `C_arb(R_{x,i}|E_full)=C_quot(R_{x,i}|E_full)=1` if `x_i=0` and `2` if `x_i=1`
(bits `0` vs `1`). Any deterministic one-way protocol in which Alice sends a message
depending only on `x` to Bob (who knows `i`) and Bob outputs exact `C_arb` or `C_quot`
(states or bits) requires at least `k=n-1` bits; sending `x` itself achieves exactly `k`
bits. Equivalently, any summary of Alice's part alone that combines with Bob's `i` to
predict the exact cost needs at least `k` bits.

**Proof.** From initial `0`, `delta(0,0)=i` and all other transitions out of `0` and `i`
stay in `{0,i}`, so the active-reachable set is exactly `{0,i}`. If `x_i=0`, every
output on both reachable states and both inputs is `0` and the set is closed; both states
have identical full-interface all-zero behaviour, giving one class and `C_arb=C_quot=1`.
If `x_i=1`, `lambda(i,1)=1` while `lambda(0,1)=0`, so the two reachable states are
full-interface distinguishable; hence `C_arb=C_quot=2`.

For the lower bound, the communication rows `x -> (x_1,...,x_k)` (columns `i=1..k`) are
all distinct: for `x != x'` choose `i` with `x_i != x'_i`; the target cost differs at
column `i`. If two Alice inputs send the same message, Bob seeing that message and that
column `i` would have to output two different costs. Thus there are `2^k` distinct
messages, requiring at least `k` bits. Sending all `k` bits and returning `x_i` attains
it. ∎

**Direction caveat.** The bound is for Alice (holding the `x_j` output bits) -> Bob
(holding selector `i`). In the opposite direction Bob can send `i` in `ceil(log2 k)` bits
and Alice returns `x_i`, so the opposite one-way complexity is `O(log k)`. No two-way
lower bound is claimed from this family.

### Time-complexity boundary — proved / inherited

Without `DC` on active-reachable cells, exact `C_arb` is observed Mealy minimization and
exact `C_quot` is full-interface minimization, both polynomial-time via partition
refinement on the explicit table. With free `DC`, deciding `C_arb <= k` is NP-complete by
Round-4 lane-2's graph-coloring reduction (`experiments/context4_partial/notes.md`
Theorem 6.1); hence exact prediction is NP-hard in that model. Our unconditional lower
bounds are the query and one-way-communication bounds above; no unconditional
superpolynomial time lower bound is claimed.

## 3. Exact small examples, verifications, and counterexamples

### 3.1 Exhaustive unary theorem verification

`run_all.check_unary_theorem_exhaustive(max_n=4)` enumerates all `n`-state unary
binary-output machines for `n=1..4` (all transition functions, all output functions, all
singleton initial states) crossed with both total observation maps up to label renaming
(identity and constant), a total of `4 + 64 + 1,296 + 32,768 = 34,132` machine-context
instances. Exact `cost_summary` agrees with the `(p+q, p_raw+q_raw)` predictions on every
instance (`0` mismatches for `C_arb` and `0` for `C_quot`); the maximal trajectory length
is exactly `n` and maximal summary size is `2*ceil(log2(n+1))` bits.

Explicit positive examples (`fixtures.unary_positive_examples`):

| fixture | states | observed stream | `(p,q)` | summary bits | exact `C_arb` states/bits |
|---|---|---|---|---|---|
| `constant_zero` | 1 | `0,0,...` | `(0,1)` | 2 | 1 / 0 |
| `period2_alternating` | 2 | `0,1,0,1,...` | `(0,2)` | 4 | 2 / 1 |
| `preperiod2_period2` | 4 | `x,y,a,b,a,b,...` | `(2,2)` | 6 | 4 / 2 |
| `unary_chain4` | 4 | `0,0,0,1,1,...` | `(3,1)` | 6 | 4 / 2 |

### 3.2 Query and communication finite evidence

- Chain families for `n=2..7`: base machine cost is `(C_arb,C_quot)=(n,n)`; all `n`
  single-entry variants have cost `(1,1)`; every critical entry is distinct. Unary chain
  behaves identically (`results.json::query_lower_bound`).
- Exact minimax values: full binary `n=2 -> 6` queries; unary `n=2 -> 3`, `n=3 -> 6`.
- INDEX family for `k=1..4`: `2, 8, 24, 64` instances, `0` cost mismatches, and exactly
  `2^k` distinct communication rows for `k=1,2,3,4` (`results.json::one_way_communication`).

### 3.3 Boundary counterexamples (exact)

1. **Free `DC` breaks the literal `(p,q)` formula** (`fixtures.unary_dc_counterexample`):
   states `{0,1}`, transitions `delta(0,a)=delta(1,a)=0`, outputs `lambda(0,a)=0`,
   `lambda(1,a)=1`, initial `1`, observation map `0 -> DC`, `1 -> "A"`. The observed stream
   is `A, DC, DC, ...`; literal minimal period/preperiod is `p=1,q=1`, so `p+q=2`, but
   free-DC `C_arb=1 state / 0 bits` (a single state outputting `"A"` is valid; it only
   matches the initial specified `"A"` and DC imposes no later constraint) while
   `C_quot=2 states / 1 bit` (raw outputs of states 0 and 1 are distinct). Theorem 1
   therefore requires total observation (no `DC`).
2. **Unary stream does not determine `C_quot` with hidden inputs**
   (`fixtures.unary_hidden_input_cquot_pair`): two 2-state machines with inputs `{0,1}`,
   active input only `0`, and observation map sending both raw outputs to the same label
   `"A"`. Both have observed stream `A,A,...` (`p=0,q=1`) and exact `C_arb=1 state/0 bits`.
   The first has all raw outputs `0` and `C_quot=1`; the second has raw output `1` at
   `(state 1, input 1)` and `C_quot=2`. Thus `C_quot` needs the raw/full-interface
   behavior when `|A|>1`; `unary_summary` returns `None` for that prediction.
3. **Affine/nonzero-initial GF(2) linear machine breaks naive rank formulas**
   (`fixtures.affine_nonzero_initial_linear_evidence`): dimension `n=3`, state space
   `F_2^3`, `M` row bitmasks `(7,1,2)`, `N=0`, transition offset `c=1`, `P=identity`
   rows `(1,2,4)`, `Q=0`, `d=0`, initial `0`. The reachable orbit is `{0,1,2,4}` (4
   states), exact `C_arb=C_quot=4 states / 2 bits`. Round-5B's zero-initial direction
   space `W=span{M^k N u}=0` predicts `1 state / 0 bits`; the naive difference-span
   generalization `span{s-s'}=F_2^3` has observable rank `3` and predicts
   `8 states / 3 bits`. Both fail; affine offsets/nonzero initial orbits are outside the
   5B rank theorem.

## 4. Why full prefix tables are not counted as cheap

- For binary inputs, the full depth-`(n-1)` observed behaviour tree has `2^n - 1` input
  words (and up to `n(2^n-1)` simulation steps), exponential in `n`; it is not a cheap
  size or query summary. The unary trajectory prefix of horizon `H` has `H` symbols so is
  only linear, and the unary chain `U_n` has its first `1` at time `n-1`, so any prefix
  summary exact on all `n`-state unary machines needs `H >= n-1`.
- In contrast, the unary `(p,q)` summary has `2*ceil(log2(n+1))` bits (logarithmic) and
  is exact for the unbounded horizon; computing it by trajectory simulation uses at most
  `2n` table queries, and the deterministic lower bound is `n` queries, so the query cost
  is tight up to a factor of `2` in the unary case and within `[n,4n]` in the full binary
  case.
- Centralized size alone cannot be lower-bounded beyond `ceil(log2 n)` because the answer
  has at most `n` values; our nontrivial size lower bound is the one-sided communication
  `s >= k` of Theorem 3.

## 5. Limitations and open risks

- **Unary theorem scope:** singleton initial state, singleton active input, total
  observation on the active-reachable trajectory only. Multiple initial states would
  require one `(p,q)` pair per initial trajectory plus cross-suffix comparisons; not
  covered. Free `DC` unary closed cover is not characterized by `(p,q)` (counterexample in
  §3.3); the minimum closed cover for unary partial streams is left open.
- **`C_quot` scope:** Theorem 1(3) requires `|A|=1` (or a full-interface summary, which is
  not cheaper than the reachable table). With `|A|>1`, the unary stream cannot determine
  `C_quot` (counterexample in §3.3).
- **Query lower bound constants:** the proved general lower bound is `n` queries while
  the exact `n=2` minimax is `6` and the generic upper bound is `4n`; the exact constant
  for `n>=3` is open (bounded minimax was only run for `n=2` full and `n=2,3` unary). The
  key non-asymptotic claim is `Omega(n)` (no sublinear exact predictor), not a tight
  constant.
- **Communication model:** deterministic one-way only, and direction-specific; the INDEX
  family has `O(log k)` complexity in the opposite one-way direction, and no two-way
  lower bound is claimed. Randomized protocols and variable-length message accounting are
  outside this lane.
- **Affine boundary:** the counterexample refutes naive rank extrapolation only; no
  corrected exact predictor for general affine/nonzero-initial GF(2) systems is proved
  here. The reachable set of an affine system is a union of cosets rather than a linear
  subspace, and its observed image can have non-power-of-two size (exact 4 in the
  fixture, while difference-span rank predicts 8), so rank alone is insufficient.
- **Finite evidence:** exhaustive unary evidence is `n<=4` (34,132 instances); exact
  minimax values are `n=2` full and `n=2,3` unary; the general theorems are proved for
  arbitrary `n`; no asymptotic exponent is inferred from finite enumerations.

## 6. Reproduction

```
python3 -m experiments.round6_predictors.run_all       # writes results.json (~3s)
python3 -m pytest -q tests/test_round6_predictors.py   # 10 tests, ~3s
```

Key artifacts:
- `experiments/round6_predictors/core.py` — unary trajectory/minimal preperiod-period and
  `unary_summary`.
- `experiments/round6_predictors/bounds.py` — chain and unary-chain query witnesses, INDEX
  one-way family, bounded exact minimax DP.
- `experiments/round6_predictors/fixtures.py` — positive examples and boundary
  counterexamples.
- `experiments/round6_predictors/run_all.py` — deterministic driver writing `results.json`.
- `experiments/round6_predictors/results.json` — exact machine-readable outputs.
