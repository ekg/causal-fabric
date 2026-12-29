# Stage-2 Rework Verification Checklist

- Family: 18,688 exact worlds incl causal_depth d=1,2; 12 classes; 2,287 orbits; all properties orbit-invariant; class counts verified.
- Boundary/controls: independent verifier recomputes property counts, class counts, thresholds (5 dimensions), classification flags, low/high witnesses, and classifies control F maps (identity/static_nonrepairable/noise/full-cycle/centralized repair).
- Adaptive: raw predictions/transcripts stored; independent verifier recomputes per-case/cell outcomes from public/hidden raw data, enforces length-3 query pool, <=3 budget, disjoint from length-4 target cells, per-case compatible-model counts, zero in-class wrong, active strict ambiguity reduction; package evaluated blocks deeply compared to recomputation.
- Pair45: terminal SCC classes computed, unreachable state 4, identical traces/behavior, no bounded query certificate verified.
- Tamper suite: 35/35 targeted corruptions rejected (summary, class counts, thresholds, classification, witness rules, controls, central repair, per-case adaptive fields, raw eval blocks, pair/manifest/audit/scope).
- Lean: rc0 standard axioms only; nontrivial redirection replacement theorem + resource necessity + impossibility pair.
- Stage1 fixes: all 26 DIRECTION works covered in ledger, unique numbering, status labels, stale lines fixed; Stage1 manifest refreshed and checker PASS.
