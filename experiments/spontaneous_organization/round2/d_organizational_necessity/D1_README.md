# D1 — Operational ablations on rootless self-maintaining worlds

Round 2, Program D (D1). Additive artifacts only; no other files edited.
Governing vision: [`DIRECTION.md`](../../../../DIRECTION.md). Orientation:
[`D1_ORIENTATION.md`](D1_ORIENTATION.md). Primary-source record:
[`D1_LITERATURE.md`](D1_LITERATURE.md). Exact results:
[`data/d1_results.json`](data/d1_results.json).

## Question and scope

In a finite **rootless self-maintaining world** with generated structures,
which generated structures, when removed, destroy maintenance or extension?
How does that *active necessity* differ from (i) incidental correlations and
(ii) properties encoded in the success predicate? This directory implements
exact operational ablation experiments with matched controls and an exact
finite state-space analysis.

Rootless here means: no rule, event, or relabeling-invariant predicate names a
root site, index order, or target shape; all event families are single `S_4`
orbits; the all-zero initial state is `S_4`-fixed; all edge registers start at
zero so generated connectivity `E(s) = {ij : lifetime_ij > 0}` is separated
from the supplied complete pair interaction opportunity. The two-sort
representation (activity bits + pair lifetime registers), complete all-pairs
interaction opportunity, and a symmetric unguarded `nucleate_i` channel
(declared external first distinction, disabled in maintenance/extension/
ablation) are explicit specializations. No global clock, metric, spatial
lattice, probability distribution, fair-schedule, asymptotic, physical,
quantum or gravity claim is made.

## Model (`d1_world.py`)

Four interchangeable sites `0..3` have activity `a_i ∈ {0,1}`; every unordered
pair has a lifetime register `l_ij ∈ {0,1,2}` (`L=2`). All events are local,
one-site writes and `S_4`-equivariant:

| event | enabled when | write |
|---|---|---|
| `grow_ij` | `l_ij=0` and exactly one endpoint active | `l_ij := 1` (boundary pathway) |
| `conduct_i_to_j` | `a_i=1, a_j=0, l_ij>0` | `a_j := 1` |
| `renew_ij` | both endpoints active and `0<l_ij<L` | `l_ij := L` |
| `decay_node_i` | `a_i=1` | `a_i := 0` |
| `decay_edge_ij` | `l_ij>0` | `l_ij := l_ij-1` |
| `nucleate_i` | `a_i=0` | `a_i := 1` (declared external seed channel) |

Generated connectivity is `E(s) = {ij : l_ij > 0}`. Supplied potential pairs
and generated active edges are always reported separately.

### Predicates and operational definitions

- `collective`: at least two active sites connected by active interior
  pathways (both endpoints active).
- `closed_collective` (primary weak, `S_4`-invariant success predicate):
  collective with no active boundary pathway (one active endpoint) and no
  orphan pathway (zero active endpoints).
- `cycle_core`: a `closed_collective` in which every active site has interior
  degree at least 2.
- **Constructive repair** uses only `grow`, `conduct`, `renew` (no decay, no
  nucleation). **Self-maintaining same support** (`sm_same_support`) means
  closed and every single-site decay (active node decay or positive edge
  decrement) can constructively reach a closed collective with the same active
  set. **Self-maintaining any goal** (`sm_any_goal`) uses any closed goal,
  possibly larger. Decay-allowed repair is reported separately.
- **Ablation** is an external one-site write: set a generated interior
  pathway register to 0, decrement its lifetime `2→1`, or set a role site to 0.
  `closed_original_mask_dist` is the minimum constructive events to a closed
  collective with the intact active-site set; `closed_any_dist` allows any
  closed collective (possibly larger); extension means reaching a closed
  collective whose active set strictly contains the intact active set. Exact
  shortest witnesses are recorded in `data/d1_results.json`.

## Exact results

The full finite state space has **11,664 states** (`2^4 · 3^6`) and 38 actions.
All 11,664 are reachable from all-zero under the declared events including
symmetric nucleation; no constructive event is enabled at all-zero. The
minimum construction of a closed same-support self-maintaining state after one
symmetric nucleation is 3 constructive events (`grow_01`, `conduct_0_to_1`,
`renew_01` from the seed-0 state); larger organizations require more events.

| quantity | exact count |
|---|---:|
| `collective` states | 5,700 |
| `closed_collective` states | 716 |
| `cycle_core` states | 336 |
| self-maintaining same support (constructive) | 466 |
| self-maintaining any goal (constructive) | 508 |
| closed states self-maintaining with decay allowed as repair | 716 |

**Symmetry / rootlessness.** Adjacent transpositions generate `S_4`;
1,329,696 full state-action equivariance checks have 0 mismatches, all six
event families are single `S_4` orbits, all 24 permutations preserve the three
predicates on all 11,664 states (279,936 checks, 0 mismatches), and the four
single-nucleation states form one `S_4` orbit.

