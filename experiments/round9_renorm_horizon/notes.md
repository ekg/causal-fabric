# Round-9 lane `renorm-horizon`: temporal blocking and CRG scaling across horizons

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  All arithmetic in this lane is exact GF(2) / integer
arithmetic.  Bounded scans (`data/results.json`) are supporting checks with
declared caps; they are not used as asymptotic evidence.  The proofs below use
only exact finite-dimensional linear algebra over GF(2) and integer algebra.

Reproduce:

```bash
python3 -m experiments.round9_renorm_horizon.run_all
python3 -m pytest -q tests/test_round9_renorm_horizon.py
```

`run_all` writes `data/results.json` and `manifest.json` (SHA-256 of results and
owned source/test/notes/claims files).

---

## 1. Model, conventions, cost tuple

Same additive block model as `experiments/round9_coord_horizon` (verified in
section 2).  ECA convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.  For an
affine rule, `f(l,c,h) = e ^ (a&l) ^ (b&c) ^ (c&h)`; there are exactly 16 affine
elementary rules, partitioned by propagation rate `alpha = a + c`:

- `alpha=0`: rules `{0, 51, 204, 255}` (homogeneous part `b I`);
- `alpha=1`: rules `{15, 60, 85, 102, 153, 170, 195, 240}`;
- `alpha=2`: rules `{90, 105, 150, 165}`.

Block declarations fixed throughout this lane:

- **Region/interface**: one open spatial block of width `w >= 1`; state
  `x_t in GF(2)^w`; boundary input stream `u_t = (u_L,u_R) in GF(2)^2`; output
  stream `y_t = (x_{t,0}, x_{t,w-1})` (current-edge output; at `w=1` both output
  ports carry the same bit).  Update
  `x_{t+1,i} = e ^ a x_{t,i-1} ^ b x_{t,i} ^ c x_{t,i+1}` with `x_{t,-1}=u_L`,
  `x_{t,w}=u_R`.
- **Initial set**: all rows `x_0 in GF(2)^w`.
- **Horizon**: observations at times `t = 0..T` (`T` transition steps); input
  words `u_0..u_{T-1}` arbitrary.
- **Replacement class**: the behavioral (Myhill-Nerode / Mealy) quotient with
  respect to the declared interface and horizon.

Cost vector (kept separate, never collapsed to a scalar; all exact integers):

| component | one-step block | `tau`-blocked block |
|---|---|---|
| `q` minimal state count | `2^r` | `2^r` (unchanged) |
| `state_bits` | `r` | `r` (unchanged) |
| `table_entries` (uncompressed Mealy table) | `q * 4` | `q * 4^tau` |
| `program_bits_table` (declared index bits/entry) | `table_entries * max(1,r)` | `table_entries * max(1,r)` |
| `program_bits_local` (declared local description) | `8 + bitlength(w) + bitlength(T)` convention | `8 + bitlength(w) + bitlength(tau)` |
| `interface_bits_per_step` | 4 nominal (2 in + 2 out) | 4 average (`4*tau` per block) |
| `interface_bits_per_block` | 4 | `4*tau` |
| `clock_bits_explicit` | 0 | `ceil(log2(tau))` if an explicit phase counter is supplied, else 0 |
| `microsteps_per_block` | 1 | `tau` |

`program_bits_local` is one declared encoding, not a canonical shortest-program
length.  At `w=1` the two output ports are tied, so the effective number of
distinct output bits per step is 1 rather than the nominal 2; input alphabet
size is declared as 4 (all boundary port words) even when a rule ignores a port.
An explicit clock is never conflated with persistent state: a stationary
`tau`-blocked transducer needs no internal clock when the block boundary is part
of the declared external interface; the phase-counter cost is reported
separately when such a clock is supplied.

---

## 2. Exact rank theorem and coordinator baseline

### Theorem 1 (exact additive finite-horizon quotient rank)

For every affine radius-one ECA rule with parameters `(a,b,c,e)` and
`alpha = a+c in {0,1,2}`, every `w >= 1`, and every `T >= 0`:

```
r(w,T) = min(w, alpha*T + 2),      minimal state count q(w,T) = 2^{r(w,T)}.
```

**Proof.**  For two initial states `x,x'` with the same boundary input word,
`x_t - x'_t = A^t (x-x')`; affine constants and boundary feedthrough cancel.
The quotient classes are cosets of `K = cap_{t=0..T} ker(C A^t)` where `C` has
rows `e_0^T, e_{w-1}^T`; hence the number of classes is
`2^{w - dim K} = 2^{rank{C A^t : t=0..T}}`.  For `a=c=0`, `A=bI`, so all rows
stay in `span(e_0,e_{w-1})` (dimension 2 for `w>=2`, 1 for `w=1`), giving
`min(w,2)`.  For `alpha=1` (exactly one of `a,c` equals 1), one edge row is
fixed by right multiplication by `A` while the other generates one new adjacent
coordinate per step; the union spans `min(w,T+2)` coordinate directions
(independent of `b`, which only adds an already-present diagonal term).  For
`alpha=2` (`a=c=1`), row `e_0^T A^t` spans `e_0..e_t` and `e_{w-1}^T A^t`
spans `e_{w-1-t}..e_{w-1}` by induction on `t`; the union is all of
`GF(2)^w` when the two intervals overlap, i.e. rank `min(w,2T+2)`.  In all three
cases `min(w, alpha*T+2)` follows.  `b` and `e` do not change the rank.  ∎

**Exact checks.**  `formula_rank_scan`: 2080 exact GF(2) observability-rank
comparisons, 0 failures.  This contains the full coordinator grid
(`16 rules x w=1..10 x T=0..8 = 1440` checks, identical to
`experiments/round9_coord_horizon`) plus an extended sparse grid
(`w in {12,16,20,24,32}`, `T in {0,1,2,3,5,8,12,16}`, 640 checks).
`coordinator_piecewise_agreement_failures = []`: the unified formula equals the
coordinator piecewise formula on all 1440 grid points.

**Independent behavioural check.**  `behavioral_quotient_scan`: 240 cases
(all 16 affine rules, `w in {1,2,3}`, `T in {0,1,2,3}`, plus `w=4`,
`T in {0,1,2}`) enumerate all `2^w` states and all `4^T` input words, compute
output signatures, and check pairwise equivalence against the kernel predicate
`C A^t (x xor x') = 0`.  All 240 cases satisfy `classes = 2^r` and have 0 pair
failures.

**Coordinator baseline verdict.**  The coordinator's finite-horizon baseline is
independently reproduced with no discrepancy in its stated grid.  Its H1
"constant" table refers to **unnormalized** state bits saturating at
`alpha*T+2`; the normalized profile `r/w` converges to 0 under fixed horizon
(see section 5).  Its H2 schedule `T_k=(k-2)//2` is in the same `Theta(log w_k)`
class as the canonical `T_k=k` used here.  Extensions supplied by this lane:
Theorem 2 (temporal blocking), the exact compression criterion, the separated
block/clock/interface cost table, complete named H1-H4 statements, and five
explicit refutations.

---

## 3. Temporal blocking `tau`

### Definition (exact)

Fix integer `tau >= 1`.  Stack the boundary input and output streams into
`tau`-words:

```
U_j = (u_{j*tau}, ..., u_{j*tau+tau-1}) in GF(2)^{2*tau},
Y_j = (y_{j*tau}, ..., y_{j*tau+tau-1}) in GF(2)^{2*tau},
X_j = x_{j*tau} in GF(2)^w.
```

The **`tau`-blocked transducer** has state `X_j`, block-input alphabet
`GF(2)^{2*tau}`, block-output alphabet `GF(2)^{2*tau}`, and time-invariant
(stationary) affine realization

```
X_{j+1} = A^tau X_j + B_tau U_j + k_tau,
Y_j     = C_tau X_j + D_tau U_j + d_tau,
```

