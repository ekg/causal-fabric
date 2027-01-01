# B4 — Rootless geometry-maintenance prototype (Round 2, Program B)

Artifacts: `experiments/spontaneous_organization/round2/b_endogenous_geometry/`
(`b4_core.py`, `b4_study.py`, `b4_verify.py`, `test_b4.py`,
`b4_results.json`). Governing guidance: `DIRECTION.md`; agenda:
`AUTONOMOUS_ORGANIZATION_AGENDA.md`; manuscript:
`manuscript_necessary_fabric.md`; orientation/directive:
`notes/spontaneous_organization/round2/{orientation.md,OPERATOR_DIRECTIVE.md}`
and `notes/spontaneous_organization/round3/orientation.md`.

## Orientation record (required by `AGENTS.md`)

Read in full before this work: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
Round-2 orientation and operator directive, and Round-3 orientation.

1. **Conceptual question.** Under what conditions can an organization maintain
   and develop the causal fabric necessary for its own continued existence?
   B4 addresses the Round-2 Program-B and Round-3 unfinished-lane question:
   when active pathways are formed, renewed and decayed by uniform local
   events, how do they alter propagation, what does pathway geometry cost, and
   how do geometric (ring/grid) and low-diameter (star/complete) fabrics
   compare under matched site/event budgets? `DIRECTION.md` asks for
   operational distinctions, no supplied primitive topology beyond an explicit
   specialization, separation of supplied/realized/effective geometry, and
   explicit boundaries rather than physical or governance claims.
2. **Alternatives, competing formulations, assumptions.** Apparent persistence
   could be explained by supplied potential connectivity, zero-cost links, an
   externally selected schedule, an initial seed, static lifetime registers,
   or finite recurrence mistaken for maintenance. B4 declares: finite
   deterministic local-event worlds on four explicit potential graphs
   (`ring6`, `grid2x3` geometric; `star6`, `complete6` low-diameter); binary
   site activity; per-potential-edge pathway lifetime `l_e in {0,1,2}`; all
   events cost exactly 1 and write exactly one site; all-zero initial state;
   homogeneous `seed_i` as declared external first distinction; endogenous
   maintenance uses only `form`, `renew`, `conduct`. No global clock, metric,
   lattice, dimension, distribution, fair scheduler, or physical/quantum/
   gravity/agency/selection claim is made. Star center/leaf are topological
   automorphism orbits, not rule privileges. Schedules are existential finite
   histories, not a typical or optimal policy claim.
3. **What counts as advance, boundary, failure.** Advance: exact matched-budget
   comparison of endogenous active-pathway architectures, explicit propagation
   alteration witnesses, and matched intact/prevented/removed controls with
   exact state/action accounting. Boundary: topology does not change minimal
   formation/renewal event counts or one-site-write throughput; it changes which
   pathway architectures are affordable and hence latency/redundancy tradeoffs.
   Failure would be a hidden privileged root/site, zero-cost or supplied active
   links, uncharged actions, static/noisy scalar proxy, or mistaking counts of
   tests/checks for progress.
4. **Avoiding count/checklist progress.** Verification is reproducibility
   scaffolding. The explanatory target is the mechanism: active pathways are
   written, must be renewed before they decay to zero, and alter propagation;
   the matched-budget frontier and negative controls delimit what geometry does
   and does not buy. No Lean, theorem-count, or audit-chain claim is made.
5. **Unresolved and redirection.** Stochastic/typical selection over enabled
   events, quasi-stationary lifetimes, larger-n scaling, observer-recoverable
   endogenous geometry, infinite-state/asymptotic horizons, and class-level
   self-necessitation are open here. Complete6's full labeled state space was
   not exhaustively enumerated (see Scope); budget-limited architecture
   enumeration and witness replay are exact. The finite result redirects
   toward stochastic maintenance laws and scaling, not larger finite tables.

## Model (exact local-event semantics)

`sites/edges`: declared potential graph `G=(V,E)`, `n=6`, edges lexicographic.
State `(a_0,...,a_5, l_{e_0},...,l_{e_{E-1}})`, `a_i in {0,1}`,
`l_e in {0,1,2}`. One-site-write events, each cost 1:

| event | enabled when | write |
|---|---|---|
| `seed_i` | all sites inactive (first distinction only) | `a_i := 1` |
| `form_e`, `e={u,v}` | `l_e=0` and exactly one endpoint active | `l_e := 1` |
| `renew_e` | `0<l_e<2` and both endpoints active | `l_e := 2` |
| `decay_edge_e` | `l_e>0` | `l_e := l_e-1` |
| `decay_node_i` | `a_i=1` | `a_i := 0` |
| `conduct_e_to_v` | `e={u,v}`, `a_u=1`, `a_v=0`, `l_e>0` | `a_v := 1` |

