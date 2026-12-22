# Round 6 lane 10 — adversarial synthesis of the frontier theorems

Status labels follow the repository protocol: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.  All
computations in this lane are exact integer, GF(2), Boolean or `fractions.Fraction`
rational arithmetic; no floating-point SVD, sampling or timing is used as a
certificate.  This lane imports no Round-6 sibling module; sibling worktree
snapshots were read-only audited and hashed in `external_spot_checks.json`.

## Reproduction

```bash
python3 -m experiments.round6_adversarial.run_all
python3 -m pytest -q tests/test_round6_adversarial.py
```

`run_all` writes `results.json` in about 1.9 s and fails if any certificate
assertion fails.  The 13-test suite runs in about 3.1 s.  `external_spot_checks.json`
records SHA-256 hashes of the nine uncommitted sibling worktrees at audit time,
the pure-function spot checks that were run with `PYTHONDONTWRITEBYTECODE=1`,
and independent cross-checks.

## 0. What was attacked, and verdict in one paragraph

The Round-6 lanes mostly prove correct finite theorems, but several natural
stronger readings fail.  A time-invariant replacement is **not** the layered
residual index: its exact minimum is a compatible closed-partition problem on
occurrence prefixes, with minimal horizon-2 gaps `0→1` bit (12/64 trees) and
`1→2` bits (24/64 trees), and an unbounded `0` vs `ceil(log2 T)` bit separation
on an input-independent phase chain; reduced OBDD width and total OBDD node
count bracket it but neither equals it.  Under feedback/partial observation the
Round-5 equality chain splits: trace restriction alone gives a full-observation
`0` vs `1` bit witness, free DC gives minimal `1` vs `2`/`3` state separations,
and hidden raw-output steering makes prescribed (`0` bits) and coupled (`1`
bit) validity differ at horizon 2.  Bounded-horizon predictor summaries fail
even with full per-state depth-5 behavior and syntax (`D_7` vs `T_7`: identical
trees/size, `C_arb` 7 vs 6).  Complete cut profiles do not determine CP rank
(GHZ3/W3 and GHZ4/W4, all `k`); the Rule-90/102 dihedral gap is an artifact of
restricting input/output port permutations (explicit non-dihedral identity for
every odd `t`).  Additive CA Frobenius/DAG compression is exact but has real
small-width reversals and ring-cancellation edge cases (`Rule 90` on ring `w=8`
has `F^8=0`; `Rule 150` has `F^8=I`).  Independent-type library selection is
knapsack (weak NP-hard, polynomial in the explicit CA catalog), not strong
NP-hard set cover; variable-size caching is NP-hard-like and breaks Belady.
Cascade error is not controlled by component TV alone (`TV=0` components with
joint trace `TV=1` and expected Hamming growing with `T`; one wrong feedback
transition produces `T-1` trace errors).  Causal-state count exceeds minimal
generator size unboundedly even for finite stationary rational processes (2
hidden states, `M` recurrent causal states), with empty-history/support
conventions shifting counts by one.

## 1. Time-invariant vs layered/free-clock replacement

### 1.1 Exact definitions

For a deterministic depth-`T` response tree with full input/output observation:

- layered free-clock arbitrary replacement cost is `Q = max_t q_t`, where
  `q_t` is the number of distinct residual output trees at layer `t`
  (`q_T = 1`), persistent bits `ceil_log2 Q`;
- time-invariant (stationary) minimum `N_T` is the minimum number of states of
  a total Mealy machine with an initial map matching every word of length `T`.
  A state is a block of **occurrence prefixes** `w` of length `<=T`; a block
  is admissible iff all member prefixes are pairwise compatible on their
  common residual words and, for each input `a`, all children of members with
  `len(w)<T` lie in one common block.  This is a compatible closed partition
  on the occurrence tree, with depth-`T` leaves fully don't-care.

### 1.2 Bounds and minimal separations (exact)

For every response tree, `q <= N_T <= (# distinct nonterminal residual keys)
<= sum_{t<T} q_t <= T q`, and `N_T <= (# occurrence situations)`.  (Counting
terminal leaf keys adds one unused empty-residual key.)  The exhaustive 64 depth-2 binary
trees (cross-checked against all 516 one/two-state Mealy machines) give:

