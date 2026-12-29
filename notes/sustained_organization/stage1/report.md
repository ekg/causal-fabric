# Stage 1 Report — Sustained Causal Organization (Rework)

Baseline `348152d5`; additive lanes `experiments/sustained_organization/stage1/`, `notes/sustained_organization/stage1/`, root brief and living synthesis; root claims/prior artifacts unchanged.

## Findings
- **256-world taxonomy:** distinction_closed 64, static_viable 112, periodic_viable 16, repairable 128; static_not_repairable 56, periodic_not_repairable 8, closed_not_repairable 32, repairable_not_closed 96, noise_full_cycle 6. Independent verifier reclassifies every map/witness.
- **Generativity vs controls:** shared `_is_generative` predicate (distinct role reachable via declared action, autonomously fixed, viable, damage/restore repair-stable) returns True for 5-state witness and False for static/noise controls; verifier independently recomputes controls from stored roles/F/actions.
- **Centralized degeneracy control:** one site with 2-bit memory, 0 communication rounds and 1 repair action restores all 4 states to viable V={1,2}; distributed component/redundancy necessity is not invariant under centralization.
- **Three-team blinded held-out lab:** generator gives 18 opaque public trace-only records (depth-3 traces, 16 held-out length-4 queries each; 288 cells); observer A/B isolated sandboxes read only public corpus (AST audits clean); both exact version-space predictors (smallest consistent n≤3) predict 284/288 cells, all 284 correct, 0 wrong, 4 abstain, 0 wrong on in-class cases. Held-out outputs are absent from public traces, so recovery is non-definitional.
- **Adversary:** 10 cases (8 unseen 2–4 states + pair). Hidden class computed as unique terminal SCC including unreachable states; pair (2-state unique terminal SCC vs 3-state machine with unreachable absorbing state giving two terminal SCCs) has identical public traces/queries but different computed classes; observers make no hidden structural prediction; verifier recomputes pair and classes. Passive fixed-word classes 5 (000) and 5 (111) vs active 7.
- **Lean foundation:** rc0 standard axioms only, no placeholders: causal worlds, Observer/SameView equivalence, ResourceBound, Moore realization/residual witness, viable invariant/repair positive+negative Bool witnesses, TransitionWorld/trace/ObsEquivalent refl/symm/trans, GenerativeStep positive+negative concrete Bool, centralized Fin4 repair theorem.
- **Prior art and breadth:** 24 substantive independent-lane memos across three laboratories; 3 accessible SVG visualizations (`visualizations/{world_taxonomy,blinded_pipeline,centralized_degeneracy}.svg`); verified source ledger gives exact URLs/DOIs and abstract/snippet status for 9 primary sources (Chiribella–D'Ariano–Perinotti, Knuth–Bahreyni, Müller–Masanes, Surya, Benincasa–Dowker, Rupe–Crutchfield, Hardy, Pawłowski et al., Krakauer et al.), remaining DIRECTION queue flagged verification debt.

## Surprises
- Static fixed points, closed distinction and repair are sharply distinct (56 static-nonrepairable, 32 closed-not-repairable, 96 repairable-not-closed); centralized control erases the distributed separation.
- Exact version-space held-out prediction achieves high coverage/zero error on 284 cells while still abstaining on 4 and admitting hidden structural non-identifiability (terminal-SCC pair).

## Open questions
General persistence/generativity definitions and lower bounds beyond 4-state/Bool/Moore specializations; observer-budget hierarchy; clock-free event models; role/entity identity under replacement/repair/scale; common fabric/dynamical geometry; scoped quantum/gravity/relativity/biological interfaces; full-text prior-art reading; expanded Lean role/generativity/asymptotic theories. See DIRECTION.md and 24 lane memos.