Rootless declaration: no event kind, guard, or predicate names a root, index
order, target shape or preferred site; `seed_i` is one uniform family over
sites; the all-zero state is fixed by every graph automorphism. All events read
only declared local sites/registers and change at most the declared write site
(checked during every replay and in tests).

Predicates: `closed_collective` = at least two active sites, every active
pathway has both endpoints active (no boundary/orphan pathway), and active
sites are connected by active pathways. `renewed_collective` =
`closed_collective` with every active pathway lifetime 2. Propagation distance
from active `src` to `dst` is the exact minimum number of `conduct` events
along realized active pathways (graph distance in the active-pathway graph),
`None` if unreachable/inactive; it is not a global time.

Declared topology specializations (`b4_results.json` `topologies`):

| topology | class | E | degree seq | diam | bridges | auts | vertex orbits |
|---|---|---:|---|---:|---:|---:|---|
| `ring6` | geometric | 6 | 2,2,2,2,2,2 | 3 | 0 | 12 | `[0..5]` |
| `grid2x3` | geometric | 7 | 3,3,2,2,2,2 | 3 | 0 | 4 | `[0,2,3,5]`, `[1,4]` |
| `star6` | low-diameter | 5 | 5,1,1,1,1,1 | 2 | 5 | 120 | `[0]`, `[1..5]` |
| `complete6` | low-diameter | 15 | 5,5,5,5,5,5 | 1 | 0 | 720 | `[0..5]` |

These are declared finite potential graphs; "geometric" here means bounded
degree/larger potential diameter, not physical dimension or curvature.

## Exact state/action accounting

For any connected spanning active pathway set `F` (`|V|=n`), the exact minimal
constructive history costs are `n+|F|` (closed, lifetimes 1) and `n+2|F|`
(renewed). For a clean closed state with active set `A`, active edges `F` and
`R={e in F: l_e=2}`, the exact distance from all-zero is `|A|+|F|+R`. The
construction orders vertices from one seed; before activating each new vertex,
all `F`-edges from it to the active set are formed (exactly one active endpoint),
then it is activated by one conduct; finally renewed edges are renewed.

Exact calibration by exhaustive constructive BFS on `n=4`:

| topology | full labeled states | reachable constructive states | min closed | min renewed | full-support closed | full-support renewed | clean-state formula checks | mismatches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ring4` | 1,296 | 161 | 3 | 4 | 7 | 10 | 72 | 0 |
| `star4` | 432 | 71 | 3 | 4 | 7 | 10 | 26 | 0 |
| `complete4` | 11,664 | 1,489 | 3 | 4 | 7 | 10 | 716 | 0 |

Thus minimum closed collective = 3 events (seed, form, conduct); renewed = 4
(one more renew); full-support closed = `2n-1=11`; full-support renewed =
`3n-2=16`, for every topology with an edge. All `n=6` witness histories replay
with exact counts `seed=1`, `conduct=n-1=5`, `form=|F|`, `renew=|F|`, zero
damage events; every action changes at most its write site and
`sum(counts)=events=total_accounted`. Full-potential costs (all potential edges
active) are `n+|E|` closed / `n+2|E|` renewed: ring `12/18`, grid `13/20`, star
`11/16`, complete `21/36`. Complete6 full labeled state space is
`2^6*3^15=918,330,624`; its budget results below enumerate all connected
spanning edge subsets (`2^15` subsets; exact) rather than all lifetime-labeled
states.

## Matched-budget comparison (ring/grid vs star/complete)

`b4_results.json` enumerates every connected spanning subgraph `F` of each
potential graph and groups by exact renewed build cost `n+2|F|` and closed
build cost `n+|F|`. Matched budgets below fix `n=6` and total local-event budget
`B`; all event costs are 1.

### Renewed full-support architectures (all 6 sites active, all pathways lifetime 2)

| B | topology | architectures | max edges | min/max diam | min pair sum (/15) | bridge-free archs | diam<=2 & bridge-free |
|---:|---|---:|---:|---|---:|---:|---:|
| 16 | `ring6` | 6 (spanning paths) | 5 | 5/5 | 35 | 0 | 0 |
| 16 | `grid2x3` | 15 (spanning trees) | 5 | 3/5 | 29 | 0 | 0 |
| 16 | `star6` | 1 (unique star) | 5 | 2/2 | 25 | 0 | 0 |
| 16 | `complete6` | 1,296 (all labeled trees) | 5 | 2/5 | 25 | 0 | 0 |
| 20 | `ring6` | 7 (6 paths + full cycle) | 6 | 3/5 | 27 | 1 | 0 |
| 20 | `grid2x3` | 23 | 7 | 3/5 | 25 | 2 | 0 |
| 20 | `star6` | 1 | 5 | 2/2 | 25 | 0 | 0 |
| 20 | `complete6` | 10,656 | 7 | 2/5 | 23 | 960 | 180 |

At matched `B=16` (the exact minimum cost to renew a full-support spanning tree
in every topology), star and complete can realize diameter-2 trees, grid has
minimum diameter 3, and ring is forced to a diameter-5 path; no topology has a
bridge-free renewed architecture at that budget. At matched `B=20`, ring/grid
can afford bridge-free cycles (full ring; full 2x3 grid or its 6-cycle
perimeter) but all their architectures have diameter 3 or more; star remains a
diameter-2 tree in which every edge is a bridge; complete6 simultaneously
realizes diameter `<=2` and bridge-free in 180 architectures (first witness
edges `[[0,1],[0,2],[0,3],[1,4],[2,4],[3,5],[4,5]]`, 7 edges, diameter 2,
pair sum 23/15, cost 20). Complete6's full potential is not included at `B=20`
(it costs 36 renewed); ring/grid/star full potentials are included exactly at
20/20/16 respectively (bridge-free counts 1/2/0, diameters 3/3/2).

Unrenewed `closed_collective` at `B=20` has the analogous frontier: ring 7
architectures (1 bridge-free, min diameter 3), grid 23 (2 bridge-free, min
diameter 3), star 1 (0 bridge-free, diameter 2), complete 26,703 (11,967
bridge-free, min diameter 2, max 14 of its 15 edges). Thus complete6 can buy
low diameter or redundancy or both at B=20 only by selecting sparse
architectures; full potential activation is much more expensive.

Witnesses: per seed orbit, a BFS spanning tree builds in 11 growth events and
16 renewed events to a renewed collective in every topology; ring has one orbit
(tree diameter 5), grid two orbits (both BFS tree diameter 4; the matched-B16
min-diameter validator finds a diameter-3 tree witness
`[[0,1],[1,2],[1,4],[3,4],[4,5]]`), star center/leaf orbits both yield the
unique diameter-2 star tree, complete one orbit yields a diameter-2 tree. Full
potential histories replay to renewed collectives at costs 18/20/16/36. All
action counts and states are in `b4_results.json`.

### Propagation alteration

For every topology and every potential edge, the same two active endpoints with
pathway lifetime 1 versus 0 show: `conduct` enabled with pathway and disabled
without; propagation distance `1` with pathway and `None` without; one
`decay_edge` (`1->0`) disables propagation and gives distance `None`. On an
interior pair with both endpoints active, lifetime 1 can be renewed to 2; after
one decrement a renewed pathway is still active (`closed_collective` true)
while an unrenewed pathway loses its pathway (`closed_collective` false). Thus
active pathway state, not potential adjacency alone, alters propagation and
must be maintained before lifetime reaches 0.

## Matched intact / prevented / removed controls

All controls use the same local rules and declared budget `B=20` where
applicable; external ablations are one declared register assignment and are
explicitly **not** counted as rule events (an endogenous two-step
`decay_edge, decay_edge` route adds 2 rule events).

- **Prevented first distinction (no seed).** At the all-zero state with every
  non-seed event enabled, exactly 0 actions are enabled for every topology;
  within any budget only the all-zero state is reachable, with 0 closed and 0
  renewed collectives. Without the homogeneous first distinction, rootless
  dynamics cannot start.
- **Prevented pathway formation/renewal.** With `seed, conduct, decay_node,
  decay_edge` allowed (no `form`/`renew`), the exact reachable set at `B=20` is
  all-zero plus the 6 single-active states (7 states), maximum active sites 1,
  0 closed and 0 renewed states. Conduct cannot alter propagation without an
  active pathway.
- **Removed pathway (external ablation to lifetime 0) over all renewed
  full-support architectures with cost <=20.** Exact aggregate cases:

| topology | archs | edge cases | bridge cases (closed false) | nonbridge cases (closed true) | decrement 2->1 repairable by one renew | constructive exact restore | all-actions exact restore cost 4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ring6` | 7 | 36 | 30 | 6 | 36/36 | 0 | 36/36 |
| `grid2x3` | 23 | 124 | 87 | 37 | 124/124 | 0 | 124/124 |
| `star6` | 1 | 5 | 5 | 0 | 5/5 | 0 | 5/5 |
| `complete6` | 10,656 | 68,340 | 22,440 | 45,900 | 68,340/68,340 | 0 | 68,340/68,340 |

  Constructive exact restoration is impossible for every case: both endpoints
  remain active and `l_e=0`, so `form` (needs exactly one active endpoint),
  `renew` (needs `0<l<2`) and `decay_edge` (needs `l>0`) cannot write the
  removed register; no constructive event writes it. With decay allowed as
  repair, exact restoration costs exactly **4** one-site-write events for every
  case: `decay_node u`, `form e`, `conduct v->u`, `renew e` (witness replayed
  68,340 times for complete6). The matching lower bound is two edge-register
  writes (`form 0->1`, `renew 1->2`) plus one site write to deactivate an
  endpoint plus one site write to reactivate it. A single `decay_edge` 2->1 is
  instead repairable exactly by one `renew` in every case.