where `C_tau` stacks `C A^r` (`r=0..tau-1`), `B_tau` stacks
`A^{tau-1-s} B` (`s=0..tau-1`) in block-input order, `D_tau` is the causal
feedthrough (`C A^{r-1-s} B` for `r > s`, zero for `r <= s`), and `k_tau,d_tau`
are affine offsets.  The transition/output matrices do not depend on `j`, hence
time-invariance.  ``block_state_formula` and `block_outputs_formula` in `core.py`
implement this realization exactly; exhaustive comparison against direct
microscopic simulation (`w in {1,2}`, `tau in {2,3}`, all states, all
`4^tau` block inputs, all 16 rules) gives 7680 checks, 0 failures.

**Window convention.**  Let `L >= 1` be the number of observed output times
`t = 0..L-1` (so `L = T+1`).  Partition `0..L-1` into consecutive blocks of
length `min(tau, L - j*tau)`: the last block is **truncated** if `tau` does not
divide `L`.  No padding beyond time `L-1` is observed.  For an aligned window
`L = m*tau` there are `m` full blocks and `T = m*tau - 1`.

### Theorem 2 (full-output blocking preserves the quotient rank)

For any finite-dimensional LTI (or affine LTI) system over GF(2), any
`tau >= 1`, and any window `L >= 1` with the full block output word retained and
no padding, the blocked-horizon row span satisfies

```
span{ C_tau A_block^j : j=0..m-1 } = span{ C A^t : t=0..L-1 } = span{ C A^t : t=0..T },
```

where `A_block = A^tau`, `m = ceil(L/tau)`, `T = L-1`.  Consequently the
minimal blocked quotient has exactly the same state count and state bits
`r(w,T) = min(w, alpha*T+2)` as the one-step transducer at horizon `T`, and the
two transducers have identical state partitions (up to the block-boundary
identification `X_0 = x_0`).  In particular, **for aligned windows
`T = m*tau - 1`, temporal blocking changes no persistent state count**.

**Proof.**  For block index `j`, the `r`-th output in block `j` is
`y_{j*tau+r} = C A^r X_j + (input feedthrough and affine offset)`.  Since
`X_j = A^{j*tau} X_0 + (terms depending only on previous block inputs)`, the
state-dependent part relative to `X_0` has row `C_row A^r A^{j*tau} = C_row A^{j*tau+r}`.
The union over `j=0..m-1` and `r=0..min(tau,L-j*tau)-1` is exactly
`t = 0..L-1`.  Relative to two initial states `X_0, X'_0` under the same block
input word, feedthrough, affine offsets and previous-input terms cancel, so the
block-output words agree iff `C_row A^t (X_0 xor X'_0) = 0` for all `t=0..L-1`;
this is the same kernel as the original transducer.  Rank and quotient classes
are therefore identical.  ∎

The theorem is stated for general LTI over GF(2); specializing to additive ECA
uses Theorem 1 for the exact value `r(w,T)`.

**Exact checks.**  `temporal_blocking_scan`: 1920 rank comparisons and 1920 row
span/set-inclusion comparisons over all 16 rules, `w in {1,2,3,4,6,8}`,
`tau in {1,2,3,4}`, and `L in {1,2,3,tau,2*tau,3*tau,tau+1}` clipped to `<=10`
(covers aligned, truncated, and `tau=1` identity cases), 0 failures.  The
blocked rows are constructed through `A_tau` and block powers `A_tau^j`, not by
copying the one-step row list; the check verifies equality of ranks and of row
sets with the original row list.

### Sharpness of "all boundary outputs retained"

If intra-block ports are dropped, the row span can be strictly smaller.  Exact
witness (`dropped_intrablock_output_witness`): Rule 102 (`alpha=1`), `w=4`,
`tau=2`, `L=4` (`m=2` full blocks, `T=3`).  Full-output blocked rank is 4
(equal to `r(4,3)=4`), while keeping only the block-boundary outputs
`y_0, y_2` (times `t=0,2`) has rank 3.  Thus Theorem 2 requires retaining the
entire block output word; discarding intra-block outputs is a coarse-graining
that can lose observability.

