# Round-24 spatial realization, causal geometry and cellular specializations

## Layout conflict recovery

Over four sites, the two path layouts `G1 = {01,12,23}` and
`G2 = {02,21,13}` have minimum individual linear layout costs `3+3=6`, while
the minimum combined layout cost over all 24 site permutations is `8` (gap
`2`).  This exactly recovers the Round-18/Round-23 conflicting-layout example
inside the causal-geometry audit.

## Propagation vs organizational delay

Model a finite store-and-forward path of `L` unit-capacity edges.  `k` fresh
tokens are available at site 0 at time 0; at each tick each edge forwards at
most one token and a token moves at most one edge.  Exact state evolution gives
the burst completion time `T_min(L,k)=0` for `k=0` and `L+k-1` for `k>=1`.
The lane verifies this for `L=1..4,k=1..3` by direct simulation.

At `L=2,k=2,T=2`, two constraints hold separately:

- a single token can traverse the two-edge path in `T=2` (causal cone);
- the first edge offers `T=2` transmission slots, matching `k=2` (aggregate
  information capacity).

Yet the joint schedule does not exist at `T=2` because the two tokens must be
serialized on the single lane and the second arrives only at `T=3`.  This is an
exact finite witness that information/cut relaxation and causal-cone reachability
can each hold without simultaneous realizable attainment; the deficit is an
emergent queueing/propagation cost, not a failure of either relaxation alone.

For a dedicated capacity-sufficient relay, every edge forwards the raw stream
with one-step delay and a decoder adds organizational waiting `D`; exact
simulation over `L=0..3,D=0..2` verifies the additive law
`T_total=L+D` in that subclass.  The two results together show additivity in
uncontended pipelines but strict failure of separate-constraint additivity
under shared capacity.

## Intrinsic causal metric and mechanism region

For declared finite causal interaction graphs, shortest undirected
interaction-path length satisfies the metric axioms (`d(i,i)=0`, symmetry,
triangle inequality) on chain-5, diamond and cycle-4 networks.  This defines an
intrinsic organization distance; no claim is made that every finite metric or a
unique spacetime geometry is recoverable from causal order.  The exact finite
resource profile of the path (edge capacity, buffer/queue, deadline) is
recorded by the burst schedule; general simultaneous-attainment failure families
and arbitrary metric graphs remain open.

## Rule-150 finite-ring recovery and cellular causal cone

For cyclic binary Rule 150 with update `y_i=x_i xor x_{i-1} xor x_{i+1}` on ring
length `n`, exact GF(2) rank/order computation for `n=2..12` verifies:

- invertibility iff `3` does not divide `n` (matching the Round-17/Round-23
  Rule-150 algebraic criterion);
- the exact matrix order for each invertible `n` is recorded in the results.

For the finite cellular spacetime of radius-1 dependencies on a ring `n=5`
through `T=3`, the exact causal past of event `(T,0)` is the cyclic interval
`|i| <= T-t` at each earlier layer; the causal-cone check passes.  These are
finite-ring special cases; general multidimensional CA order/layout and
spacetime realization questions remain open.
