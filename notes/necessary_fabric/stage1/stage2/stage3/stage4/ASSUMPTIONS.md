# Stage 4 Assumptions

- **A1 POMDP:** finite state `(orig_role0,current_role1,sensor)` with orig∈{0,1},
  current role1∈{0,1}, sensor∈{0,1}; initial belief class0/class1 each 1/2,
  current role1=0, sensor=0; observation sensor only; goal current_role1==orig_role0;
  actions noop/set1/clear1/probe; probe noisy copies orig_role0 to sensor with
  flip probability p∈{0,1/4,1/2}. Belief DP exact Fractions over finite horizon
  H<=4 and deterministic observation-history policies. Pre-damage memory means
  policy observes orig_role0 before damage and may branch.
- **A2 Infinite-site:** line worlds n=2..12 with one-site propagation; repair
  events n-1; no uniform finite budget across arbitrary finite n; this is a
  finite-family uniformity boundary, not a claim about all infinite networks.
- **A3 Fabric law:** finite simple directed graphs; source distances shortest-path;
  shortcut added edge s->t; source eccentricity<=2. Exhaustive n=2,3,4 plus
  geometric proof; counterexamples ring6/ring8/path6; no physical geometry claim.
- **A4 Lean:** `NecessaryFabricStage4.lean` bounded-counter definitions use Nat
  counter min step and at_bound Bool; proofs use Lean lemmas/omega; axioms
  allowed standard Mathlib only (`propext, Classical.choice, Quot.sound`);
  no sorry/admit/native_decide/unsafe/custom axiom.
- **A5 Preservation/gates:** Stage-1/2/3 frozen stage files byte-identical;
  Stage-1 manifest living-doc hashes refreshed only; Stage-2/3 manifests
  unchanged; living docs updated; Stage-1/2/3 checkers PASS.
- **A6 Physical lifts:** none claimed; no physical/quantum/gravity/agency/selection claim.