- **Minimum pair witness.** `seed_0, form_01, conduct_0_to_1, renew_01` builds a
  renewed 2-site collective in 4 events; external removal of edge `01` makes it
  not closed and propagation distance `None` (was 1); constructive edge-write
  actions after removal = 0; all-actions repair
  `decay_node_0, form_01, conduct_1_to_0, renew_01` restores the exact state in
  4 events. This is the smallest intact/removed match and locates the boundary
  of constructive maintenance: renewal must happen proactively.

## Rootlessness and symmetry checks

For every topology: event schema closure under all automorphisms checked for
every action (`ring6` 12 auts/504 checks; `grid2x3` 4/188; `star6` 120/4,440;
`complete6` 720/62,640); transition equivariance checked on 8–11 declared
sample states per topology (`696`, `292`, `3,960`, `62,640` checks); predicate
invariance checked on the same samples (`240`, `88`, `1,920`, `14,400` checks);
one-site-write locality checked on 33–87 enabled events over those samples. All
checks passed with 0 mismatches. Sample states include all-zero, all single-site
states, seed-orbit witness finals, full-potential finals and matched-budget
witness finals. The all-zero state is automorphism-fixed; no rule or predicate
names a site. Exhaustive predicate/formula checks are on `n=4` BFS reachable
states; `n=6` symmetry checks are structural plus declared samples, not all
state-space samples.

## Verification and files

Commands run from
`experiments/spontaneous_organization/round2/b_endogenous_geometry/`:

```bash
python3 b4_study.py        # writes b4_results.json (exact finite study)
python3 b4_verify.py       # PASS 654 independent checks, 0 errors
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_b4.py
# 12 passed
```

`b4_verify.py` is a separate re-implementation (no import of `b4_core`) of edge
constructors, event semantics, predicates, connected-subgraph enumeration,
bridge/diameter/pair-sum metrics, n=4 constructive BFS and witness replay; it
recomputes all reported budget counts/statistics and controls and compares to
`b4_results.json`. Counts are reproducibility scaffolding, not progress claims.

Files: `b4_core.py` (semantics, symmetries, enumeration, histories, controls),
`b4_study.py` (study driver), `b4_verify.py` (independent verifier),
`test_b4.py` (12 pytest contract tests), `b4_results.json` (exact machine
results including every witness history). No other repository file was
changed by this B4 work.

## External literature and prior-art evidence

Search terms used included adaptive network link formation/deletion/maintenance,
temporal/active networks, and geometry/diameter/robustness. Search snippets were
leads only; the following primary text was fetched and read in the portions
stated. No priority or novelty claim is made; these sources motivate
qualification and model design, not transfer of theorems.

1. **Massimo A. Achterberg, Johan L. A. Dubbeldam, Cornelis J. Stam, Piet Van
   Mieghem (2020), “Classification of link-breaking and link-creation updating
   rules in susceptible-infected-susceptible epidemics on adaptive networks,”
   *Physical Review E* 101, 052302.** DOI `10.1103/PhysRevE.101.052302`.
   Primary final-published PDF read:
   `https://repository.tudelft.nl/file/File_d91dd380-3105-435a-9e1a-9d8a44c2db07`
   (20 pp.). Locators: §II.A p. 052302-2 Eq. (2) (`d E[a_ij]/dt` with
   link-breaking rate `zeta` and link-creation rate `xi` depending on endpoint
   states); p. 052302-2 “only links in the initial network can be broken and
   recreated, whereas links in the complement of the initial graph are never
   created”; Table I/§II.B six updating rules and 36 G-ASIS instances
   (pp. 052302-2–3); Theorems III.1 (lower bound, p. 052302-3) and III.3
   (implicit threshold, p. 052302-4). Relation: primary precedent for
   state-dependent creation and breaking of active links altering propagation
   on a declared initial network. B4 differs by being deterministic finite
   one-site-write local-event semantics with pathway lifetimes and exact event
   costs, not Poisson mean-field SIS thresholds; no epidemic or stochastic
   limit is imported.
