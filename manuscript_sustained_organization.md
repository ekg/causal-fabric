# The Necessary Organization of Computation — Living Synthesis

Stage 1 inaugural cycle, baseline `348152d5`, dialectic run `d-20261229T130319-f74ba1fa`. This manuscript is a living synthesis; Stage 1 prioritizes exact operational foundations, counterexamples and a reproducible laboratory, not a completed theory.

## 1. Question and commitments

What does the existence of sustained, generative computation require of a world? Rather than embedding computation in supplied physics, start from operational distinctions: something can be distinguished from something else; transformations occur; transformations depend on and compose. Ask which organization is necessary across explicit admissible realization classes, which is contingent, and which permits computation to continue and develop. No primitive global clock, time coordinate, spatial lattice, metric or fixed causal topology is assumed at the foundation. Observable behavior/interventions, causal realization and geometric/mathematical representation are separated. Observer equivalence, not externally supplied state labels, is central. Logical viability/exclusion is distinguished from evolutionary selection or probability over universes.

## 2. Operational foundations and exact finite laboratory

Stage 1 defines finite operational organization worlds as finite state sets with autonomous dynamics `F`, declared damage maps, viable predicates/roles and intervention actions. The exhaustive component-world enumerator covers all `256` deterministic maps `F:{0,1,2,3}→{0,1,2,3}` on two binary components, with viable distinction `V={01,10}` and single-bit damage (two components; exact integers):
- 64 worlds preserve distinction in one step (`F(V)⊆V`); 112 have a viable fixed point; 16 have a viable non-fixed cycle; 128 are repairable from every single-bit damage.
- Critical separations: 56 have a viable fixed point yet are not repairable; 8 have a viable cycle yet are not repairable; 32 preserve distinction but fail repair; 96 repair without preserving distinction; 6 are full 4-cycle noise controls. Thus persistence, static viability, periodic persistence, repair and distinction invariance are genuinely distinct; no single state-persistence scalar identifies them.
- Constructed generativity witness vs controls: a 5-state interventional organization with seed, assembly action, damage/restore actions and observable roles is certified generative (new stable role reachable via assembly; damaged assembly restored to role-equivalent viable state), while static/noise controls fail the explicit certificate. Definitions are local and witness-based, not a universal scalar; `B2`/`D2` lanes analyze asymptotic/gaming objections.

## 3. Three-team blinded Moore laboratory

Generator, observer and evaluator/adversary roles are separated by modules and isolated subprocess sandboxes:
- **Generator** creates 18 finite Moore worlds (2–4 states), commits public trace tables for all input words up to depth 4 with opaque IDs `world_00..world_17`; hidden state count, transition table and independent hidden repair annotations stay in `data/private/hidden_truth.json`.
- **Observer A** (recursive continuation-response signatures) and **Observer B** (independent partition refinement) read only public traces, run in temp dirs containing only `public_corpus.json`; static AST audits confirm no generator/private imports or secret identifiers.
- **Evaluator** reveals hidden truth only after predictions: both observers recover the exact finite-horizon residual profile on **18/18** cases and predict valid lower bounds `max_d classes_d ≤ n_states` on **18/18**; observers do not predict the hidden structural terminal-SCC class at all (abstention 18/18); the adversary proves underdetermination by an exact pair with identical public traces and different computed structural classes.
- **Adversary** constructs 8 unseen 3–5-state worlds (both observers match exact profiles/lower bounds) and an exact indistinguishable pair with identical public traces but different hidden structural terminal-SCC classes (certified); passive single-word traces split the 18-world corpus into only 7 (word `0000`) or 6 (`1111`) classes while active all-word traces split it into 13 classes, an exact passive/active observer gap.
- `DIRECTION.md` requirement against trivial metrics is enforced by explicit static/periodic/noise controls and multi-criteria separation; the blinded pair proves hidden implementation/repair structure is not recoverable from declared passive traces.

## 4. Lean foundation

`OrganizationFoundations.lean` compiles rc0 with standard axioms only and no placeholders. It formalizes finite causal worlds, observer views and `SameView` equivalence; resource bounds; Moore realizations/residuals; proves `residual_distinguishable_ne` (states with distinct future rows cannot coincide), a concrete two-state nonvacuity witness; defines viable invariant/reachability/repair; proves `identity_fails_repair` (identity dynamics cannot repair one-way damage) and `constant_map_repairs_bool` (concrete positive repair witness). Theorem map records executable/Lean correspondence; generic repetition/noise and role-boundary formalization remain planned extensions.

## 5. Independent investigations and prior art

24 substantive independent-lane memos (multiple KB each) across three laboratories cover persistence/generativity definitions, observer/intervention equivalence, necessary organization/resources, entities/roles/identity, common fabric/dynamical geometry, repair/self-maintenance, asymptotic generativity, residual/minimal realization, adaptive networks, physical lifts, biological/distributed transfer, adversarial vacuity/noise controls, fresh foundations, blinded protocol, Lean design, primary sources, viability vs selection, network geometry comparison, enumerator design and cross-direction synthesis. Sources and verification debt are recorded in `notes/sustained_organization/stage1/prior_art/source_ledger.md`; established results, rediscovery, finite certificates and open conjectures are distinguished; no priority/physics/agency claims.

## 6. Open frontiers

Exact general theory of persistence/generativity; resource lower bounds and separation families beyond tiny finite worlds; active/passive observer hierarchies under general budgets; role/entity identity under replacement/repair/scale; common fabric and response laws; criteria that exclude stasis/noise without excluding open-ended novelty; interface to causal order/quantum/gravity with explicit axioms; biological/distributed operational tests; primary-source full-text verification; Lean formalization of role identity and generativity; later dialectic stages derive concrete targets from these discoveries.
