# Round 30 Additive Errata for Round 29 Partition-Only Wording

*Additive errata; no Round-29 historical file is modified. Baseline for this
note: clean approved Round-29 commit `71970a56bcbf562932b95a81a8696ef1a38ad443`.*

## Stale wording identified

Two Round-29 implementation/source notes retain the earlier partition-only
rationale that was superseded during the Round-29 audit remediation:

1. `experiments/round26_round29/core.py` lines 152 and 285 describe the
   `partition_search_two_components` helper as if an arbitrary local
   compatible set must be a union of the seven canonical blocks and therefore
   as if `[6,6]` followed from a partition-of-blocks lower bound.
2. `sources/round26/round29/source_validation.json` novelty/caveat text says
   the six-event lower bound is scoped to disjoint canonical blocks / a
   "canonical 7 blocks -> [6,6] exact under declared partition reduction".

This wording is false in general (for example, a component-0 closure of
residual 2 is a proper subset of canonical block `{0,2}`), and it is not the
basis of the accepted Round-29 result.

## Superseding Round-29 result (already present in the committed
## Round-29 artifacts) and Round-30 confirmation

The exact Round-29 lower bound is established by
`experiments/round26_round29/core.py::local_cover_lower_bound`: all 26
I-closed, output-consistent, private-readiness-consistent subsets per
component are enumerated, and all families of distinct subsets through size
5 are exhausted with zero valid families (counts 26, 325, 2600, 14950, 65780
for sizes 1..5; five valid families at size 6 per component). Any multiset
family of at most five local states has a distinct-support subset of at most
five supports that inherits cover, initial-closure and step-target
containment conditions, so no realization with fewer than six states per
component exists. The persisted 6x6 witness network independently satisfies
behavior and refinement checks. Round-29 claims R29AVL-03 and the Round-29
manuscript already state this non-partition cover rationale.

Round-30 independently reconstructs the original six-event availability
specification, re-derives the 26 candidate subsets and family counts with
`experiments/round26_round30/verifier.py`, verifies the 6x6 witness by product
BFS/support replay, and confirms the exact Pareto state profile `[6,6]`.
The canonical-block Bell(7)=877 enumeration remains documented only as a
secondary witness search, never as the lower-bound justification.