### Cost effects of blocking (state bits unchanged; other components charged separately)

Example (`blocking_cost_table`): Rule 90 (`alpha=2`), `w=8`, aligned `L=8`
(`T=7`), `r=8`, `q=256` for all `tau in {1,2,4,8}`:

| `tau` | blocks `m` | `state_bits` | `table_entries` | `program_bits_table` | `program_bits_local` | `interface_bits/block` | `interface_bits/step` | `clock_bits_explicit` |
|---|---|---|---|---|---|---|---|---|
| 1 | 8 | 8 | 1,024 | 8,192 | 13 | 4 | 4 | 0 |
| 2 | 4 | 8 | 4,096 | 32,768 | 14 | 8 | 4 | 1 |
| 4 | 2 | 8 | 65,536 | 524,288 | 15 | 16 | 4 | 2 |
| 8 | 1 | 8 | 16,777,216 | 134,217,728 | 16 | 32 | 4 | 3 |

State bits/state count are invariant; interface bits per block and the input
block alphabet scale with `tau` (per-step average stays 4); uncompressed table
entries scale as `4^tau`; the declared local program description grows only
logarithmically in `tau` but costs `tau` microsteps per block.  These are
different cost coordinates and are not comparable as one scalar.

---

## 4. Iterated `compose -> minimize` across dyadic widths

Dyadic spatial scale `w_k = 2^k`.  Named horizon schedules:
`constant`: `T_k = 2` (and `T_k=0,4` swept); `log`: `T_k = k = log2(w_k)`
(Theta(log w_k)); `linear`: `T_k = w_k = 2^k` (Theta(w_k), and `T_k=w_k//2`
swept).  By Theorem 1, `r_k = min(2^k, alpha*T_k + 2)`; exact sequences for
`k=0..10` are in `regimes.schedules.<name>.rank_sequences` for each alpha
(representatives Rule 204 for `alpha=0`, Rule 102 for `alpha=1`, Rule 90 for
`alpha=2`; all 16 rules are verified to have identical sequences within their
alpha class, 0 agreement failures).  Representative exact sequences
(`state_bits`, `k=0..10`):

| schedule | `alpha=0` | `alpha=1` | `alpha=2` |
|---|---|---|---|
| `constant_T2` | 1,2,2,2,2,2,2,2,2,2,2 | 1,2,4,4,4,4,4,4,4,4,4 | 1,2,4,6,6,6,6,6,6,6,6 |
| `log_k` (`T_k=k`) | 1,2,2,2,2,2,2,2,2,2,2 | 1,2,4,5,6,7,8,9,10,11,12 | 1,2,4,8,10,12,14,16,18,20,22 |
| `linear_w` (`T_k=2^k`) | 1,2,2,2,2,2,2,2,2,2,2 | 1,2,4,8,16,32,64,128,256,512,1024 | 1,2,4,8,16,32,64,128,256,512,1024 |
| `linear_half_w` | 1,2,2,2,2,2,2,2,2,2,2 | 1,2,4,6,10,18,34,66,130,258,514 | 1,2,4,8,16,32,64,128,256,512,1024 |

For large `w` these are exact evaluations of the proved closed formula
Theorem 1, not brute-force state-space ranks.  Direct GF(2) rank checks support
the formula only on the declared bounded grids of section 2.

### Theorem 3 (exact compression criterion for two-way spatial composition)

Compose blocks of widths `w1, w2 >= 1` into `w = w1 + w2` under a common
horizon `T`, with `beta = alpha*T + 2`.  The global minimized block has
`r_global = min(w, beta)` state bits, while realizing each subblock by its own
horizon-`T` quotient and taking the product gives
`r_local = min(w1,beta) + min(w2,beta)` state bits.  Then:

```
r_local - r_global = min(w1,beta) + min(w2,beta) - min(w1+w2,beta) >= 0,
strict compression  <=>  beta < w1 + w2,
no compression      <=>  beta >= w1 + w2,
boundary equality      beta = w1 + w2 (compression 0).
```

