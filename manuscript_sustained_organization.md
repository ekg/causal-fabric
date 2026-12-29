# The Necessary Organization of Computation — Living Synthesis

Stage 1 inaugural cycle, baseline `348152d5`, dialectic run `d-20261229T130319-f74ba1fa`. This is a living synthesis; Stage 1 establishes operational foundations, exact finite classifications, a three-team held-out blinded laboratory, accessible visualizations, prior-art verification and a Lean foundation, not a completed theory.

## 1. Question and commitments
What does the existence of sustained, generative computation require of a world? Start from operational distinctions, transformations, composition and dependence; no primitive global clock, spatial lattice, metric or fixed causal topology is assumed. Separate observable behavior/interventions, causal realization and mathematical representation. Observer equivalence, not externally supplied state labels, is central. Logical viability/exclusion is distinct from evolutionary selection or probability over universes. Mathematical results are kept separate from biological/physical interpretation.

## 2. Operational taxonomy and converged definitions
`approaches/operational_taxonomy.md` converges the independent lane proposals into one explicit finite vocabulary:
- finite operational world `W=(S,A,O,step,observe,viable,damage)` with declared actions/interventions and observations;
- behavior/observer signature = outputs under all action words; observer equivalence = equality of those signatures; realization class = worlds with declared resources (state/memory bits, message bits, causal depth, shared organization);
- persistence = viability/dynamics closure; repair = every damaged state from viability returns to viability under dynamics/declared repair; static/periodic/functional persistence and repair are separate predicates;
- role/entity identity = behavioral equivalence classes under replacement/re-encoding; re-encoding symmetry preserves viable/damage structure;
- generativity = exists declared action reaching a new autonomously stable, repair-stable viable role (explicit certificate; not a single scalar);
- necessity = property quantified over all admissible realizations satisfying public observations/resources.

## 3. Exact finite results
- **256-world two-component taxonomy:** distinction_closed 64, static_viable 112, periodic_viable 16, repairable 128; static_not_repairable 56, periodic_not_repairable 8, closed-not-repairable 32, repairable-not-closed 96, noise 6; independent verifier reclassifies all maps/witnesses. Properties are invariant across allowed re-encodings (4 state permutations preserving viable distinction and single-bit damage); 256 maps form 76 conjugacy orbits.
- **Generativity:** shared `_is_generative` predicate returns True for 5-state interventional witness and False for static/noise controls; verifier recomputes controls from stored roles/F/actions. Lean `GenerativeAt` mirrors the certificate (action reaches distinct role, viable, fixed, damage/restore fixed).
- **Centralized control:** one 2-bit site with 0 communication rounds and 1 repair action restores all four states to viable V={1,2}; distributed component/redundancy necessity is not invariant under centralization.
- **Necessity and roles:** hidden Moore models yield computed behavioral equivalence classes (state output-equivalent under all action words); minimal behavioral states give a lower bound ≤ hidden states for all 18 cases, with 10 strict gaps; equivalent states are replaceable behavioral roles. Full behavioral-equivalence partition refinement is invariant under state relabeling (operational role identity).

## 4. Three-team blinded held-out laboratory
Generator (`generator.py`/`world_models.py`) emits 18 opaque trace-only records `world_00..17`: all input words up to depth 3 and 16 held-out length-4 queries per case (288 query cells), with final outputs withheld in `data/private/hidden_truth.json`. Observers A/B run in isolated temp dirs containing only `public_corpus.json`; AST audits confirm no local/private imports. Both implement exact version-space prediction over smallest consistent Moore machines n≤3: **284/288 cells predicted, 284 correct, 0 wrong, 4 abstain; 0 wrong on in-class cases**. Held-out outputs are absent from public traces, so recovery is non-definitional. Hidden class is computed structurally as unique terminal SCC including unreachable states; observers make no hidden structural prediction.
Adversary (`adversary.py`) adds 10 cases: 8 unseen 2–4-state worlds plus an exact indistinguishable pair (`pair_0` 2-state unique terminal SCC; `pair_1` 3-state with unreachable absorbing state 2 giving two terminal SCCs) with identical public traces/queries but different computed structural classes, independently recomputed. Passive fixed-word classes 5 (`000`) and 5 (`111`) vs 7 active classes. Figures: `visualizations/world_taxonomy.svg`, `blinded_pipeline.svg`, `centralized_degeneracy.svg`.

## 5. Lean foundation
`OrganizationFoundations.lean` compiles rc0 standard axioms only, no placeholders/forbidden tokens: CausalWorld/Observer/SameView equivalence; ResourceBound and ResourceBoundedRealization monotonicity; MooreRealization/residual non-equality + cardinality lower bound for distinguishable histories (`finite_distinguishable_histories_card_le`) + concrete Bool witness; TransitionWorld/trace/ObsEquivalent refl/symm/trans; ViableInvariant/RepairableFromDamage positive/negative Bool witnesses; OrganizationProgram/GenerativeAt with concrete Bool generative witness and static control; centralized Fin4 repair theorem.

## 6. Independent investigations, prior art, scope
24 substantive independent-lane memos (10–27 KB each) across three laboratories cover all five DIRECTION.md cutting directions plus fresh foundations, adversarial critique, blinded protocol, Lean design, sources, network comparison, viability/selection, enumerator and synthesis. `prior_art/source_ledger.md` contains exact URLs/DOIs and abstract/snippet verification status from 29 Dec 2026 web_search for 9 primary sources; `prior_art/search_evidence.json` preserves query/response records; remaining DIRECTION queue is explicit verification debt. No priority/physics/agency claims; logical viability/exclusion distinct from evolutionary selection.

## 7. Open frontiers
General persistence/generativity/role-identity theory; resource/necessity lower bounds across broader realization classes; clock-free event models; observer-budget hierarchy; stasis/noise vs open-ended novelty; common fabric/dynamical geometry response laws; scoped relativity/quantum/gravity/biological interfaces; full-text prior-art theorem-label verification; expanded Lean beyond finite skeletons. Later stages derive concrete targets dialectically.
