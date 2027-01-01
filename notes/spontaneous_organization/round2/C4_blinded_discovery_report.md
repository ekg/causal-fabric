# C4 — Blinded homogeneous discovery report (Round 2, Program C)

**Preregistered, procedurally blinded homogeneous pair-event study.** 108 public training worlds (9 simple swap-equivariant rules, cycle/complete, n≤6, two initial conditions), 216 held-out queries across rule-shift (72), topology-shift (96) and both-shift (48) axes, and 432 matched random-reset/static nulls. Observer committed depth-2 threshold trees before reveal at horizons L=1–3 (primary L=2).

**Primary H1 FAILED.** For DYN (reachable terminal SCC size>1, all states non-consensus) at L=2 the tree collapsed to a constant-negative leaf: 23 positives/193 negatives; accuracy 0.893519 equals majority, balanced accuracy 0.500, TP=0, FN=23. At L=3 DYN improved to accuracy 0.916667, balanced 0.857626 (18 TP, 13 FP, 5 FN) but margin over majority (+0.023) missed H1's +0.10 gate. GEN_UNIFORM had zero training positives and 0/14 query recall.

**Nulls/controls (H3 supported).** Random-reset nulls: 216/216 ACTIVE and GEN_INC, but 0 DYN/PN/CORE; all 432 pairs matched n, edges, actions, initial state. Static nulls: FROZEN 108/216 exactly the one-active initials. **Measurement sensitivity (H5 supported):** query positives were ACTIVE 148, GEN_INC 130, PN 52, FROZEN 29, CORE 29, DYN 23, GEN_UNIFORM 14; 125 ACTIVE-true worlds were not DYN.

**Other preregistered results negative.** H2 not supported (A 0.8889, B 0.84375, C 1.0 vacuous—0 DYN positives). H4 not supported: canonical L=1 had 4 opposite-DYN collision groups (split vs random-structural kernels), L=2 had 0 opposite-label groups but 14 metadata collisions (max 12; mean compatible set 1.333).

**Data:** 648 trajectories retained (truth-recompute mismatches 0), four accessible SVGs passed metadata/hash check. Artifacts: `experiments/spontaneous_organization/round2/c_autonomous_discovery/c4_blinded_homogeneous/`. Single-agent procedural blinding; supplied topology; no damage/repair/physical-lift claim.
