# Lane A — Reconstruction of cellular universes (Dialectic II, Stage 1)

Baseline `a60a979`. Scope: foundational formulation and lab protocol; no claim of novelty beyond cited prior art.

## Formal framing
A **presentation** is hidden ground truth: sites `V`, local state alphabet `Q`, radius/neighbour relation `N`, update rule `F`, boundary condition, and optional time-layer ordering. A **public observation** is obtained by erasing coordinates/site names/implementation metadata and exposing only a declared observer interface: local trace(s), local causal patch, unlabeled causal relation, or active-query responses. A **reconstruction** maps public records to candidates modulo observer-equivalence/isomorphism; recovering one compatible presentation is weaker than proving an invariant necessary across all presentations.

## Prior art and lessons (verified sources in source_ledger)
- Ollinger, *Universalities in cellular automata: a short survey* (HAL hal-00271840, 2008) and Ollinger handbook chapter: intrinsic universality is relative to a declared simulation/bulking relation—so “same universe up to simulation” and “same geometry up to isomorphism” must be separated.
- Boyer–Theyssier, *On local symmetries and universality in cellular automata* (arXiv:0902.1253, 2009): shift-invariance/local symmetries matter for intrinsic simulation.
- Network tomography surveys (Lawrence et al. 2006; monitor-placement literature): identifiability is model-relative and passive traffic vs active probes give different coverage; supports our observer-budget framing.

## Stage-1 exact experiments
Our `core.py` generates 1D path/ring and 2D grid/torus layered causal posets, erases coords, relabels events, and tests label-free invariants. On the radius-1 declared corpus (16 cases, 14 scored), max immediate cover in-degree separates 1D (≤3) from 2D (≥5): 14/14 correct; all 16 invariant under relabeling. Restricted one-feature observer cannot distinguish `ring9_r2` (1D radius 2) from `torus3x3_r1` (2D radius 1) by cover degree (both 5). Single-site passive OR-flood observer sees identical trace `[T,T,T,T]` on 1D path-9 vs 2D grid-9×9 (active sites 7 vs 25), a finite-horizon indistinguishability threshold.

## Follow-up protocol
Generator team writes secret ground truth and releases only public records; observer team commits to algorithm/predictions before key release; evaluator scores and constructs adversarial alternatives; include guaranteed non-identifiability cases (single-site trace, radius-bounded local patch, 1D radius-r vs 2D radius-1 local degree ambiguity). Required next milestones: exact isomorphism/canonical certificates for small finite posets, infinite families of indistinguishable pairs under stated observer budgets, and active intervention thresholds.
