# B3 — Supplied, realized, effective and observer-recoverable geometry

*Round 2 Program B note. Governing vision: `DIRECTION.md`. Orientation sources
read in full before this work: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`, and
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Artifacts:
`experiments/spontaneous_organization/round2/b_endogenous_geometry/`.*

## Orientation record

1. **Conceptual question.** From `DIRECTION.md` / the Round-2 directive: under
   what conditions can an organization maintain and develop the causal fabric
   necessary for its own continued existence? This B3 component asks the
   prerequisite question: when are *supplied potential geometry*, *realized
   active geometry*, *effective causal geometry* and *observer-recoverable
   geometry* distinct, and what measurable definitions and intervention/
   observation protocols separate them without a primitive global clock,
   lattice, metric or dimension?

2. **Alternatives, competing formulations, assumptions.** Apparent geometry
   could be only (a) schema-declared possible links, (b) currently active
   registers/edges, (c) interventionist causal accessibility through enabled
   local-event schedules, or (d) an equivalence-class invariant of declared
   observation traces. These may coincide in simple fixed-topology worlds and
   diverge once links are gated, jointly enabled, dynamically installed,
   expensive, hidden behind an unobserved interface, or never realizable.
   Assumptions: finite deterministic asynchronous local-event worlds, one-site
   writes, binary sites, exact integer costs, explicit surgical interventions
   holding non-intervened sites (including registers) fixed, trace semantics
   recording initial observation, post-action observations and terminal
   disabled markers. No stochasticity, asymptotics, infinite sites, physical
   matter, quantum theory or gravity is assumed.

3. **What counts as advance, boundary, failure.** Advance: measurable layer
   definitions plus exact finite counterexamples showing all four notions can
   diverge, including a joint-mechanism effective hyperedge invisible to
   pairwise influence and to realized adjacency, and a direct-vs-relay pair
   identical at the signal observer interface while having different effective
   causal distance and realization cost. Boundary: supplied potential can be
   operationally unrecoverable even with full site read access; observer
   recovery depends on action alphabet and observation depth; effective geometry
   depends on schedule protocol (unrestricted vs frozen link installation) and
   process measure (hop vs cost). Failure would be collapsing the layers to one
   graph, treating supplied adjacency as causal access, equating pairwise
   influence with joint mechanism, or assuming observer equivalence gives
   realization distance. None of these failures remains in the reported suite.

4. **Avoiding count/checklist progress.** The 989 independent verifier checks
   and 11 contract tests are validation scaffolding, not explanatory progress.
   The substantive result is the layer separation and exact divergence
   witnesses, not theorem/test counts.

5. **Unresolved / redirection.** No stochastic damage/extinction, unbounded
   history, infinite-site or scale transition theory is included; no
   endogenous formation of geometry by uniform autonomous rules is shown (links
   here are set by declared events/protocols, not self-assembled organization).
   The next step in Program B is to couple these four layers to self-maintained
   active fabrics under matched memory/communication/maintenance costs and to
   test which layer predicts long-lived organization. Physical/quantum/gravity
   lifts remain conditional and unclaimed.

## Measurable definitions

A world is a finite site set, finite alphabets, initial state and named local
events `e=(R_e, w_e, φ_e, c_e)`; an enabled event writes exactly one site.
Histories are finite words; integer costs are declared process measures, not a
clock.

- **L1 Supplied potential geometry `G_sup(W)`.** State-independent declared
  directed link set over signal sites (fallback: read→write support projection
  of raw events onto signal sites). A link may have a topology-register site.
  `G_sup` can include dead links that are never active or activatable.
  Measured by link set and supplied directed hop distances.
- **L2 Realized active geometry `G_act(W,s)`.** Subset of `G_sup` whose
  declared register is nonzero (all supplied links if no register is declared).
  Measured by active link set, active reachability and active hop distances.
- **L3 Effective causal geometry `G_eff(W,s;A)`.** For schedule alphabet `A`
  (raw local events) and nonempty `J ⊆ signal_sites \ {v}`, `J` is an
  *influence set for target v at s* iff there are two states agreeing outside
  `J` (all registers and other sites held at `s`) and a common finite word
  `w ∈ A*` executable from both such that final `v`-values differ.
  Inclusion-minimal influence sets with minimal event count (`d_eff_hops`) and
  minimal declared event cost (`d_eff_cost`) form the effective causal
  hypergeometry; singleton minimal sets give the pairwise influence graph.
  This is the local-event surgical-intervention analogue of Pearl (2010,
  Definition 6/eq. 29); see `sources.md`.
- **L4 Observer-recoverable geometry.** Relative to a protocol
  `P=(R_obs, A_obs, depth cap?)` and trace semantics
  `[initial read projection, projection after each successful action, terminal
  ('disabled', action) marker retaining prior observations]`. Two candidates
  are `P`-equivalent iff all finite words in `A_obs` yield identical traces;
  exact finite product BFS decides this, yielding minimal distinguishing word,
  depth and exact relation size for equivalent pairs. For candidate class `C`,
  a geometry feature is `P`-recoverable at a candidate iff constant on its
  `P`-equivalence class; recovery profiles report nonconstant classes and
  distinct values.

Interventions are surgical site assignments (not counted as schedule events).
Schedule alphabets can be unrestricted or **frozen** (excluding events that
write topology registers). Observer protocol macro-actions expand to local
events and observations are recorded after the macro completes.

## Worlds and exact separator findings

Seven finite binary worlds (`W1`–`W5`, with direct/relay and dead/no-link
pairs) give 13 state-layer reports in `data/results.json`.

- **L1 ≠ L2.** In `W1`, `G_sup` has 3 links (`0→1,1→2,0→2`) and supplied hop
  `0→2 = 1` in every state, while `s_empty` has 0 active links and `s_chain`
  has 2 with active hop `0→2 = 2`. In `W5` a declared dead link differs from
  no link while active geometry is empty in both.
- **L2 ≠ L3.** In `W2`, `s_open` and `s_blocked` both have active link
  `{0→1}`, but `d_eff_hops(0,1)=1` vs `∞` because a nonrenewable gate is 1 vs
  0. `s_inactive` has no active link yet unrestricted `d_eff(0,1)=2` via
  `['link_on','prop']`; frozen schedule gives no influence. `s_blocked` vs
  `s_dead` have different active link sets but identical empty effective
  pairwise geometry. In `W3`, active links `{0→2,1→2}` coexist with an empty
  pairwise effective graph: the only minimal influence set for site 2 is the
  joint set `{0,1}` (1 hop/cost, witness `['merge']`). Pairwise graph
  projections of `G_eff` are therefore insufficient; hyperedges are required.
- **L3 ≠ L4.** `W4_direct` and `W4_relay` are exactly trace-equivalent on read
  sites `{0,2}` under protocol actions `{pulse,reset1,toggle}` for all finite
  words (exact relation size 4), yet have different supplied links
  (`{0→2}` vs `{0→1,1→2}`), different internal `d_eff(0,2)` (1 vs 2; witness
  `['d_prop']` vs `['r_copy01','r_copy12']`), and pulse realization cost 2 vs
  3. Reading hidden site 1 separates them at `['pulse']` (depth 1). In `W5`,
  dead-link and no-link worlds are trace-equivalent even reading all four sites
  with all four action labels attemptable (relation size 2) while `G_sup`
  differs, so supplied potential is not behaviorally recoverable.
- **Observer protocol boundaries.** On `W2` with read site 1, restricted
  actions `{pulse0,clear0,prop,consume}` make `s_inactive` and `s_blocked`
  equivalent (relation size 4) despite different active and unrestricted
  effective geometry; adding `link_on` separates them only at minimal depth 2
  (`['link_on','prop']`, depth-1 traces equal). `s_open` vs `s_blocked`
  separates at depth 1 via `['prop']` because the disabled marker distinguishes
  enabled vs disabled even though observed values are 0 in both. Reading
  register site 2 with no actions separates `s_blocked` from `s_dead` at depth
  0 although their effective pairwise geometry is both empty; observer-
  recoverable geometry is neither a coarsening nor a refinement of effective
  geometry in general.
- **Protocol/process-measure sensitivity.** `W1 s_asym` has active links
  `{0→1,0→2}`; unrestricted effective pairwise links add `1→2` in 2 hops
  (witness `['link12_on','prop12']`) while frozen effective geometry has no
  `1→2`. At `W1 s_shortcut`, effective hop distance `0→2=1` (`['prop02']`,
  cost 3) but effective cost distance `0→2=2` (`['prop01','prop12']`, cost 2).
- **Representation invariance.** Under site permutation `(1,0,2,4,3,5)`,
  supplied links, active links, effective hop/cost matrices and minimal
  influence hyperedges transform conjugately for every tested `W1` state and
  both schedule variants (exact boolean checks all true).

## Evidence and validation

- `data/results.json`: exact matrices, witnesses, intervention assignments,
  equivalence classes and recovery profiles.
- `verify_study.py`: independent reimplementation of local-event semantics,
  product BFS, multi-state Dijkstra influence searches, minimal influence sets
  and witness replay; PASS 989 checks, 0 errors.
- `test_b3.py`: 11 pytest contract tests passed.
- Literature/prior-art record: `sources.md` (Pearl 2010 R-355 pp. 4–5, 29–30,
  36; Yamashita & Kameda 1996 Definitions 1–2, Lemma 3, Theorem 13; Krebs &
  Verbitsky 2015 arXiv:1407.3175v2 §1/Theorem 3.2; Knuth & Bahreyni 2014
  arXiv:1209.0881v3 §II/§IV.1; Rideout & Wallden 2009 arXiv:0810.1768v3
  §II.1–II.2). No priority claim.

## Scope limits

All claims are exact only for the seven finite deterministic binary local-event
worlds and declared protocols. Observational equivalence is exact all-finite-
words equivalence only for the declared read/action interface; recovery failure
is relative to the declared candidate class, and success on a two-world class
does not imply global identifiability. Supplied potential is schema metadata;
the non-recoverability examples withhold that metadata. No stochastic,
asymptotic, infinite-site, physical, quantum, gravitational, curvature or
agency claim is made.