For an equal dyadic split `w1=w2=w/2`, strict compression bits equal
`min(beta, w-beta)` when `beta < w`, and 0 when `beta >= w`.

**Proof.**  For `beta >= w`, both `w1,w2 < beta` (since `w2>=1`), so
`r_local = w1+w2 = w = r_global`.  For `beta < w`: if both subblocks are
`< beta`, `r_local = w > beta = r_global`; if one is `>= beta` and the other
`< beta`, `r_local = beta + w_other > beta = r_global`; if both are `>= beta`,
`r_local = 2*beta > beta = r_global`.  Exact value for a dyadic split follows
by substituting `w1=w2=w/2`.  ∎

**Checks and witnesses.**  `compression_scan`: 2880 exact comparisons over all
16 rules, `w1,w2 in 1..6`, `T in 0..4`, checking direct GF(2) ranks of both
subblocks and the global block against the formula, the strict/no-compression
predicate, and the boundary predicate; 0 failures.  Exact witnesses:

- Strict compression: Rule 90, `w1=w2=4`, `T=1`, `beta=4<8`: local product
  8 bits (256 states) vs global 4 bits (16 states), compression 4 bits.
  Strict at `T=0`: Rule 102, `w1=w2=2`, `T=0`, `beta=2<4`: local 4 bits
  (16 states) vs global 2 bits (4 states), compression 2 bits.
- No compression: Rule 90, `w1=w2=2`, `T=2`, `beta=6>4`: local 4 bits = global
  4 bits, compression 0.  Boundary case: Rule 90, `w1=w2=4`, `T=3`,
  `beta=8=w`: local 8 bits = global 8 bits, compression 0.
- Exact dyadic tables for all schedules/alpha/k are in
  `compression_scan.dyadic_tables`.

### Reusing own-horizon subblocks (`own_horizon_product`)

If scale-`k-1` children were already minimized at their own horizon
`T_{k-1}`, their product has `2*r(w_{k-1}, T_{k-1})` state bits; compare with
the scale-`k` global `r(w_k,T_k)`.  For all named schedules (`constant_T0/2/4`,
`log_k`, `linear_w`, `linear_half_w`) the own-horizon product is sufficient
(`>= global`, 0 failures across `k=1..10`, all alpha; table in
`own_horizon_product_scan.tables`).  This is not automatic: the sufficient
condition is `2*r(w/2,T_prev) >= r(w,T)`, which for saturated ranks is
`alpha*(T - 2*T_prev) <= 2`.  Exact fast-jump failure witness: Rule 90,
`w_prev=4 -> w=8`, `T_prev=0 -> T=2`: children at their own horizon have
`r(4,0)=2` each, product 4 bits, but the scale-`k` global rank is `r(8,2)=6`;
the own-horizon product is insufficient by 2 bits and the children must be
refined/re-minimized at horizon `T_k` (product of same-horizon children is
`2*r(4,2)=8 >= 6`).

---

## 5. Regime classification H1-H4 (named hypotheses)

All statements below are for affine radius-one ECA rules on the declared open
block with all initial rows, current-edge output pair, exact GF(2) arithmetic,
and cost coordinates as declared in section 1.  Status `proved` means derived
from Theorem 1 and integer algebra; the bounded scans are supporting only.

### H1_fixed_horizon (bounded unnormalized state; normalized profile -> 0)

- **Statement.**  For every fixed integer `T0 >= 0` and every affine rule with
  `beta = alpha*T0 + 2`, the dyadic sequence is
  `r_k = min(2^k, beta)`, which equals `beta` for all `k >= ceil(log2(beta))`;
  state bits are eventually constant `beta`, state count is eventually
  constant `2^beta`, and the normalized profile `r_k/w_k -> 0`.
- **Status.**  proved (Theorem 1).
- **Note on the brief's wording.**  The brief's H1 says normalized minimal
  state/cost converges to a constant; here that constant is 0 and the
  unnormalized state bits are bounded, so there is no nonzero macroscopic
  normalized complexity.  The coordinator's `H1_constant` table is the
  unnormalized saturation statement.