| layered states/bits | time-invariant states/bits | number of trees |
|---|---|---:|
| 1 / 0 | 1 / 0 | 4 |
| 1 / 0 | 2 / 1 | 12 |
| 2 / 1 | 2 / 1 | 24 |
| 2 / 1 | 3 / 2 | 24 |

Depth 1 has no gap (all 4 trees `1→1`).  Named minimal witnesses:

- `constant_phase_01`: `y_0=0, y_1=1` input-independent: layered `q=[1,1,1]`
  (0 bits), `N_T=2` (1 bit).  Including the unused terminal leaf key gives
  `distinct_residual_keys=3` but `N_T=2`; shallow and deep compatible prefixes
  merge, and identical leaf occurrences may split across blocks.
- `repeat_first_input`: `y_0(a)=a`, `y_1(a,a')=a`: `q=[1,2,1]` (2 states,
  1 bit), `N_T=3` (2 bits).
- `occurrence_split_leaves`: `y_0(a)=0`, `y_1(0,a')=0`,
  `y_1(1,0)=0,y_1(1,1)=1`: `q=[1,2,1]`, `N_T=2`, but there are 3 distinct
  nonterminal residual keys (4 including the terminal leaf); the four
  identical empty-residual leaf occurrences must be split across two blocks
  to obtain `N_T=2`.

**Refuted readings:** “time-invariant optimum equals the layered residual
index”, “equals the reduced residual DAG node count”, or “collapsing identical
residual keys is safe”.  Nonterminal residual-key count (3 vs 2 on
`occurrence_split_leaves`) and leaf-key-inclusive counts (3 vs 2; 4 vs 2) both
fail to match `N_T`.  An
implementation that collapses residual keys overestimates `N_T` (our first
buggy key-collapsed solver gave 3 instead of 2 on `constant_phase_01`; the
occurrence-prefix solver and brute-force machine enumeration agree).

### 1.3 Unbounded separation and clock accounting (proved)

For horizon `T`, the input-independent phase tree `y_t = 1 iff t=T-1` has
`q_t=1` at every layer (`0` free-clock bits) but `N_T=T` states
(`ceil_log2 T` bits): any machine must distinguish the `T` remaining-zero-run
lengths.  A `T`-state chain realizes it.  Exact candidate checks and
no-smaller-machine enumeration for `T=2,3` are in `results.json`; the general
`T` argument is by pairwise incompatibility of `0^{r}1` residuals.  The
multiplicative state bound `T*q` is attained by lane 1's product-phase family
(which uses `q` declared initial states; verified `T,q=(2,2),(2,3),(3,2)`
giving `4,6,6` states).

**Relation to OBDD/streaming/communication.**  For the phase chain at `T=3`:
reduced time-ordered OBDD width is `1` at every layer (0 bits, underestimates
`N_T=3`), total reduced OBDD nodes is `4` (one per distinct residual height,
overestimates `N_T=3`), and the canonical residual DAG has 4 states.  The
Round-5B LB1 equality `q = residual index = one-way messages = OBDD width =
free-clock streaming memory` survives only with a **free clock**: charging the
layer index/phase adds `log2 T` bits, matching the time-invariant gap.

## 2. Feedback and partial-observation lower bounds

### 2.1 Partial observation / free DC (exact minimal witnesses)

- Two-state hidden-output fixture (states `{0,1}`, input `a`, self-loops,
  raw outputs `1` at state0 and `0` at state1; raw `1` maps to `DC`; `S0={0,1}`):
  `C_arb=1` state (0 bits), a 1-state replacement outputting observed label 0
  passes 20 simulated steps; full-interface quotient of `R` is 2 states (1
  bit).  Induced-spec partition quotient is 1, so “quotient” is ambiguous.
- Three-state non-partition witness (`0` outputs DC, `1` outputs 0, `2` outputs
  1; transitions `0→0,1→2,2→1`; `S0={0,1}`): minimum closed cover
  `{{0,1},{0,2}}` has 2 states (1 bit) and is realized by a 2-state replacement
  swapping blocks; minimum partition congruence and full-interface quotient
  are 3 states (2 bits).  Compatibility is non-transitive: `0` is compatible
  with both `1` and `2`, but `1` and `2` conflict immediately.