**Minimal organization.** Minimum active support is **2 sites**. There are
exactly 6 size-2 closed same-support self-maintaining states, each consisting
of one active pair plus its single generated interior pathway at lifetime
`L=2`; all are one `S_4` orbit. With `L=1` the pair is closed but fails
single-edge-decay self-maintenance, so the renewal event is the minimal
organizational maintenance work. Minimum construction from all-zero including
one nucleation is 4 events.

### 1. Active necessity (removal destroys maintenance)

- **Saturated bridge removal.** From the all-active 4-site path (`tree4`,
  3 interior pathways at `L=2`), removing bridge pathway `01` yields 0
  constructive actions enabled: `closed_original_mask_dist`,
  `closed_any_dist`, `cycle_core_any_dist` and exact restore are all `None`.
  No closed collective of any size is constructively reachable; extension is
  unavailable because the intact support is already saturated. This is the
  clean active-necessity witness.
- **Fixed-support necessity with extension rescue.** From the 3-site path
  (`path3`) or minimal pair (`pair`), removing the interior pathway destroys
  same-support maintenance (`None`), but a larger closed collective is
  reachable in 3 constructive events via a new site; `pair` removal also makes
  `cycle_core_any_dist = 6`. Removal therefore destroys maintenance at the
  current support but not extension capability.
- **Renewal necessity.** Decrementing a bridge pathway `2→1` in saturated
  `tree4` leaves the state immediately closed and exact restoration is one
  `renew`, but the state is no longer single-damage self-maintaining: a frozen
  lifetime-1 bridge disconnects on edge decay and cannot be repaired in the
  saturated support (`sm_same_support=False`).
- **Aggregate edge removal (2,094 active interior pathway ablations from the
  466 states):** 174 are bridges: **144 saturated** bridge removals destroy all
  closed reachability; **30 with a vacancy** destroy same-support maintenance
  but every one reaches a larger closed collective in 3 events. 1,920
  non-bridge removals leave the state immediately closed; 1,080 preserve
  same-support self-maintenance, while 840 lose it (768 saturated lose all
  constructive closed reachability; 72 with a vacancy retain any-goal
  self-maintenance through extension) because removal can expose lifetime-1
  bridge pathways.
- **Aggregate lifetime decrement `2→1` (1,134 ablations):** all remain
  immediately closed; 144 saturated bridge decrements and 30 vacancy bridge
  decrements destroy same-support self-maintenance (the latter retain
  any-goal self-maintenance through extension); all 960 non-bridge decrements
  preserve same-support self-maintenance.
- **Node/support removal.** All **1,808** single active-site ablations from the
  466 states restore the exact state in one `conduct` event and are
  recoverable; no individual role site is necessary. Removing the **entire
  active support** (466 ablations) leaves 0 constructive actions enabled and
  is unrecoverable (guarded total-loss boundary). The whole support set acts as
  a unit while individual sites are replaceable.

### 2. Incidental correlation

- **Redundant cycle edge.** From the all-active 4-cycle (`cycle4`, 4 pathways
  at `L=2`), removing edge `01` turns it into a path: `closed_immediate=True`,
  `sm_same_support=True`, exact state restore `None`; the edge is incidental
  for the weak predicate. Yet `cycle_core_any_dist=None` (predicate-encoded
  under the stronger predicate; see below).
- **Cycle presence correlates but is not necessary.** Among all 716 closed
  states, 432 self-maintaining states contain an interior cycle, 34 do not
  (path/tree states with renewed pathways), 96 cycle states are not
  self-maintaining and 154 are neither; `P(sm | cycle)=432/528`, `phi=0.588`
  (reachable scope `phi=0.508`). All 60 closed states with every active
  pathway renewed to `L=2` are self-maintaining (`P=1`), but 406
  self-maintaining states do not have all edges renewed; correlation is not
  necessity.
- **Redundant renewal.** Decrementing a non-bridge cycle edge `2→1` in
  saturated `cycle4` leaves immediate closed and same-support self-maintenance
  intact (exact restore still one `renew`); 960/960 non-bridge decrements
  preserve self-maintenance.
- **Individual sites.** Presence of an active site is correlated with the
  organized state, but all single-node ablations are exactly restorable in one
  event; no individual site is necessary.

### 3. Success-predicate-encoded properties

The same ablated state can look necessary or incidental depending on the
success predicate; `data/d1_results.json` records the full predicate ladder
for each witness.

- On `cycle4`, removing a cycle edge leaves `closed_collective` and
  same-support self-maintenance intact, but `cycle_core_any_dist=None`: the
  ablated path cannot become any cycle core because all four sites remain
  active and no constructive event can create an edge between active sites.
  The edge is necessary only relative to the stronger predicate requiring
  minimum interior degree 2.
- On `cycle3` (one vacancy), removing a cycle edge leaves closed
  self-maintenance intact; `cycle_core_same_size_dist=None` and
  `exact_intact_restore_dist=None`, but `cycle_core_any_dist=3`: a 4-cycle core
  is constructed by activating the fourth site (`grow_02`, `grow_13`,
  `conduct_0_to_3`). A fixed-size or exact-shape predicate manufactures
  necessity; an existential `cycle_core` predicate allows functional
  replacement at larger scale in 3 events.
