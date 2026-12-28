# Lane F — Observer equivalence and possible universes (Dialectic II, Stage 1)

Baseline `a60a979`. Model observer families explicitly by budgets: local memory bits, communication radius/messages, intervention/query access, causal-access horizon, and knowledge of presentation class. An observer-equivalence relation `U ~_O V` holds iff all permitted observations/interventions produce identical transcripts/results.

## Prior art lenses
Automata/process equivalence (bisimulation/trace equivalence; Winskel–Nielsen event structures vs trace languages), network tomography identifiability (Lawrence et al. 2006; active vs passive probes), automata learning/active queries; distinction between observational equivalence and architectural isomorphism.

## Exact Stage-1 evidence
On five small universes (`path9_r1`, `ring9_r1`, `grid3x3_r1`, `torus3x3_r1`, `ring9_r2`):
- single-site passive OR trace yields 1 equivalence class (all `[T,T,T,T]`);
- max cover in-degree yields 2 classes (3 vs 5);
- full label-free order invariant signature yields 5 classes.
This is an exact finite hierarchy: stronger causal/observer access strictly refines equivalence. Public blinded records contain only `n` and transitive relation masks; geometry labels are hidden; relabeling leaves observer invariants unchanged on all 16 cases. 1D radius-2 vs 2D radius-1 show that even unbounded order invariants must be chosen carefully: simple degree/profile can agree while a pairwise cover-intersection invariant distinguishes them.

## Open
Characterize equivalence classes for arbitrary admissible observer budgets; weakest budget to identify each geometric invariant; passive vs active gaps; observe that full causal order access is not automatically full geometry (isomorphism vs invariants); include infinite families and adversarial alternatives in later stages.
