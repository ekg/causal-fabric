# Stage 1 Status

Status: Stage-1 package complete; independent verifier PASS; 140/140 distinct tamper probes rejected (coverage header5/open_frontiers67/conditions20/summary35/visual13; categories causal13/supplied14/controls26/low8/blinded63/roles14/lean1/open2); pytest 5/5; Lean `NecessaryCausalGeometry.lean` rc0 standard axioms only (4 theorem checks); checker `check_stage1.py --json` PASS root and /tmp; prior artifacts/root claims preserved.

- Lab: 12 worlds (9 hypothesis +3 controls), exact operational/dependency/supplied distances, persistence/generativity/repairability, role orbits.
- Obstructions: h06 supplied d=1 vs operational d=3 witness [1,2,3]; h06/h07 exact behavioral pair with differing roles/edges; C5 star mimics 5 features but role classes differ.
- Blinded lab: 9 cases, 64 allowed/768 heldout queries, 6912 cells; 6606 predicted/correct, 0 wrong, 306 abstentions; 4 unique recovery/5 compatible ambiguity/0 observer-abstention cases; leakage passes.
- Gates: 9 conditions (5 theorem/3 counterexample/1 open), 12 claims, 4 Lean checks, 3 SVGs, prior preservation.
