# Round-21 lane `round21_regularization` — organization types and batching survival

Owner `round21-regularization`; baseline `d5e9a35`; exact Python int/Fraction
arithmetic only; self-contained lane.

## 1. Three organization types in the declared graph model

Base object: finite simple graph `H`, `t`-copy state space `X^t` (`|X|=4`),
vertex partitions with `meet discrete` on edges, constants allowed unless
explicitly stated.  Let `tau_f(H)` be fractional vertex cover number and
`C_t(H)` the minimum sum of `log_2 q_v`.

1. **Type I — information/edge-forced cost.**  Bipartite graphs have an
   integral optimal fractional vertex cover (`tau_f = tau` by König/LP
   integrality on bipartite graphs).  The 0/1 cover construction uses only
   constants and discrete partitions, giving `C_t(H)=2t*tau_f(H)` at `t=1`
   and all `t>=1` via coordinate repetition (and constants-allowed direct
   construction at `t=1`).  There is no simultaneous representation conflict.
   All bipartite graphs in the `n<=5` atlas satisfy this with threshold 1
   (`check_atlas_typeI_bipartite_and_typeII_one_shot_gaps`).
2. **Type II — simultaneous representation obstruction removed by batching.**
   `K_m` (`m>=3`) has base exact cost `2m-3` bits while `2*tau_f(K_m)=m`, so
   the one-shot gap is `m-3` bits (positive for `m>=4`).  The joint-encoding
   law of `round21_joint_encoding` gives `C_t(K_m)=m*t` once `m<=2^t+1`;
   therefore the gap is eliminated after sufficient batching.  On the `n<=4`
   exhaustive base atlas, `K4` is the unique graph with a positive
   constants-allowed one-shot log gap (1 bit).
3. **Type III — obstruction surviving batching under restricted models.**
   - **Constants forbidden (additive survival).**  For the star `K_{1,k}`,
     every leaf satisfies `q_leaf>=2`, so edge product gives
     `q_center>=4^t/2=2^{2t-1}` and total cost `>=2t+k-1`; the partition
     construction `center=state>>1`, `leaf=state&1` attains it.  Thus
     `C_t^{forbid}=2t*tau_f+(k-1)` for all `t>=1`; the additive gap `k-1`
     persists at every finite `t` (normalized gap `(k-1)/t -> 0`).
   - **Copywise/product-form local maps (linear survival).**  Restrict every
     t-copy message to a coordinatewise product `pi_v^{x t}` of a base
     partition.  Then `meet(pi_u^{x t}, pi_v^{x t})` is discrete on `X^t` iff
     `meet(pi_u,pi_v)` is discrete on `X`: if the base meet fails, repeat a
     colliding pair in every coordinate; if it succeeds, separate any two
     distinct tuples in a differing coordinate.  Hence product-form
     t-realizations are exactly repeated one-shot realizations,
     `C_t^prod(H)=t*C_1(H)`.  For `K_m` (`m>=4`) this gives
     `t(2m-3)` vs LP bound `mt`, a **linear** gap `t(m-3)` at every `t`.
     This shows the operative condition: unrestricted joint encoding can use
     the `q+1` projective directions over `GF(2^t)^2` to solve the
     half-integral colorability obstruction; copywise product restrictions
     cannot generate cross-copy fundamental partitions and keep it.

## 2. Exact finite certificates

- 52-graph atlas `n<=5`: bipartiteness, optimal half-integral cover,
  threshold, optimal cover count; all bipartite graphs have integral optimal
  cover and threshold 1.
- Exact base `t=1` exhaustive enumeration for all 18 graphs `n<=4`, both
  constants-allowed and constants-forbidden; only K4 has positive
  constants-allowed log gap, exactly 1 bit.
- Clique table `m=3..9`: exact base product, one-shot gap `m-3`, threshold
  `T(m)` (`1` for `m=3`, `2` for `m=4,5`, `3` for `m=6..9`), regularized
  equality at threshold, product-form constructions `t=1..3` for `m=3..8`
  with gap `t(m-3)`.
- Product-form equivalence verified for all `15x15` base partition pairs at
  `t=1,2,3` (0 mismatches).
- Star constants-forbidden formula verified by actual partitions for
  `k=1..4,t=1..3`; gap `k-1`, normalized `(k-1)/t`.

## 3. Open questions and limits

The classification of **all** natural restricted gate/cost systems where
Type-II obstruction survives regularization is open; we give two concrete
mechanisms (zero-cost support removal; copywise product restriction) and the
operative property in the declared model (availability of cross-copy
orthogonal partitions of growing size q+1 with variable per-vertex alphabet
allocation).  General constants-forbidden exact `C_t(H)`, exact non-clique
thresholds, non-prime-power orthogonality designs, and infinite/interface
gluing versions remain open.  No completed universal theory or priority
claim is made.
