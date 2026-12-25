# Round-25 memory theorem: saturation, state lower bound, construction and region

## Operational state model

A deterministic causal encoder has finite state set `Σ`, transition
`σ_{s+1}=T_s(σ_s,X_s)` and stream outputs `Y_{i,s}=g_{i,s}(σ_s,X_s)` over
`X_s in [q]^2`, with all accessible past information represented in the joint
state (time-varying maps are allowed; reachable state sets may vary with time).
Every pair of distinct streams recovers `X_s` from its output histories through
`s+D`.

## Saturation lemma (for `m=(q+1)q^D`)

For any reachable history `h`, let `p_i(h)` be the collision probability of
stream `i`'s length-`(D+1)` output word under two independent uniform source
continuations, and `C(h)=sum_i p_i(h)`.  The finite-average collision converse
gives `C(h) >= m q^{-(D+1)}=(q+1)/q` and `C(h) <= (q+1)/q`, hence equality:

1. Each `p_i(h)=q^{-(D+1)}`; equality in Cauchy-Schwarz makes each stream's
   length-`(D+1)` output word uniform on the `q^(D+1)` q-ary words.
2. Conditional on differing first source symbols, at most one stream can have
   equal output words (two would give an undecodable pair).  The first-symbol
   split of the recurrence has upper bound `1-q^{-2}` and equality holds, so
   for **every** pair of continuations with different first source symbol
   exactly one stream has identical length-`(D+1)` output words.
The exact finite enumerations in `core.py` check both saturation properties on
declared q,D grids (q=2 D=0..2; q=3 D=0..1), including the full pair check.

## Memory theorem

Fix a common past and consider the `q^(2D)` source histories of length `D`.
Suppose distinct histories `h,h'` leave the encoder in the same joint state at
time `s`.  Let `t_0` be their first differing commitment and let `W` be the
length-`(D+1)` output window starting at `t_0`.  Appending the same future
source inputs makes all streams agree from `s` onward, so the saturation
property 2 says exactly one stream `i` matched during `[t_0,s-1]`.

Now append independently chosen future inputs after `s`.  All streams other
than `i` already differ inside `W`; therefore exact-one-collision forces `i` to
match the entire window `W` for every pair of future continuations.  But the
future segment `[s,t_0+D]` is nonempty (length `r+1>=1`) and saturation property
1 makes stream `i`'s next `D+1` outputs uniform, hence its output prefix is
nonconstant.  Contradiction.  Therefore all `q^(2D)` histories have distinct
states at time `s`, so `S >= q^(2D)`.  This argument is independent of linearity
and allows time-varying/nonstationary encoders.

## Attainment and formula

The projective construction stores the last `D` source pairs `(A,B)`:
`S=q^(2D)` states suffice for all streams (for `D=1` the second class uses all
`b in F_q`, see Round-25 errata; both `A_{s-1}` and `B_{s-1}` are needed).
Thus at maximum-capacity operating points of the source-indexed class:

`S_min = q^(2D)`, `M=(q+1)q^D=(q+1)sqrt(S_min)`.

Information storage bits are `ceil(log2(q^(2D))) = ceil(2D log2 q)` (binary
tables are exact `2D` bits).  The theorem is about joint encoder state; decoder
Round-24 `q^(4D+2)` remains a separate inherited upper-window bound; current exact pair-window tables measure `q^(2(D+1))` as `decoder_window_max_possible`.

## Open resource region

Exact suboptimal tradeoffs for arbitrary `S<q^(2D)` and `m<(q+1)q^(D)`—
general nonlinear extremizers, rigidity/stability classifications and
alternative memory-sharing organizations are classified for the declared projective/nonlinear small-grid labs, and remaining arbitrary nonlinear all-parameter classifications are research directions.  Exact bounded cases:
D=0/q=2 nonlinear partition rigidity and D=1 memoryless collapse to 3 streams
are checked in `core.py`; all finite-grid saturation/decoder endpoints and
resource tables for the equality curve are exact.

Round-25 additionally proves the complete projective-subfamily Pareto resource region, equality state-transition rigidity, private/local memory tradeoff, exact nonlinear/time-varying labs and scalable GF(2,3,4,5) synthesis verification; details in core/resource_region.py and claims R25MEM-13..17.
