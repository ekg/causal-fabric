# Stage 5 Assumptions and Scope

Baseline `6e810963` (approved Stage 4); Stage1-4 artifacts, manifests and root claims.tsv stay byte-identical; Stage5 additive under experiments/necessary_causal_geometry/stage5/ and notes/necessary_causal_geometry/stage5/ plus living docs.

- Exact operator schema: arbitrary finite n, local Boolean truth tables, supplied_edges, intervention/read sites, single-site base_state_filter, noise/damage/repair masks with clear/set policies, control local/static/broadcast/centralized, broadcast_source, gate_site/gated rules. Paired-state BFS is exact by construction; named toggle_gate_reachability_graph exact for the broad class of all finite event-action networks (Lean theorem).
- Cone lower bound applies only to local rules plus coordinatewise masks (non-broadcast worlds); broadcast/control shortcuts are exact counterexamples to cone lower bound and are captured by exact operator (`d_op=1` witness B).
- Certificate calibration assumes `CertificateFaithful`: accepted structural certificate (normalized conditional action weights + scale profile) faithfully reports model's profile, hence accepted model lies in class. Public observation m,h1,support_edges alone is explicitly not observation-sound; heldout valid-support models share identical public observations with in-class cases yet are detected via certificate prior mismatch. Calibration without faithful certificates remains open.
- Physical/quantum/gravity lifts remain unresolved/unclaimed; no physical/agency claim.
- Lean Stage5 proves 4 named theorems with standard axioms only (propext for reachability; certificate theorems no axioms); no sorry/admit/native_decide/unsafe/custom axioms.