- Exact invariant: `C_arb` is the minimum compatible closed cover /
  occurrence-splitting machine of the E-restricted partial specification, not
  the distinct-row quotient when DC is present.  Standard one-way/OBDD
  wording must be redefined as a minimum compatible cover to restore equality.

### 2.2 Full-observation feedback: trace restriction (exact)

Fixture: region states `{0,1}`, `delta(s,a)=a`, outputs `lam(0,0)=0,
lam(0,1)=0, lam(1,0)=0, lam(1,1)=1`, `S0={1}`; environment `Q={0,1}`,
`Q0={0,1}`, external input singleton, boundary input `a=q`, `q'=b`, full
external output `o=b`.  From `q0=0` the coupled trace is `0^T`; from `q0=1` it
is `1^T`.  The realized boundary language is `{0^T,1^T}` (non-Cartesian for
`T>=2`) while the per-time boundary alphabet is `{0,1}` at every layer.

- A 1-state replacement `lam'(u,a)=a`, self-loop, is valid for both `q0` at all
  horizons (0 bits).
- The unrestricted full-interface quotient of `R` is 2 states (1 bit), and the
  Cartesian per-time-alphabet truncation (all boundary words of length 2) has
  no valid 1-state replacement (2 states, 1 bit).
- At `T=1` the Cartesian set equals the realized set and a 1-state replacement
  works; `T=2` is the minimal gap.  Restricting to the realized trace language
  `{0^T,1^T}` gives 1 state, restoring equality.

**Refuted reading:** “the free-clock equality chain survives feedback”.  It
does not survive against the unrestricted source quotient or per-time alphabet
bound; it is restored only after passing to the trace-restricted
compatible-residual object.

### 2.3 Feedback + partial observation: hidden-output steering (exact)

Independent reconstruction of lane 2's FB-W1: region states `{0,1}` self-loops
with raw output `b=s`; environment `q in {0,1}`, `Q0={0}`, boundary input
`a=q`, update `q'=b`, external input singleton; horizon 2; observation DC at
`t=0`, identity at `t=1`.

- Prescribed (region-fixed boundary input) mode: boundary sequences are
  `(0,0)` for `s0=0` and `(0,1)` for `s0=1`; 4 of 16 one-state-per-layer
  candidates are valid (`0` persistent bits).
- Coupled mode: the replacement's unobserved raw output at `t=0` chooses `q_1`
  and hence `a_1`; with one shared layer-0 state both region starts receive the
  same `a_1`, colliding required layer-1 outputs `0` vs `1`.  **0/16**
  one-state candidates are valid.  Among all 16,912 candidates with
  `k0,k1<=2`, 1,552 are coupled-valid, all with profile `(2,1,1)` or `(2,2,1)`;
  coupled persistent bits are `1`.
- Open-loop arbitrary replacement bits are also `1` (`[1,2,1]` profile).

This reproduces the lane-2 count exactly (`1552/16912`) and is the cleanest
feedback+partial-observation separation: prescribed/static one-way `0 <`
coupled `1 =` open-loop `1`.  The mechanism is not merely DC closed-cover
overlap; unobserved raw outputs steer environment state.

## 3. Compact predictor theory

### 3.1 Bounded-horizon + syntax no-go strengthened (exact)

- Delay family `D_k`: `k`-state machine outputting `0` for the first `k-1` steps
  then `1` forever; `C_arb=C_quot=k`.  For `k>=6`, all initial prefix traces of
  length `<=5` are `0^5`, so any summary of bounded initial behavior cannot
  distinguish `k`; the same-`|S|` zero-cycle machine has `C_arb=1`, refuting
  bounded behavior plus state count alone.
- Stronger pair `D_7` and `T_7` at horizon 5: both have 7 states, 7 active-
  reachable states, and **every one of their seven states has the identical
  depth-5 output tree**; `T_7` redirects state 0/1 transitions (`input0→2`,
  `input1` swaps 0↔1) so states 0 and 1 are behaviorally equivalent, giving
  `C_arb=6` versus `D_7`'s `C_arb=7`.  Thus even a summary that stores the
  full per-state depth-5 behavior plus syntax cannot predict unbounded-horizon
  `C_arb`.
- Total-Mealy partition refinement: equality of consecutive class counts does
  certify stabilization (an operator fixed point).  Exhaustive 256 two-state
  machines gave 0 violations; delay refinement counts grow one class per depth
  until stabilization.  Under free DC compatibility/clique-cover size, count
  equality does not by itself certify that the compatibility relation has
  stabilized; the relation must be checked.