2. **Thilo Gross, Carlos J. D. D'Lima, Bernd Blasius (2006), “Epidemic
   Dynamics on an Adaptive Network,” *Physical Review Letters* 96, 208701.**
   DOI `10.1103/PhysRevLett.96.208701`; arXiv:`q-bio/0512037`.
   Abstract read at `https://arxiv.org/abs/q-bio/0512037`: adaptive rewiring of
   susceptibles away from infected alters emerging network structure
   (assortativity, sub-compartments) and yields oscillations, hysteresis and
   first-order transitions; interplay between dynamics and topology. Relation:
   precedent that active topology feedback can qualitatively affect persistence;
   B4 is deterministic/local-event and makes no epidemic/selection claim.
3. **Petter Holme, Jari Saramäki (2012), “Temporal Networks,” *Physics
   Reports* 519, 97–125.** DOI `10.1016/j.physrep.2012.03.001`;
   arXiv:`1108.1780v2`. Abstract and §I Introduction read at
   `https://arxiv.org/html/1108.1780v2`: edges are not continuously active;
   temporal structure of edge activations can affect system dynamics; “moving
   the information of when things happen from the dynamical system on the
   network, to the network itself”; temporal ordering breaks transitivity and
   changes reachability (Fig. 1 discussion). Relation: motivates treating
   pathway-lifetime registers and propagation along currently active pathways
   as primary, rather than a static supplied adjacency; B4 has no primitive
   clock and uses local event costs, not a temporal-network formalism.
4. **Internal prior art.** B2 note §7 (“Endogenous links”) explicitly left
   open that all B2 prototypes use supplied adjacency and that a successor
   should make links cost events and decay. B3 note/README separate supplied
   potential, realized active, effective causal and observer-recoverable
   geometry on seven finite worlds; B4 extends the realized-active layer to
   rootless endogenous formation/renewal/decay under matched budgets, but does
   not claim B3's effective/observer layers or any necessary geometry theorem.
   D1 (`notes/spontaneous_organization/round2/D1_ablation_experiments.md`)
   supplies the internal rootless `S_4` generated-pathway ablation lineage; B4
   uses declared ring/grid/star/complete potential topologies and exact matched
   budget architecture enumeration instead of D1's complete opportunity graph.
   Round-3 orientation lists B4 as an unfinished adaptive-geometry prototype;
   this note completes one finite B4 prototype only.

## Scope, boundary, residual risks

- Finite deterministic binary local-event worlds, n=6 except n=4 calibration;
  no stochastic process, typicality, fair-schedule analysis, asymptotic or
  infinite-site result, or QSD/lifetime claim.
- Topology is a declared potential adjacency specialization; no claim that
  "ring/grid" is physical space or that diameter is dimension. Potential edges
  are supplied opportunities; only active pathway registers are endogenously
  formed/renewed/decayed. The supplied potential adjacency is not free active
  connectivity: its geometry constrains achievable active architectures.
- `complete6` full labeled state space was not enumerated; all edge-subset
  architecture statistics are exact (`2^15` enumeration), all witnesses are
  replayed locally, and the constructive distance formula is exhaustively
  verified only on `n=4` calibration worlds plus construction/lower-bound
  arguments. Complete6 full state/action reachability counts are not claimed.
- Schedule semantics are existential histories; no claim that uniform enabled-
  event selection or any policy attains the reported frontier. The frontier is
  an exact reachability/cost characterization.
- Rootlessness checks are structural for all automorphisms plus transition and
  predicate checks on declared sample states; they are not an exhaustive
  invariant check of every lifetime-labeled state for `n=6`.
- All physical, quantum, gravitational, curvature, dimension, agency,
  evolutionary-selection, and class-level self-necessitation claims remain
  unclaimed. The prototype is a controlled boundary/mechanism result, not a
  demonstration of autonomous cumulative organization.