- A named-structure predicate (`closed_collective ∧ ablated pair active`) has
  distance `None` for all edge ablations by construction, while the weak
  `closed_collective` predicate gives the classifications above. A named-site
  predicate (`closed_collective ∧ site0 active`) fails immediately after site-0
  ablation but is restored in 1 event.
- `exact_intact_restore_dist=None` for every edge ablation in the witnesses;
  exact-state success encodes every structure of the intact state and is the
  limiting case of predicate-encoded “necessity.”

### 4. Matched controls

All controls match `n`, active-site set where stated, supplied complete pair
opportunity, `L`, and one-site-write ablation cost; intact states are all
closed and same-support self-maintaining.

| control | intact A | ablated | A (same support) | closed_immediate | closed_any / cycle_any | sm_same | sm_any |
|---|---|---|---:|---|---|---|---|
| saturated bridge vs redundant edge | `tree4` / `cycle4` | edge `01` `2→0` | 4 | `False` / `True` | `None` / `0` | `False` / `True` | `False` / `True` |
| vacancy bridge vs redundant edge | `path3` / `cycle3` | edge `01` `2→0` | 3 | `False` / `True` | closed any `3` / `0`; cycle any `None` / `3` | `False` / `True` | `False` / `True` |
| renewal bridge vs redundant edge | `tree4` / `cycle4` | edge `01` `2→1` | 4 | `True` / `True` | cycle any `None` / `0` | `False` / `True` | `False` / `True` |
| intact no-ablation | all five witnesses | none | 2–4 | `True` | — | `True` | `True` |

Additional matched controls: single-node ablation (all 1,808 restore exact
state in 1), total-support loss (466 unrecoverable), predicate ladder on the
same ablated states (weak versus `cycle_core`/fixed-size/exact/named), and
all-actions decay-as-repair sensitivity (every 716 closed state becomes
self-maintaining when decay is allowed in repair; e.g. saturated `tree4` bridge
removal constructive `None` becomes all-actions `1` by decaying the isolated
node).

### 5. Extension boundary result

Every closed same-support self-maintaining state with at least one vacant site
(50 states) reaches a larger closed collective in **2** constructive events and
a larger self-maintaining closed collective in **3** events. Among all 348
single-site ablations (126 pathway removals, 78 lifetime decrements, 144 node
removals) from those vacancy states, **0** preserve maintenance while destroying
extension, whether extension is measured from the ablated support or beyond
the intact active set. In this world, extension-capability loss is not
independent of maintenance loss; removing the whole active support destroys
both. This is a boundary result redirecting the selective-extension-destruction
question to worlds with role thresholds or higher-order depth (D2/D3).

## Classification summary

| category | exact D1 witness | outcome |
|---|---|---|
| active necessity | saturated `tree4` bridge edge removal | no closed goal constructively reachable; 144/2,094 aggregate cases |
| fixed-support active necessity with extension rescue | `path3`/`pair` bridge edge removal | same-support `None`; larger closed in 3; 30/2,094 bridge cases |
| renewal active necessity | saturated `tree4` bridge lifetime `2→1` | immediate closed true, but single-damage self-maintenance lost; 144/1,134 decrement cases |
| incidental correlation | `cycle4` redundant edge removal; cycle presence across closed states | result closed+smmaint; correlated `phi≈0.588` but 34 acyclic sm states |
| success-predicate-encoded | `cycle4`/`cycle3` edge removal under `cycle_core`/fixed-size/exact/named predicates | weak closed maintenance preserved; cycle core lost at fixed size/exact, recovered at size 4 only for `cycle3` |
| individual site presence | all 1,808 single-node ablations | exact state restored in 1 event; no individual site necessary |

## Files and reproduction

| file | purpose |
|---|---|
| `d1_world.py` | exact finite world, predicates, actions, symmetry/relabeling, ablation operators |
| `d1_ablation.py` | exact state-space study; writes `data/d1_results.json`; `--check` verifies byte-identical recomputation |
| `test_d1_ablation.py` | 8 pytest exact contract/invariant tests |
| `D1_ORIENTATION.md` | required orientation record citing `DIRECTION.md` |
| `D1_LITERATURE.md` | primary sources read, exact locations and qualifications |
| `data/d1_results.json` | all exact counts, ladders, matched controls, symmetry checks, association table |

Commands (from repository root):

```bash
python3 experiments/spontaneous_organization/round2/d_organizational_necessity/d1_ablation.py
python3 experiments/spontaneous_organization/round2/d_organizational_necessity/d1_ablation.py --check
python3 -m pytest -q -p no:cacheprovider \
  experiments/spontaneous_organization/round2/d_organizational_necessity/test_d1_ablation.py
```

No other D1 file is written; D1 artifacts are prefixed `d1_`/`D1_` inside this
shared Program-D directory and do not modify sibling D2/D3/D4 artifacts.