### 3.2 Linear GF(2) predictors (exact scan)

Independent exact enumeration of 3,072 `n=2` affine-linear systems
(`A,B,O,V0` choices, `T=1,2,3`) matched contextual class counts `2^{r_t}` with
the rank of `W_{>=t} H_{T-t}|_{R_t}` in every case.  Ordinary observability
rank is only an upper bound:

- Rule 170 on a 3-ring, site-0 observation: `rho_obs=3`, contextual bits
  `1` (`T=1`), `2` (`T=2`), `3` (`T=3`).
- Raw `C=I_2` with observed projection `W` selecting one coordinate:
  raw observability rank 2 vs observed contextual bits 1.
- A nonzero-offset/nonzero-orbit affine counterexample (lane 3) has 4-state
  orbit and exact `C_arb=4`, while zero-initial direction formula predicts 1
  and naive difference-span rank predicts 8.

The contextual rank formula is the same linear algebra as the quotient; it is
not a cheaper independent summary.  No fixed-horizon scalar predicts the
unbounded cost because of the delay/`D_7`-`T_7` pairs.

## 4. General port-partition bounds

### 4.1 Cut spectrum vs CP rank (exact minimal port count)

- All 256 GF(2) 3-qubit tensors: exact CP-rank distribution
  `0:1, 1:27, 2:162, 3:66`, computed by BFS over the 27 rank-1 product
  generators.  The unique degenerate **complete labeled** cut profile is
  `[2,2,2]`, attained by 108 CP-rank-2 tensors and 66 CP-rank-3 tensors
  (totals in `results.json`).  GHZ3 = `|000>+|111>` has cut profile
  `[2,2,2]` and CP rank 2; W3 = `|001>+|010>+|100>` has the same profile and CP
  rank 3.  Two qubits have cut rank = matrix rank = CP rank, so 3 ports is
  minimal.
- 4 ports: GHZ4 and W4 have identical complete labeled cut vectors `[2]*14`,
  CP ranks 2 and 4 over GF(2) (meet-in-middle over 81 product generators rules
  out ranks `<=3`; explicit 4-term support decomposition exists).  W4 has
  `R3_min=3` whereas GHZ4 has `R3_min=2`, so even optimal 3-party grouping
  separates them once CP rank is used.
- Independent check of lane 4's field defect: over all 65,536 GF(2) 4-qubit
  tensors, **zero** have all three `2|2` pair flattenings of rank 4 (2.35 s
  exact scan).

**Settled reading:** complete cut functions do not determine CP rank for
`k>=3`, for any `k` (GHZ vs W family); unrestricted cut/log-rank rebundling
collapses to simple `(n,k,d)` invariants in worst case, but unrestricted CP
minimization does not.  A one-party partition is trivial (`0` bits, CP rank 1);
the constant “2-bit” cut bound is a 4-port fact (balanced side size ≤2), not a
bound for general `k` (balanced flattening rank can be `2^{floor(k/2)}`, i.e.
`floor(k/2)` bits).  Sum-of-cuts rewards singleton peeling.  Prescribed block
sizes are NP-hard via Bell-product graph tensors and minimum bisection (an
exact reduction; NP-hardness of bisection is an external standard premise;
K4 exact rank check confirms `log2 cut rank = |delta(S)|`).

### 4.2 Rule 90 vs Rule 102 port permutation (exact, refutes dihedral gap)

For odd `n=3t`, let `(P x)_i = x_{2i mod n}`, `S` the cyclic shift, and
`Q = S^{-t} P^{-1}`.  Then `P^{-1} S P = S^2` and

`F90^t = S^{-t}(I+S^2)^t = Q F102^t P`.

Both `P,Q` are coordinate permutation matrices; no local basis change is
needed.  Verified exactly: `Q F102^t P = F90^t`, support-map equivalence on all
`2^n` words, for `t=1,3,5` (2, 512, 32,768 words); `P` is non-dihedral for
`t=3,5`; no dihedral frame `S^s R^r F90^t = F102^t` exists at `t=3,5`, while
one exists at `t=1`.  Consequently every labeled cut function and every
port-partition optimization invariant under arbitrary port relabeling/local GL
is identical for Rule 90 and 102 for every odd `t`.  **Refuted:** the prior
`t=3` 1.193-bit dihedral gap is an artifact of restricting to dihedral output
frames, not a property of the tensors under full port relabeling.  Even
`t` (`n` even) has no such `P` because multiplication by 2 is not invertible;
no separation is claimed there.

