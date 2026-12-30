# Lane B artifact — necessary organization, observer access, resource tradeoffs

Files: `experiments/necessary_fabric/stage1/lane_b.py`, `NecessaryFabricStage1.lean`, `core.py`, `data/raw.json`.

## Load-bearing result (conditional retention theorem)

**B_RETENTION_INJECTION.** In a finite deterministic local-event world, if a single common repair action word `r` restores the observable behavior of every state in a set `S` after a fixed deterministic damage action `d`, then `d` must be injective on `S`: distinguishable states cannot collapse to one damaged state. Lean: `recovery_preserves_distinct_damaged_states` (no extra axioms) and operational corollary `repair_restores_empty_continuation`.

Exact witness: two-site world, states (0,0) and (1,0); damage `scramble1` gives (0,0) and (1,1) (distinct); common repair `[clear1]` yields both originals. Collapse boundary: `erase0` maps both states to (0,0); exhaustive search over all words up to length 3 finds no common repair word restoring both; finite enumeration of 64 unary-bit damage/repair-map combinations has 4 universal restore pairs and 0 universal restores with collapsed damage.

Scope counterexample F3: with a hidden original-class label channel, repair of the collapsed state differs (`[]` for class 0, `[set0]` for class 1); the necessity is conditional on a common observer-accessible repair policy, not an unrestricted universal statement.

## Observer/access tradeoff

Direct realization (pulse = one local event) and three-site hidden-relay realization (pulse = two local events through hidden site h) are exactly bisimilar for read sites {0,2} and actions pulse/reset1/toggle (product relation size 6). Realization costs are 1 vs 2; after pulse hidden site h differs (0 vs 1) while observable outputs agree. Thus causal realization distance is not identifiable from this behavioral interface; reading h or measuring realization cost distinguishes them.
