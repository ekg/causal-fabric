# Shared Experimental Protocol — Spontaneous, Self-Maintaining Organization

Status: living protocol v1 (2026-12-31). Additive only; does not modify any
frozen prior tree, claim, or historical record. Governed by `DIRECTION.md`,
`SPONTANEOUS_ORGANIZATION_PROGRAM.md` and
`notes/spontaneous_organization/orientation.md`. Every lane under
`experiments/spontaneous_organization/lanes/<lane>/` and
`notes/spontaneous_organization/programs/` follows this protocol or declares
an explicit, recorded deviation.

Precedent: the three-team separation and leakage-checklist pattern of
`notes/sustained_organization/stage1/independent_lanes/C4_blinded_three_team_protocol.md`;
general simulation-study discipline (separate simulation and analysis teams,
blinding analysts, adversarial collaboration) in Siepe, Bartoš, Morris et al.,
"Simulation Studies for Methodological Research in Psychology: A Standardized
Template for Planning, Preregistration, and Reporting", *Psychol Methods*
(2024), doi:10.1037/met0000695,
https://pmc.ncbi.nlm.nih.gov/articles/PMC7616844/ (ADEMP-PreReg; view adopted:
preregistration fixes distinctions, amendments are logged, not concealed).

## 1. Roles and separation

Three functionally distinct roles; one person may hold two only in a smoke run,
which is labelled **unblinded** and cannot support claims of independent
reproduction.

- **Generator (G).** Designs world families, rule samplers, initial conditions,
  disturbance processes and interventions. Writes world specification cards and
  the held-out split. G never scores outcomes.
- **Measurement/Observer (M).** Defines and computes operational measurements
  from observable traces and the declared interface only. M sees only the public
  split and the world specification (not held-out identities, not target labels).
  M writes the measurement specification and committed predictions. M never
  edits G's worlds or E's scoring.
- **Evaluator/Adversary (E).** Holds held-out truth and target labels, freezes
  the scoring script before reveal, runs pre-registered scoring plus tamper
  probes and adversarial variants, and publishes all results including
  negatives. E never edits G's worlds or M's measurements/predictions.

Communication is via append-only, content-hashed handoff files (world card,
measurement spec/prediction, score report). No shared mutable state or shared
RNG seed across roles; seeds are drawn and reported by E. Compute budgets per
role are logged. A **leakage checklist** is filled in every run manifest:
which files each role read, hash equality of frozen inputs, and confirmation
that M's predictions predate held-out reveal.

## 2. Pre-registration and blinding

Before any discovery-world run, write `prereg.json` recording:

1. Question and which of the seven levels (planner-achievable, legally
   reachable, typical endogenous, fair-schedule robust, self-maintaining,
   self-enabling, sustained unbounded) the run speaks to.
2. World class, rule sampler and prior, initial conditions, disturbance model,
   budget, horizon, stopping rule, exclusions, multiplicity handling.
3. Operational measures and the decision rule (`pass`, `fail`, `abstain`),
   predicted direction or uncertainty label.
4. Planned ablations, shuffles, matched-cost controls and negative examples.

`prereg.json` is hashed and timestamped. Post-hoc changes are append-only
`AMENDMENT` records naming the reason and the date; results computed under an
amended protocol are labelled accordingly. M commits predictions before E
reveals held-out labels. Scoring script hash is part of the manifest. Where a
full three-role run is infeasible, the run is labelled **unblinded** and its
claims are provisional.

## 3. Calibration worlds vs discovery worlds

**Calibration worlds** (hand-designed scaffolds/roles, path6, threshold worlds,
prior Autonomous Organization constructions) exist only to validate
instruments, check exact enumeration, and compare against known answers. They
are never evidence of spontaneous organization.

**Discovery worlds** must satisfy, per world-specification card:

- **Homogeneity:** uniform local rules, interchangeable components, no
  designated root/site/role/index/sequence.
- **Symmetry accounting:** state explicitly which of law symmetry,
  initial-condition symmetry, individual-realization symmetry and distribution
  symmetry hold; any asymmetry source (e.g. random seed, stochastic fluctuation)
  is named and its minimum quantified.
- **No encoded target:** the desired organized shape is not written into the
  transition rule, action set or initialization.