## 5. Additive/linear CA grammar compression and query cost

All 8 additive elementary rules are `[0,60,90,102,150,170,204,240]`.  Over
GF(2), for `p(S)=aS^{-1}+b+dS`, `F^{2^k}=aS^{-2^k}+b+dS^{2^k}`.  Therefore
`F^t` is the product of at most `popcount(t)` factors with the same <=3 taps
shifted by `2^k`.  Exact all-input checks on rings `w=1..6`, `t=0..10,15,16`
totalled 13,104 with 0 mismatches.

**Hidden accounting / edge cases found:**

- On ring `w=8`, Rule 90 `F^8=0`: shifts `±8 mod 8` coincide and the two taps
  cancel (0 XOR gates).  Rule 150 `F^8=I`: three coincident taps leave one.
  Rule 170 `F^8=I`.  Width-specific claims must handle collisions mod `w`;
  general formulas for infinite line do not transfer naively to periodic rings.
- Against a flat truth table `w*2^w` bits, the factor DAG is exponentially
  smaller for moderate `t`, but this is standard circuit-vs-truth-table
  succinctness; against the unrolled `t`-layer circuit the saving is at most
  `t/popcount(t)` (e.g., `t=2^k` gives one 2-tap factor `O(w)` vs `w 2^k`;
  `t=2^k-1` gives `k` factors `O(w log t)` vs `w t`).  Gate counts exclude
  wire references/fanout/interpreter, and a flat table answers a query in O(1).
- Single-cell query: a row of `F90^t` has weight `2^{popcount}(t)` on the
  infinite line (capped/cancelled on rings); from raw input bits deterministic
  decision-tree query complexity is exactly the row Hamming weight
  (`<=w`).  On the ring, `w=5,t=3` has row weight 4; `w=8,t=8` has weight 0
  (zero map).  Query cost is not `O(log t)` in raw input reads; it is the
  support weight, or `O(w log t)` XOR gates for full-vector factor evaluation.
- Scope: additive rules only; nonlinear rules have no Frobenius factorization;
  arbitrary initial states/periodic rings are handled here but no general
  query lower bound or encoder-inclusive exponential claim is made.

## 6. Grammar-compressed query lower bounds

- Raw-input parity query decision-tree cost is exactly row support weight:
  reading the support suffices; flipping any unread support bit changes the
  parity.  For `Z5`/Rule 90 `w=5,t=3`, every row weight is 4.
- Restricted linear-preprocessing model (stores `s` GF(2) linear forms; query
  reads input coordinates): exact minimum worst-case query reads for target
  rows is the minimum over `s`-dimensional subspaces of the max coset-leader
  weight `min_{u in W} wt(v+u)`.  All subspaces enumerated: 67 for `n=4`, 374
  for `n=5`.  Examples: `n=5,t=3` rows all weight 4 give worst reads
  `s=0:4, s=1:1, s=2:1, s=3:1, s=4:0`; `n=6,t=3` gives `4,1` at `s=0,2`.
  This is a declared restricted model, not a general cell-probe lower bound.
- SLP query cost is representation/preprocessing dependent.  A doubling SLP
  (`S_k = S_{k-1}S_{k-1}`, `N=1024`, `g=11`) has naive random-access depth 10
  and `N`-access equality work `10240 > 1024`, but standard balanced SLP
  random access answers one character in `O(log N)` after `O(g)` space
  preprocessing.  Thus “query cost exceeds expanded length” is an algorithm
  artifact, not an unconditional representation lower bound.  Any claimed
  lower bound must fix the online/no-preprocessing model or rely on a
  conditional complexity assumption; for linear CA, queries are cheap
  (polynomial), and nonlinear hardness claims remain conditional/external.

## 7. Heterogeneous program-library complexity

- Homogeneous threshold formula `n(t+λb-μh(g-1)) > p+λq` reproduced exactly
  on 24 catalog/preset rows against brute force `n=1..500`: 0 mismatches.
