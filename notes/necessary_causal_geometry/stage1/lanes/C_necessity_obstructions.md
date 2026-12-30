# Lane C — Necessity, Controls and Obstruction Families

The exact catalog separates persistence, generativity and reparability rather than collapsing them into one scalar. Static identity h08 (V={0}) is persistent (reachable set {0} subset V) and non-generative (no new viable state) and non-repairable (single-bit damage cannot return to V under identity). Noisy NOT h09 is non-persistent (bit flips leave V={0}) but repairable (a flipped bit can be toggled back). Centralized const-hub h10 is persistent and non-generative yet repairable (damage at hub or leaf is reset/copied back). The explicit broadcast control c03 has an added broadcast event copying hub to all sites, operational hub-to-leaf distance1 and role classes [[0],[1,2,3]].

Necessity/obstruction results in Stage 1 are bounded: supplied graph edges are not necessary operational edges (h06), and a dead supplied edge changes supplied geometry/role orbits without changing any public behavior (h06/h07 exact pair). The dependency-cone lower bound is general under RespectsDeps, but a full all-parameter necessity characterization for sustained generative worlds remains an explicit open condition; the bounded lab supplies minimal satisfying/failing witnesses and counterexamples rather than claiming a universal law of geometry.


Independent C_results.json stores control truth table, h06 path mismatches, dead edge pairs and refuted hypotheses: supplied edge=>operational dependence refuted; persistence=>generativity refuted by static h08; nonpersistence=>no repair refuted by noisy h09; centrality=>nonrepair refuted by h10. Open all-parameter necessity remains unresolved; bounded witnesses are explicit.