### H2_log_horizon (logarithmic state bits; polynomial state count)

- **Statement.**  For `alpha >= 1` and `T_k = k = log2(w_k)`:
  `r_k = min(2^k, alpha*k+2) = alpha*k+2` for `k >= k0(alpha)` with
  `k0(1)=2`, `k0(2)=3`; hence `r_k = Theta(log w_k)`.  Exact eventual state
  counts: `alpha=1`: `2^{k+2} = 4*w_k` (quadratic-free, linear in `w`);
  `alpha=2`: `2^{2k+2} = 4*w_k^2` (quadratic in `w`).  Normalized profile
  `r_k/w_k -> 0`.  For `alpha=0`, `r_k = min(2^k,2)` stays bounded (`2`), so
  the logarithmic regime requires `alpha >= 1`.
- **Status.**  proved for the named schedule and by extension to any
  `T_k = Theta(log w_k)` with bounded positive constants once
  `alpha*T_k + 2 <= w_k` eventually; the `Theta` constants are explicit.

### H3_linear_horizon (state bits proportional to boundary width)

- **Statement.**  For `alpha >= 1` and `T_k = w_k = 2^k`:
  `r_k = min(2^k, alpha*2^k+2) = 2^k = w_k` exactly for all `k >= 0`;
  normalized profile `r_k/w_k = 1` exactly; state count `2^{w_k}`.  For the
  half-width schedule `T_k = w_k//2`: `alpha=2` gives `r_k = w_k` for all `k`;
  `alpha=1` gives `r_k = w_k` for `k <= 2` and `r_k = w_k/2 + 2` for `k >= 3`,
  normalized limit `1/2`.  For `alpha=0` the fixed `beta=2` dominates and the
  sequence is bounded, so linear horizon growth requires `alpha >= 1`.
- **Status.**  proved.

### H4_rapid_state_count (exponential state count; bits remain linear in width)

- **Statement.**  For `alpha >= 1` and any linear horizon schedule
  `T_k = Theta(w_k)` with `alpha*c >= 1` (e.g. `T_k = w_k`): `r_k = w_k`
  eventually, so minimal state count `q_k = 2^{r_k} = 2^{w_k}` (for
  `T_k=w_k` exactly), uncompressed table entries `4*2^{w_k}`, and
  `program_bits_table = 4*w_k*2^{w_k} = Theta(w_k 2^{w_k})`.  These grow
  double-exponentially in the scale index `k` (super-polynomially in `w_k`).
  Persistent state bits are exactly `r_k = w_k = log2 q_k`, i.e. linear in
  boundary width and never superlinear (`r(w,T) <= w` for all affine rules and
  all `T`).
- **Status.**  proved.  Units are kept separate: "rapid" refers to state count,
  table entries, and uncompressed table program; it does not mean superlinear
  bit width.

### H5 supporting scale-covariance (background, not a full universality claim)

For `T = c*w` integer (with `c > 0` fixed and `w` chosen so `c*w` is integer),
`r(w,c*w)/w = min(1, alpha*c + 2/w)` exactly; taking `w -> infinity` gives
`min(1, alpha*c)`.  For `alpha=0` the limit is 0.  Status: proved as a
corollary of Theorem 1; it identifies three additive propagation classes
`alpha in {0,1,2}` and is not claimed to be a complete universality
classification of nonlinear rules (separate lanes).

---

## 6. Explicit refuted statements (exact finite witnesses)

All five are recorded with exact computed witnesses in `refutations` in
`data/results.json`.

- **R1 (refuted).**  "Persistent state bits grow linearly in width under a
  fixed horizon `T`."  False: `r(w,T) = min(w, alpha*T+2) <= alpha*T+2`, so for
  fixed `T` state bits saturate and `r(w,T)/w -> 0`.  Exact witness Rule 90,
  `T=1`: `r(w,1)=4` for `w in {4,8,16,32,64}`.