- Independent per-type subset compilation is **exactly 0/1 knapsack**:
  arbitrary integer metrics give weak NP-hardness (subset sum) and pseudopoly
  `O(mB)` DP; with the explicit CA catalog (`p_i=8w_i`, `q_i=8w_i`, width list
  in input) DP is polynomial.  Strong NP-hardness requires shared subprograms
  or richer placement.  Greedy-by-density fails already with weights `[1,2]`,
  values `[2,3]`, capacity 2 (`greedy=2`, `opt=3`; distinct ratios).
- Shared-subprogram set cover reduction valid; explicit weighted set-cover
  instance universe `0..4` with sets `{1,2}`, `{1,3,4}`, `{0,3}`, `{0,3,4}` and
  costs `1,1,3,2` has unique-ratio greedy cost 4 vs optimum 3 (`S0+S3`).
- Weighted variable-size offline cache: exact subset DP vs Belady; explicit
  counterexample sizes `(1,1,2)`, costs `(1,2,5)`, capacity 3, requests
  `[0,1,2,0,1]`: optimal 9 vs Belady 10.  Uniform unit-size paging Belady is
  optimal on all 363 checked sequences (0 mismatches).  Bypass vs mandatory
  insertion differ (cost 3 vs 4 on `[0,1,0]`), so caching hardness transfer
  needs the bypass convention stated.
- Partial library can strictly beat both no-share and full library under the
  declared weighted scalar (storage 1, runtime 15, `w=2,h=2`, type A 9 copies,
  type B 1 copy): partial A `638` < no-share `640` < full `652`.  Under
  storage-only, compiling every type with `n>=1` always saves, so full library
  wins; no universal partial-library advantage.

## 8. Approximate cascade error theory

Exact deterministic fixtures separate the error notions:

- **Binary uniform NOT vs identity** (`T=1..4`): standalone component TV is 0
  (both map uniform to uniform), but for `T>=2` joint **trace TV is 1**, all
  per-time marginal TVs are 0, final marginal TV is 0 (cancellation for even
  T), and worst/expected trace Hamming grows `ceil(T/2)` (`1,1,2,2`).
- **`Z5` increment vs identity** (uniform input): every component has
  immediate error 1 and TV 0; `T`-cascade has worst trace = expected Hamming
  `= T` and joint trace TV 1 for `T>=2`.  So a worst-case additive bound
  `sum eps_i` is tight, while distributional TV 0 predicts nothing.
- **Feedback state latch** (`T=1..5`): exact single-state output `1^T`;
  approximate two-state table with one wrong transition emits `1,0^{T-1}`:
  trace error `T-1`, TV 1 for `T>=2`, per-step error 0 at `t=0` then 1.  One
  table edit is amplified by the feedback state trajectory to horizon length;
  a component error vector of immediate outputs or one edit does not bound it.
- **Domain-shift reuse**: identity vs constant-0 component has error 0 on
  declared domain `{0}`, but starting/reusing on input 1 gives trace error `T`.
- **Ordering reversal**: approximating identity on uniform binary, NOT has
  `TV=0`, `EH=1`, worst 1; constant-0 has `TV=1/2`, `EH=1/2`, worst 1.  TV and
  expected Hamming order approximations oppositely.
- Exact conditions: under a common coupling, `EH=sum_t E[D_t]`,
  `WT=max sum D_t`, and joint trace `TV <= P(any discrepancy) <= sum E[D_t]`.
  Per-time marginal TV is only a lower-bound proxy and can vanish while joint
  trace TV is 1.  With feedback, valid bounds require state-error contraction/
  gain or per-horizon amplification; true-law TV data processing gives
  `TV_C <= TV_1 + TV_2(Q_true)` for deterministic downstream maps but does not
  bound EH/WT; component errors measured only on a standalone input law do not
  transfer to composed inputs.

## 9. Causal states vs minimal generative state count

All probabilities are exact `Fraction`; entropy comparisons use exact rational
logarithm intervals (Mercator/atanh series with remainder bounds).

