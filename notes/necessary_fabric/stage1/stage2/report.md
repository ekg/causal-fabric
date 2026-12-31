# Necessary Fabric Stage 2 Report — Policy classes, scaling, interface access, and resolutions

Governing vision `DIRECTION.md` and `AGENTS.md` read; orientation in
`orientation.md`. Stage-2 work nests under Stage 1 and preserves all frozen
Stage-1 stage files and prior necessary-causal-geometry artifacts.

## Deliverables

1. **Policy-class characterization (`policy_classes.py`)** on exact finite
   local-event worlds:
   - common-repair control `scramble1`/`clear1`: all policy classes possible;
   - noncollapsing damage pair `S={(0,0),(1,1)}`, `D(0,0)=(0,1)`,
     `D(1,1)=(1,1)`: no common open-loop word, but deterministic state-feedback,
     full-observation and site0-observation policies possible; coarse
     observation policy impossible; hidden-label policy possible;
   - collapsing pair `erase0: (0,0),(1,0)->(0,0)`: no common word and no
     deterministic state-feedback/full/site0/coarse policy possible; hidden
     original-class label policy possible (`[]` vs `["set0"]`).
   Common-word existence is exact by finite product-state BFS over all finite
   words. Lean `NecessaryFabricStage2.lean` proves
   `state_feedback_policy_retains_distinction` and
   `observer_policy_retains_distinction` (both no axioms).
2. **Parametric geometry scaling (`fabric_scaling.py`)**: exact directed-ring
   formulas `d_k(j)=min(j,1+((j-k) mod n))` (k=floor(n/2)) and all-pairs
   formula, verified against independent exact BFS for n<=10 and evaluated to
   n=64. Source-sum delta grows 12 (n=8) to 992 (n=64); star hub delta stays 0,
   leaf1 delta stays 1, diameter stays 2. Low diameter saturates response rather
   than revealing geometry.
3. **Observer-interface ladder**: n=4,6,8 ring baseline/shortcut pairs:
   restricted signal interface excluding `short_forward` equivalent (relation
   size 24 at n=8); full interface not equivalent with witness
   `["short_forward"]` (relation size 4); flag-reading interface not equivalent
   at empty word (relation size 1); minimum separating actions 0/1/none.
4. **Explicit dispositions (`dispositions.md`)** for every carried-forward
   tension and open question, with evidence and scope.
5. **Living syntheses updated**: `NECESSARY_FABRIC_PROGRAM.md` and
   `manuscript_necessary_fabric.md` now include Stage-2 results/scope; Stage-1
   manifest living-doc hash entries refreshed, while Stage-1 frozen stage files
   remain byte-identical and Stage-1 checker still PASSES.

## Verification

`verifier.py` independently recomputes policy classes by product BFS, ring/star
formulas and small-n bitmask BFS, interface ladders by independent product BFS,
scope strings and results; PASS with 30 tamper probes across 6 categories.
`check_stage2.py --json` PASS from repo root and `/tmp` (manifest hashes,
preservation, verifier, Lean compile/axioms, pytest, visualizations, Stage-1
checker). `pytest` 4 passed. Three accessible SVGs plus metadata match raw.
No physical/quantum/gravity/agency/selection claim.
