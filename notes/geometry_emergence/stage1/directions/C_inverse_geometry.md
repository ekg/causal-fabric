# Lane C — Inverse geometry and bounded-resource necessity (Dialectic II, Stage 1)

Baseline `a60a979`. Focus: when does a behavior force geometric dimension rather than merely be realizable by some serial/centralized machine?

## Exact finite model and result
Declared specialization: synchronous local radius-1 networks (clock is a presentation convention; causal depth is dependency steps), one input and one output per site, injective port placement, local state 1 bit, message 1 bit per edge per round. Behavior `OR-all` at every site: output_v = OR of all N input bits. Since OR at v is sensitive to every input u, locality implies influence travels at most one host edge per step; therefore causal depth ≥ max_{u,v} dist_H(u,v)=diameter(H). Conversely OR flooding achieves depth = diameter(H) on connected H (1-bit local state, 1-bit messages, degree ≤deg(H)).

Exact table (n=2..6, N=n²):
- grid n×n diameter 2n−2; path N diameter N−1; ring N diameter floor(N/2) for N≥3.
- First path gap n=2 (3 vs 2); first ring gap n=4 (8 vs 6).
- n=6: grid 10, path 35 (ratio 7/2), ring 18 (ratio 9/5); ratios grow unboundedly, so for any fixed causal-slowdown factor c, sufficiently large 1D path/ring realizations violate depth ≤ c·(2D depth).

## Degeneracy/caveats (what makes geometry necessary)
If ports may be co-located at one site and local memory is unbounded, OR-all collapses to a single site with N-bit memory and zero communication rounds (recorded `centralized_degeneracy`). If long-range links or unbounded message size per edge/round? Message size is 1 bit here; allowing larger/fewer nodes or central buffers changes the tradeoff. Thus dimension is forced only under explicit non-degeneracy assumptions: injective ports/local memory bounds, locality/edge diameter, per-edge/state capacity, and bounded causal dilation; unbounded simulation of 2D by 1D remains possible with overhead (cf. CA intrinsic simulation/bulking prior art: Ollinger 2008; Boyer–Theyssier 2009). Next: extend lower bounds beyond all-to-all OR (Boolean functions with limited sensitivity, memory-bounded streaming, general local state q, asynchronous causal DAGs, random/irregular hosts).