- **R2 (refuted).**  "H4 rapid state-count growth implies superlinear (in
  width) persistent state bits."  False: `r = log2 q <= w` always.  Witness
  Rule 90 with `T_k = w_k = 2^k`, `k=1..6`: state bits `r_k = w_k` (linear in
  width, equal to width), while state count is `2^{w_k}` (exponential in
  width).  The two units (`state_bits` vs `state_count`) are not interchangeable.
- **R3 (refuted).**  "Behavioral minimization strictly reduces the state set of
  every nontrivial block (width `>= 2`)."  False: a width-`w` block is reduced
  iff `w > alpha*T+2`.  Witnesses: Rule 90 at `w=1`, all `T`: `r=1=w`,
  2 states (no reduction); Rule 90 at `w=2`, all `T`: `r=2=w`, 4 states (no
  reduction; also the `T=0` case explicitly requested).
- **R4 (refuted).**  "Full-output temporal blocking `tau>1` changes the minimal
  persistent state count or horizon-observability rank."  False by Theorem 2:
  rank is unchanged; only interface/block-alphabet/table/clock costs change.
  Witness Rule 102 (`alpha=1`), `w=8`, `L=8` (`T=7`): `r=8` for
  `tau in {1,2,4,8}` (block counts 8,4,2,1) with the cost table of section 3.
- **R5 (refuted).**  "H2 logarithmic state bits implies logarithmic minimal
  state count."  False: for `alpha=2`, `T_k=k`, `k>=3`: `r_k=2k+2`, so
  `q_k = 2^{2k+2} = 4*w_k^2`; for `alpha=1`: `q_k = 2^{k+2} = 4*w_k`.  The
  state **count** is polynomial in width, not logarithmic; only the **bits**
  are logarithmic.

---

## 7. Scope, limitations, open risks

- **Model scope.**  All theorems are for affine (including linear) radius-one
  ECA rules over GF(2), open block with declared left/right boundary input
  ports, current-edge output pair, all initial rows, finite horizon `0..T`.
  Not claimed here: nonlinear rules, fixed-background or reachable-subset
  initial sets, next-edge output conventions, periodic-ring or absorbing
  boundaries, and unbounded-horizon limits beyond the exact formula.
- **Bounded scans vs proofs.**  The rank formula is proved structurally for all
  `w,T`; scans at finite caps (2080 formula checks, 240 behavioural quotient
  cases, 1920 blocking rank checks, 1920 span checks, 7680 block simulation
  checks, 2880 compression checks) are supporting checks, not asymptotic
  evidence.  Rank sequences at `k=0..10` are exact evaluations of the proved
  formula, not brute-force state-space enumerations.
- **Cost conventions.**  `program_bits_local` is one declared encoding;
  `program_bits_table` uses declared index bits per entry; `clock_bits_explicit`
  is charged only when an explicit phase counter is supplied; interface bits at
  `w=1` have tied output ports (nominal 2, effective 1).  These are declared
  model choices, not canonical minimal descriptions.  No scalar cost is
  claimed.
- **Temporal blocking.**  Theorem 2 assumes full block output words are
  retained and no padding beyond the declared window.  Dropping intra-block
  outputs can strictly lower rank (Rule 102 witness, 4 -> 3); padding to full
  blocks would observe times beyond `T` and can increase rank to
  `r(w, m*tau - 1)`.  A complete classification of arbitrary output-dropping
  coarse-grainings is outside this lane.
- **Composition.**  Theorem 3 is for a two-way split; iterated dyadic
  composition applies it pairwise.  Majority/multi-way simultaneous
  composition and arbitrary non-contiguous partitions are separate lanes.
  Reusing own-horizon children is safe for the named schedules but can fail
  under fast horizon jumps (explicit witness).
- **H5.**  Only exact additive `alpha` classes and the normalized profile
  limit are claimed; no claim about nonlinear universality classes or
  computational self-similarity beyond the additive rule classes.
- **Coordinator dependency.**  This lane independently reproduces the
  coordinator's 1440-grid baseline and uses the same model conventions; it does
  not modify `experiments/round9_coord_horizon/`.  If that baseline's formulas
  are later changed, agreement tests in this lane would need to be re-run.
