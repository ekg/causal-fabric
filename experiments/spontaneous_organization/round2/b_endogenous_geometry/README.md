# Round 2 Program B3 — Supplied, Realized, Effective, and Observer-Recoverable Geometry

Exact finite local-event study separating four geometry layers and measuring
counterexamples where they diverge. Governed by `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, and the
Round-2 orientation/operator directive in
`notes/spontaneous_organization/round2/`.

No global clock, foliation, lattice, metric, dimension, external embedding or
physical/quantum/gravity claim is used. All state spaces are finite, site
alphabets binary, event costs positive integers, and all computations exact
rational/integer BFS or Dijkstra.

## Files

- `b3_core.py` — local-event semantics; measurable definitions of the four
  layers; exact product-BFS observer equivalence; interventionist effective
  influence; site-relabeling.
- `b3_worlds.py` — seven suite worlds `W1`–`W5` (including direct/relay and
  dead-link/no-link pairs).
- `run_study.py` — computes all state-layer reports, observer protocols,
  recovery profiles, and counterexamples `CE1`–`CE9`; writes
  `data/results.json`.
- `verify_study.py` — independent re-implementation of event semantics,
  product BFS, influence-set search, minimal influence sets, and witness
  replay; recomputes all state reports and counterexamples.
- `test_b3.py` — 11 pytest contract tests.
- `sources.md` — primary-source literature evidence and relation to this suite.
- `data/results.json` — exact machine-readable results.
- Note with orientation/findings:
  `notes/spontaneous_organization/round2/B3_supplied_realized_effective_observer_geometry.md`.

## Formal layers (measurable definitions)

A world is a finite site set, finite site alphabets, initial state, and named
local events `e=(reads R_e, write w_e, partial rule φ_e, integer cost c_e)`;
applying an enabled event writes exactly one site. Histories are finite action
words; costs are declared integers, not a clock.

1. **Supplied potential geometry** `G_sup(W)` = state-independent declared
   directed link set over signal (entity) sites. A link may have a declared
   topology-register site. If no explicit link declaration is supplied,
   `G_sup` is the read→write support projection of raw events onto signal
   sites. `G_sup` may contain links that are never active or never activatable.
   Measured by the link set and directed hop distances in that set.

2. **Realized active geometry** `G_act(W,s)` = `{(u,v) in G_sup :
   register(u,v) is nonzero}` (or all `G_sup` when no register is declared).
   Measured by active edge set, active reachability and active hop distances.

3. **Effective causal geometry** `G_eff(W,s;A)` for a declared schedule
   alphabet `A` of raw events: for nonempty `J ⊆ signal_sites \ {v}`, `J` is
   an *influence set for target v at s* iff there exist two states agreeing
   outside `J` (registers and other sites fixed at `s`) and a finite common
   word `w ∈ A*` executable from both such that final `v`-values differ.
   Inclusion-minimal influence sets with minimal event count (`d_eff_hops`)
   and minimal declared event cost (`d_eff_cost`) form the effective causal
   hypergeometry. Singleton minimal sets give the pairwise influence graph.
   This is the local-event analogue of Pearl's surgical intervention
   (`do` / submodel `M_x`) semantics (see `sources.md`).

4. **Observer-recoverable geometry** relative to a protocol
   `P=(R_obs, A_obs, optional depth cap)`: the trace of a state/action word is
   `[initial read projection, projection after each successful action, terminal
   ('disabled', action) marker retaining prior observations]`. Protocol macro
   actions are expanded to local events; observation is recorded after the
   macro completes. Two candidates are `P`-equivalent iff all finite words in
   `A_obs` yield identical traces; exact finite product BFS decides this and
   yields a minimal distinguishing word/depth. A feature `f` is
   `P`-recoverable at a candidate in class `C` iff `f` is constant on its
   `P`-equivalence class in `C`.

Interventions are surgical assignments to declared signal sites (register and
other sites held at `s`) and are not counted as schedule events. The schedule
protocol may be unrestricted (all raw events, including link installation) or
**frozen** (events writing topology registers excluded). Both are reported.

## Worlds

- `W1_register_shortcut`: 3 signals, 3 topology registers; supplied three
  links `0→1,1→2,0→2`; `prop02` costs 3 while chain events cost 1.
- `W2_gated_link`: supplied link `0→1` whose propagation also requires a
  nonrenewable gate site; four states open/blocked/inactive/dead.
- `W3_joint_mechanism`: active registers for `0→2,1→2`, one `merge` event
  computing `signal2 := signal0 AND signal1`.
- `W4_direct` / `W4_relay`: type-identical sites; direct pulse realizes `0→2`
  in 2 events (protocol) while relay pulses through a hidden buffer in 3
  events; observer protocols `{pulse,reset1,toggle}` on read sites `{0,2}`.
- `W5_dead_link` / `W5_no_link`: same sites/initial state; dead world declares
  a supplied `0→1` link whose gate can never become 1; no-link world declares
  none.

## Exact key results

See `data/results.json` for every matrix, witness, intervention assignment,
recovery profile and counterexample. Key facts:

- Supplied vs realized: `W1` `G_sup` has 3 links and supplied hop `0→2=1` in
  every state; `s_empty` has 0 active links, `s_chain` has 2 and active hop
  `0→2=2`.
- Realized vs effective: `W2` `s_open` and `s_blocked` both have active link
  `{0→1}`, but `d_eff_hops(0,1)=1` vs `∞` (gate 1 vs 0). `s_inactive` has no
  active link yet unrestricted `d_eff_hops(0,1)=2` (witness
  `['link_on','prop']`), frozen effective `∞`. `s_blocked` vs `s_dead` have
  different active link sets yet identical empty effective pairwise geometry.
- Effective hypergraph: `W3` active pairwise links are `{0→2,1→2}` but the
  pairwise effective graph is empty; the unique minimal influence set for
  site 2 is `{0,1}` (1 hop, cost 1, witness `['merge']`).
- Effective vs observer: `W4` direct/relay have identical traces on read
  sites `{0,2}` under `{pulse,reset1,toggle}` for all finite words (exact
  relation size 4) while internal `d_eff(0,2)=1` vs `2`, supplied links
  `{0→2}` vs `{0→1,1→2}`, and pulse realization costs 2 vs 3. Reading hidden
  site 1 separates them at `['pulse']`, minimal depth 1.
- Supplied vs observer: `W5` dead/no-link worlds have identical traces for all
  finite words even reading all four sites with all four action labels
  attemptable (relation size 2), while `G_sup` differs. Supplied potential is
  not recoverable from behavior alone.
- Observer boundaries: on `W2` with read site 1, restricted actions
  `{pulse0,clear0,prop,consume}` make `s_inactive` and `s_blocked` equivalent
  (relation size 4); adding `link_on` separates them only at minimal depth 2
  (`['link_on','prop']`; depth-1 traces equal). Attempting `prop` distinguishes
  `s_open` from `s_blocked` at depth 1 via the disabled marker although the
  observed value stays 0 in both. Reading register site 2 with no actions
  separates `s_blocked` from `s_dead` at depth 0 even though their effective
  pairwise geometry is equal (both empty).
- Schedule process measure: on `W1` `s_asym`, unrestricted schedules give
  pairwise effective link `1→2` in 2 hops via `['link12_on','prop12']` while
  frozen schedules give no `1→2` effective access. On `W1` `s_shortcut`,
  effective hop distance `0→2=1` (witness `['prop02']`, cost 3) but effective
  cost distance `0→2=2` (witness `['prop01','prop12']`, cost 2).
- Representation invariance: under permutation `(1,0,2,4,3,5)` of `W1`,
  supplied links, active links, effective hop/cost matrices and minimal
  influence hyperedges all transform conjugately for every tested state and
  both schedule variants.

## Commands

```bash
cd experiments/spontaneous_organization/round2/b_endogenous_geometry
python3 run_study.py       # writes data/results.json
python3 verify_study.py    # independent verification: PASS 989 checks, 0 errors
python3 -m pytest -q test_b3.py   # 11 passed
```

## Scope and boundaries

- Finite deterministic binary local-event worlds only; no stochastic,
  continuous, unbounded-history or infinite-site claims.
- Effective geometry is relative to a declared schedule alphabet and process
  measure; unrestricted vs frozen schedules can differ, and hop vs cost
  distances can differ.
- Observer-recoverable geometry is relative to the declared read sites, action
  alphabet, depth cap, trace convention, and candidate family. Failure to
  recover a feature is a non-identifiability witness on that declared family,
  not a universal impossibility claim; success on a two-world candidate class
  does not establish global identifiability.
- `W4` observer-equivalence relation size 4 is an exact closed product
  relation for all finite words under the declared macro-action trace
  convention; it is not the same numerical relation as any other model.
- Supplied potential is declared schema metadata; operational
  non-recoverability is tested without giving the observer that metadata.
- No physical, quantum, gravitational, agency, selection or curvature claim is
  made.