- **Round-5B 2-state reset HMM independently reproduced:** row-stochastic
  kernels, stationary causal masses, 363 word-law matches (lengths 1..5) between
  the 2-state HMM and its 3-state unifilar ε-presentation; posteriors reset to
  the last symbol; 3 distinct recurrent causal states; the empty-history
  stationary mixture is a fourth distinct conditional future law (transient).
  `C_mu ∈ [0.662768204303,...]` < hidden entropy `0.999570839347...` with exact
  rational interval disjointness (margin ~0.3368 bits); 1-state generator
  impossible (not iid), so min generator states = 2.
- **Explicit finite family with 2 hidden states and `M` recurrent causal
  states** for every `M>=3`: hidden emissions `emit0(o)=1/M` and
  `emit1(o)=1/(2(M-1))` for `o<M-1`, `1/2` for last; posteriors
  `v_o=(o/(M-1), 1-o/(M-1))`; kernels `K_o(s,s')=emit_s(o) v_o(s')`.
  Verified `M=3,4,5,6`: stationary causal masses all strictly positive, hidden
  initial law stationary, 120/340/155/258 word-law checks with 0 mismatches,
  `Q` rows distinct, `M` recurrent causal states (`M+1` including empty
  history), min generator states exactly 2 (distinct `Q` rows imply non-iid,
  refuting 1-state HMM; explicit 2-state HMM attains 2).  `C_mu` grows
  `1.568, 1.959, 2.258, 2.500` bits for `M=3..6` (unbounded as `M` grows); the
  general-`M` proof is the rank-1 reset conditional-law induction.
- **2-state persistent-mode HMM** (identity hidden transition, Bernoulli
  `1/3`/`2/3` emissions) has infinitely many distinct causal states:
  posterior weight on hidden state1 depends on `m=2k-n`, `w1=2^m/(1+2^m)`,
  and every integer `m` is realized, giving infinitely many distinct future
  laws with only 2 hidden states.  This process has infinite causal states;
  the finite-state separation is the `M` family above.
- **Conventions/caveats:** empty observed history can add one transient
  conditional law (we report `M` recurrent and `M+1` including empty where
  applicable; lane 9's alternative uniform family has the empty law recurrent
  iff `q` is odd, confirming the off-by-one is convention/initial-law
  dependent).  Positive support is enforced; finite-prefix class counts alone
  do not prove an infinite causal-state set (the persistent-mode posterior
  keeps growing with history length).  Minimum generator state count is a
  different objective from causal-state count and `C_mu`; no function of the
  minimum generator state count bounds either.

## 10. Sibling Round-6 audit summary

Nine sibling worktree snapshots were hashed in `external_spot_checks.json`
(`git status` clean/uncommitted snapshots; no sibling files modified).  Pure
report functions were called with `PYTHONDONTWRITEBYTECODE=1`; selected checks:

- **lane1**: all 20 witness cases `bounds_ok` and `matches_expected_N` true;
  product phase `(2,2),(2,3),(3,2)` yields `4,6,6`; our exhaustive depth-2
  equivalence class counts match its minimal gaps.
- **lane2**: P-W1 literal `[2,1]`, one-way `[1,1]`, arbitrary `[1,1]`,
  completion `[1,1]`; P-W2 literal `[3,6,1]`, one-way `[2,2,1]`, arbitrary
  `[2,3,1]`, completion `[2,3,1]`, incompatibility pairs exactly
  `(a1,b1),(a2,b2),(a3,b3)`; all rollouts valid.  Our independent FB-W1
  reconstruction matches its `4/16` prescribed vs `0/16` coupled and `1552`
  coupled two-state counts.
- **lane3**: chain `n=5` base cost 5, all 5 single-entry variants cost 1;
  unary same; affine orbit `{0,1,2,4}` exact cost 4 vs zero-initial prediction
  1 vs difference-span prediction 8.
- **lane4**: combinatorial lemma checks 0 mismatches, GHZ/W cut-family
  `n<=5` all pass, W5 GF(2) CP rank 5, GHZ4 rank 2, W4 rank 4; our independent
  exhaustive 3-qubit distribution and no-full-all-pair-cuts GF(2) n=4 result
  agree.  (`mask5804_rational_certificate` uses internal keys; we verified the
  companion GF(2) claim independently.)
- **lane5**: Rule-90 dyadic rows `k=4,8,16` program bits `220,590,1752` vs
  dense table `510,130838,8589869094`; row `t=127` program 337 > row table
  268; `t=65535` program 1096 < row table 131093; node/support/unfolded
  formulas match our analytic checks.