- **Supplied vs generated connectivity** are separated and labelled; potential
  connectivity supplied a priori is a declared specialization, compared against
  alternatives (e.g. locally generated adjacency/commitment).
- **No special structure-installation action**, no hidden planner, no
  privileged scheduler information.

## 4. Controls

- **Shuffling.** Relabel sites/components uniformly at random and re-run;
  permute rule tables and role labels; shuffle event order within
  causal-equivalence classes (independent events) and report the equivalence
  relation used, distinguishing linearization counts from physically distinct
  causal histories. Label-shuffled transfer/decoding is a baseline.
- **Ablation.** For each claimed enabling structure, remove it while holding
  interface, observation and budget fixed: remove maintenance/decay, remove
  repair/closure rule, remove scaffold rule, remove information channel, remove
  prior organization. Ablations must be run, not asserted.
- **Matched-cost controls.** Every comparison matches event budget, site count,
  per-event read/write cost, stochastic trial count or probability horizon, and
  rule description budget. If the rule-class description length is used, state
  the metric (e.g. explicit table size) and its scope. Compare against
  randomized simple rules of the same arity, alphabet and roughness.
- **Randomized simple homogeneous rules.** Define the syntactic rule class,
  sample uniformly (or enumerate exhaustively for small classes) with a
  declared seed, and report sample size, coverage and every seed's outcome.
  No post-hoc filtering except pre-registered complexity bounds.

## 5. Negative examples (required in every lane)

At least one each, where meaningful: (i) do-nothing static persistence;
(ii) endlessly noisy non-generative activity; (iii) extinction/death;
(iv) supplied-structure calibration world; (v) planner-achievable but
low-probability / never-typical world; (vi) cost-matched random-rule control.
Negative results are primary results and are retained in claims/dispositions.

## 6. Measurement sensitivity

Every measure states: observation interface, coarse-graining, intervention
set, horizon, and estimator. Report sensitivity to: horizon cut-off,
site/role relabeling, coarse-graining choice, observer memory, sampling rate,
metric definition, and threshold values. Distinguish conclusions that are
robust to the whole declared family of measurement variants from those that
reverse (record the reversal as a boundary). M's measure is fixed before label
reveal; sensitivity analyses are pre-registered.

## 7. Representative trajectories and accessible SVG metadata

Preserve raw trajectories (state sequence + event log, exact values) covering
formation, maintenance, differentiation, failure and recovery. Selection is
pre-registered or all trajectories are retained; do not retain only successes.
Visualizations are regenerated from raw by a frozen script and are accessible:
SVG with `role="img"`, `<title>` and `<desc>`; `visualizations/metadata.json`
records schema, figure roles/titles, key semantics (e.g. trajectories, Lean
theorems, boundary counterexamples) and raw-file checksums. A `--check` mode
verifies metadata/hash consistency.

## 8. Exact arithmetic and reporting

Finite enumerations and BFS counts are exact integers; probabilities are exact
reduced rationals; Monte Carlo estimates report repetitions, seed, MC standard
error and interval. Floating point is permitted only with stated tolerance and
justification. Report denominators, exclusions, budget, rare-event counts and
multiplicity. Never silently round; report every sampled rule/seed or state
that the class was exhaustively enumerated. Probabilistic claims are stated as
attainment/positive-probability/almost-sure/fair-schedule claims separately;
the historical noisy-probe zero-error attainment error is not repeated (see
program brief errata requirement).

## 9. Evidence, claims and dispositions conventions

- `claims.tsv`: columns `id, status, claim, evidence, provenance, scope,
  caveats, owner, stage`. `status` ∈ {`theorem`, `counterexample`, `empirical`,
  `calibration`, `protocol`, `refuted`, `open`}. Label provenance exactly;
  calibration evidence never substitutes for discovery evidence.
- `evidence_record.md`: artifact list, commands run with exact result lines,
  key exact numbers, filenames and hashes.
- `dispositions.md`: every carried-forward tension and open question is
  explicitly disposed as resolved / resolved-scoped / refuted / open with an
  evidence pointer. Preserve refuted ideas; never rewrite frozen files.
- `orientation.md` (program level) is cited; lane reports include the short
  orientation record required by `AGENTS.md` (question, alternatives,
  advance/boundary/failure, avoidance of count-progress, unresolved/redirect).
