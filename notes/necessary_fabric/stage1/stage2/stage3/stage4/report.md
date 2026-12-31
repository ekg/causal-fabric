# Necessary Fabric Stage 4 Report

Governing vision `DIRECTION.md` and `AGENTS.md` read; orientation `orientation.md`.
Nested under `.../stage3/stage4/` and notes `.../stage3/stage4/`; Stage-1-3
frozen files preserved; living docs updated; Stage-1 manifest living-doc hashes
refreshed only.

## Results
1. **Stochastic POMDP (`stochastic_pomdp.py`)**: exact rational finite-horizon
   belief-DP over states `(orig_role0,current_role1,sensor)` with observation
   sensor and goal current_role1==orig_role0. Horizon H0..4 optimal success:
   deterministic probe 1/2,1/2,1,1,1; noisy p=1/4 1/2,1/2,3/4,3/4,27/32;
   noisy p=1/2 all1/2. Pre-damage memory p=1/4 gives H2/3/4=1 vs no-memory
   3/4,3/4,27/32.
2. **Infinite-site uniformity (`infinite_site_uniformity.py`)**: line repair
   min events n-1 for n=2..12 with witness propagation along path; no single
   finite uniform budget across unbounded site families (for any B choose n=B+2
   gives B+1>B).
3. **Bounded-eccentricity shortcut law (`fabric_response_law.py`)**: exact
   cap-1 theorem for source eccentricity<=2 plus one shortcut; exhaustive all
   directed graphs n=2,3,4: 8292 ecc<=2 source cases, 24772 checks, 0 violations,
   max delta1; eccentricity>2 counterexamples ring6 delta6, ring8 delta12,
   path6 delta4.
4. **Lean (`NecessaryFabricStage4.lean`)**: bounded-counter
   `bounded_counter_no_uniform_finite_depth` and
   `bounded_counter_separating_word`; compile rc0; standard axioms only; no
   forbidden tokens.
5. **Dispositions (`dispositions.md`)** cover all six carried tensions/open
   questions; verification gates in evidence_record.md.
No physical/quantum/gravity/agency/selection claim is made.