- **lane6**: cone rows match `E(N,t)` and base query counts; Rule-90 shortcut
  formula independently verified against ring matrices; test checks 0 failures
  reported in its own ledger.
- **lane7**: static panel 5,103 instances 0 reduction/DP mismatches, greedy
  suboptimal 223, bypass vs mandatory `3` vs `4`, cache knapsack panel 5,508
  instances 0 mismatches.
- **lane8**: amplification table latch `A_T=T`, cascade trace `T` for `T=2..8`;
  window parity `A_T=min(T,3)`; selected witness checks consistent with our
  independent error-regime computations.
- **lane9**: exact rational construction and rank/factorization claims were
  reviewed; our independent family reproduces the unbounded 2-hidden/M-causal
  separation and confirms the empty-history convention analysis.

**No contradiction found between the independently derived witnesses and the
inspected sibling claims.**  Main caveats to carry into integration: sibling
files were uncommitted snapshots and may change; lane4 `mask5804` claim is an
infinite-field certificate while our exhaustive no-full-pair-cuts check is
GF(2)-specific; lane5/lane6 query statements are model/encoding-relative;
lane8's `TV` theorems require the true induced law and do not extend to WT/EH
without replacement-law terms; lane9's counts depend on empty-history and
initial-law conventions.

## 11. Failed/refuted universal readings (negative ledger)

1. `time-invariant optimum = layered residual index = residual DAG nodes`
   (refuted by 64-tree exhaustive table and occurrence-splitting witness).
2. `reduced OBDD width or total node count equals time-invariant states`
   (phase chain: width 1, total 4, TI 3).
3. `free-clock equality chain survives feedback/partial observation`
   (trace-restriction 0 vs 1 bit; DC 0<1/1<2; hidden steering 0<1).
4. `component TV / domain-restricted error vector bounds cascade error`
   (NOT TV=0 with joint trace TV=1/EH growing; Z5 TV0/T; latch one edit →T-1).
5. `bounded per-state depth-H behavior plus syntax predicts C_arb`
   (`D_7` vs `T_7`: identical depth-5 trees, size 7, C_arb 7 vs 6).
6. `ordinary observability rank equals contextual bits` (Rule 170 T=1 3 vs1;
   raw C vs W 2 vs1).
7. `complete cut profile determines CP rank or unrestricted rebundling
   saturates to a simple invariant` (GHZ3/W3; GHZ4/W4; GHZ_n/W_n all k).
8. `Rule 90/102 dihedral gap survives full port relabeling` (non-dihedral
   port permutation at t=3,5; dihedral frames absent).
9. `constant 2-bit cut bound holds for general k` (only 4 ports; balanced
   cuts reach floor(k/2) bits; one-party partition is trivial 0).
10. `finite hidden generator bounds causal-state count/C_mu` (2 hidden states,
    M causal states; infinite persistent-mode causal states).
11. `SLP equality/query cost > expanded length is a representation lower
    bound` (naive traversal artifact; O(log N) random access with O(g)
    preprocessing).
12. `storage-only full library vs partial / independent types strongly
    NP-hard` (storage-only full always wins; independent selection knapsack,
    polynomial in explicit CA catalog).

## 12. Open risks

- Sibling artifacts were uncommitted snapshots; the hashes in
  `external_spot_checks.json` fix what was audited, but post-audit edits could
  invalidate individual spot checks.  Re-run the sibling checkers at
  integration.
- The exact time-invariant partition solver is bounded to <=9 tree nodes for
  exhaustive scans; larger claims use proved bounds/chain witnesses and
  bounded brute-force cross-checks, not exhaustive verification for all `T`.
- `partition_audit` uses GF(2) exact ranks and small-rational certificates;
  generic full-cut tightness over Q/C is non-constructive, and NP-hardness of
  min bisection/set cover/weighted caching is an external standard premise,
  not reproved here.
- The linear-preprocessing query tradeoff is a restricted linear model, not a
  general cell-probe lower bound.
- The infinite-causal-state HMM is not a finite causal-state process; the
  finite unbounded separation is the 2-hidden `M`-causal-state family.  The
  empty-history adds `M+1` vs `M` depending on convention, reported explicitly.
- No claims are made about physical energy, wall-clock runtime, nonlinear CA
  compression, or general stochastic predictors outside the declared models.