- Lean: load-bearing definitions/theorems formalized; no
  `sorry`/`admit`/`native_decide`/`unsafe`/custom axioms; standard Mathlib
  axioms only; exact `#print axioms` recorded.
- Physical/quantum/gravity lifts remain conditional and unclaimed unless
  explicit additional axioms are stated and proved.

## 10. Lane checklists

Each lane's `prereg.json`, `claims.tsv`, `evidence_record.md`,
`dispositions.md` and manifest must include the common checklist below plus its
lane items:

**Common (all lanes).** Orientation record; prereg + amendment log; roles and
leakage checklist; shuffling/ablation/matched-cost/randomized-rule controls;
required negative examples; measurement-sensitivity analysis; representative
trajectories and accessible SVG metadata; exact reporting; claims/dispositions;
literature engagement via web search with primary sources and exact citations
(separating established results, rediscovery and new contributions); Lean
formalization if load-bearing; explicit scope/caveats; no physical lifts
without axioms.

- **A. Homogeneous universes.** Check law/IC/realization/distribution symmetry
  separately; rule equivariance under site permutations (or declared subgroup);
  no privileged root/index/activation convention; search uniform-family simple
  rules; quantify minimum asymmetry source; decline to count calibration
  path6/threshold worlds as spontaneous; negative controls: symmetric fixed
  point, trivial death, rule-encoded-shape flagged and excluded.
- **B. Informational cost of scheduling.** Define scheduler information and
  selection bias operationally (bits, event choices, planning horizon);
  compare uniform enabled-events/sites, local stochastic dynamics and fair
  adversarial schedulers; count causal-equivalence classes, not raw
  linearizations; matched budgets across schedulers; report rarity of
  successful histories; state theorem/counterexample linking scheduling
  information to organization; include planner-achievable low-probability
  negative examples and schedule shuffles.
- **C. Self-maintaining causal fabric.** Implement decay/unavailability unless
  maintained; maintenance/repair closure by operations the structure enables;
  no instantaneous cycles or hidden global coordinator; remove privileged node
  zero and index-directed activation; label supplied potential connectivity vs
  genuinely generated connectivity; damage/repair and ablation tests; negatives:
  static persistence, runaway growth, decay without repair.
- **D. Emergent geometry.** Infer locality/connectivity/boundaries/dimension
  from operational interventions and transport cost, not supplied adjacency;
  compare geometric-order networks with non-geometric low-diameter networks;
  matched budgets for successful vs unsuccessful worlds; explicitly do not
  equate low diameter with spatial dimension; coarse-graining/relabeling
  invariance; sensitivity to metric definition; negatives: star/complete
  saturation.
- **E. Cumulative organization.** Operational measures (expanded reachable
  behaviour, reduced construction cost, qualitatively new transformations,
  raised future capacity), not site/role/event counts alone; ablations removing
  prior organization; matched-cost controls; unbounded family or explicit
  finite-scope declaration; distinguish accumulation, replication, computation,
  functional differentiation and open-ended generativity; negatives: count
  growth without function, replication without accumulation.
- **F. Statistical and asymptotic theory.** Families indexed by size, resources,
  interaction structure, disturbance and rule complexity; exact rational
  probabilities, MC SE and repetition counts; threshold/scaling statements with
  denominators; justified distribution/prior; finite recurrence vs persistent
  organization in growing/infinite systems; pre-registered scaling hypotheses;
  boundary critical cases retained.
- **G. Information, tensor geometry and representation.** Definitions invariant
  under site/role relabeling/coarse-graining; recompute correlation premium and
  projection loss independently; compare alternative representations and
  coarse-grainings; representation-invariance checks and counterexamples; no
  supplied metric/state description; Lean correspondence for load-bearing
  results; negatives: representation-dependent artefacts.
- **H. Independent foundational approaches.** Fresh formalism not importing the
  existing operational primitives; declare axioms; compare competing
  definitions/models on shared benchmark worlds and this protocol's controls;
  report where definitions disagree or collapse (degenerate-definition
  negative); no claim of superiority without matched-cost evidence.

Deviations from this protocol are recorded as dated amendments in the lane's
manifest with rationale and affected claims.
