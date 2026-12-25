# Round-24 regularization with deadlines

## Definitions and block-windowing assumption

For a declared costed behavior `F` let `C_t` be the cost of coding `t`
independent source commitments in one block.  Under the declared windowing
assumption (a deadline-`D` stream partitions time into windows of length at
most `D+1` and uses the block code on each window), define

`C_causal(F,D) = min_{1 <= L <= D+1} C_L / L`,
`C_infty(F) = inf_{t>=1} C_t / t`,
`Delta_D(F) = C_causal(F,D) - C_infty(F)`,
`T_epsilon(F) = min { D : Delta_D(F) <= epsilon }`.

For a state cap allowing at most `S+1` buffered commitments, define
`C_causal(F,D,S)=min_{1<=L<=min(D+1,S+1)} C_L/L`.  These definitions are
explicit; no claim is made that arbitrary sliding-window or variable-length
schedulers cannot outperform fixed block windows (open).

## Exact operational profiles

- **C5 forced-batching collapse.**  For the C5 index-coding behavior, exact
  scalar/vector codes and the `2H-5t>=0` Shannon lower bound yield
  `C_t=ceil(5t/2)` for all `t>=1` (even `t` repeat the 5-bit t=2 code; odd `t`
  use that plus the 3-bit scalar code).  Then `C_1=3`, `C_2=5`,
  `C_infty=5/2`, `C_causal(D=0)=3`, and `C_causal(D)=5/2` for every `D>=1`.
  Thus `Delta_0=1/2`, `Delta_D=0` for `D>=1`, and `T_epsilon=0` for
  `epsilon>=1/2`, `T_epsilon=1` for `epsilon<1/2`: exact finite-delay
  regularization/collapse.
- **Burst-header polynomial overhead.**  An operational behavior sends `r`
  source symbols per commitment in bursts with `e` overhead symbols per
  transmission burst; grouping `t` commitments gives `C_t=r t+e`, subadditive
  for `r,e>=0`.  Window minimization gives
  `C_causal(F,D)=r+e/(D+1)` and `Delta_D=e/(D+1)`; `T_epsilon` is exactly
  `0` when `epsilon>=e`, and `ceil(e/epsilon)-1` when `0<epsilon<e`, with no
  finite time to reach zero if `e>0,epsilon=0`.  The lane verifies exact
  rational tables for `r=0,1,2`, `e=0,1,4,10` and `D=0,1,2,3,5,10`.
- **Identical asymptotic cost, arbitrary regularization time.**  The profiles
  `(r=1,e=1)` and `(r=1,e=10)` both have `C_infty=1`, but at `epsilon=1/10`
  their `T_epsilon` values are `9` and `99`.  Choosing larger `e` separates the
  regularization times arbitrarily while keeping the same asymptotic cost.
- **Persistent gap under a state bound.**  With max window
  `min(D+1,S+1)`, the gap is `e/(min(D+1,S+1))`; for fixed `S` and `D>=S` it
  remains the positive constant `e/(S+1)`.  For `(r=1,e=1,S=0)` the value is
  `2` forever (`Delta=1`), while unbounded state converges to `1`.

These establish exact finite-delay collapse, polynomial decay, arbitrary
separation of regularization times, and persistent state-limited gaps in
declared operational models.  Exponential/arbitrarily slow convergence for
general behaviors, peak/startup scheduling, variable-length windows, exact
11-message deadline costs and complexity/undecidability questions are recorded
as open.
