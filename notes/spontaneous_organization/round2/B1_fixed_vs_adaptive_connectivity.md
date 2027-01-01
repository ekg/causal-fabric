# B1 — Fixed vs adaptively maintained connectivity under matched cost

*Round 2 Program B, worker B1. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*Read in full before this work: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`, and
`notes/spontaneous_organization/round3/orientation.md`.*
*Artifacts: `experiments/spontaneous_organization/round2/b_endogenous_geometry/`
(`b1_*` files). This note is additive; no B2/B3 or other lane file was edited.*

**Status labels.** *External prior art:* primary text read with locator in
`b1_sources.md`. *Internal prior evidence:* results already recorded in this
repository. *Finite exact artifact:* exact computation for the declared finite
n=4 worlds; no asymptotic or priority claim. *Open:* unresolved.

**No physical claim.** Sites, link registers, graph distances, diameters and
round costs are declared finite local-event/combinatorial objects. No metric,
dimension, lattice, spacetime, manifold, Lorentzian, quantum or gravitational
interpretation is asserted; “distance” below is graph hop distance in a realized
active-link graph. No agency, evolutionary-selection or universe-resemblance
claim is made.

---

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? B1 asks a bounded matched-cost question inside that
   vision: when an organization's active connectivity is *fixed* versus
   *adaptively maintained* by local events, with the same memory, formation,
   maintenance and communication budgets and no privileged site, when do
   self-built pathways help or hurt accessibility, persistence, repair and
   lifetime?

2. **Alternative explanations, competing formulations, assumptions.**
   Apparent benefits of adaptive connectivity could be explained by (a) an
   unrestricted fixed topology that already has all potential links and can
   mimic every adaptive schedule; (b) a supplied privileged hub or root hidden
   in a “fixed” star/path; (c) extra memory or link slots; (d) free persistent
   links while the adaptive world pays formation/maintenance; (e) extra enabled
   events merely diluting damage under a particular selection law; or (f) a
   scalar (min cost, diameter, degree, lifetime) that hides a tradeoff. B1
   assumes: finite n=4 binary sites and six binary link registers; identical
   local-event alphabet and cost vector in every world; one-site writes
   everywhere; all links and sites start off/vacant; rootlessness operationally
   defined as vertex-transitivity of fixed allowed-link topologies and
   S4-equivariance/invariance of adaptive rules and initial state; no global
   clock, metric, lattice or supplied persistent structure. Damage and link
   breaks are single-site-write events; a “site-loss burst” is a word of such
   events, not a multi-write event.

3. **What counts as an advance, a boundary result, or a failure.** Advance:
   exact matched-cost comparisons across accessibility, bounded-repair
   viability, repair cost, maintenance/communication round cost and exact
   lifetime; an exact condition for when self-built pathways help or hurt; and
   exact counterexamples delimiting rootlessness and predicate dependence.
   Boundary: `A` and full fixed potentiality `F_K4_common` are event-isomorphic,
   including under active-link cap 3 (`F_K4_common_cap3` reaches `O_common` at
   16 = `A_cap3`); no rootless fixed allowed topology with ≤3 allowed pairs
   reaches `O_common`; minimal adaptive star hurts worst-case site-loss repair
   even as it saves formation/average repair. Failure would be claiming a
   general adaptive advantage without matched budgets or rootlessness,
   confusing a supplied
   privileged star with self-assembly, treating a scalar as geometry, or
   presenting finite n=4 values as asymptotic/physical laws.

4. **Avoiding count/checklist progress.** The 693 independent verifier checks, 12
   value-integrity probes and 12 pytest tests are reproducibility scaffolding,
   not explanatory progress. The substantive content is the exact identity
   `|E|+S(G)=12` and its maintenance/communication crossover, the
   allowed-vs-active link boundary (`F_K4_common_cap3` matches `A_cap3` at 16;
   rootless fixed allowed budgets ≤3 fail), the exact repair/viability
   tradeoffs, the event-isomorphism boundary `A≅F_K4_common`, and the explicit
   help/hurt regimes; none is inferred from check counts.

5. **What remains unresolved and whether findings should redirect.** Open:
   larger n and non-binary alphabets; cumulative organization built on these
   links; stochastic damage/link-failure scaling and quasi-stationary lifetimes;
   genuine reconfiguration (link deletion/rewiring with costs) beyond the
   n=4 full six-register memory; observer-recoverable endogenous geometry under
   restricted interfaces; other definitions of rootlessness; and asymptotic
   families. Findings redirect away from asking “is adaptive better?” toward:
   *under which rootlessness, maintenance/communication cost ratio, failure
   model and predicate does which topology win?* No physical/quantum/gravity
   lift is claimed.

---

## 1. Operational model and matched budgets

### 1.1 Finite local-event worlds

- **Sites and memory.** `n=4` sites `V={0,1,2,3}` with binary activity
  `x_i∈{0,1}`. Six binary link registers, one per unordered pair
  `{01,02,03,12,13,23}` (memory = 6 registers in **every** world, including
  fixed topologies that can form only a subset). Specified in `b1_core.py`,
  `b1_worlds.py`.
- **State.** `(xmask, rmask)` with 4 + 6 = 10 bits. Histories are finite event
  words; no global clock. Integer costs are declared additive process measures.
- **Events (every event writes exactly one site or one link register).**
  1. `nucleate(i)` (`kind=nuc`, cost `c_n`): if `x_i=0`, write `x_i=1`.
  2. `form(k)` (`form`, cost `c_f`): for an allowed pair `k={i,j}`, if
     `r_k=0` and at least one endpoint is active (`x_i=1` or `x_j=1`), write
     `r_k=1`. An active site can extend a link to a vacant site; this permits
     growth from a single seed and makes self-building pathways possible.
  3. `prop(i→j)` (`prop`, cost `c_c`): if `r_{ij}=1`, `x_i=1`, `x_j=0`, write
     `x_j=1`; reverse direction separately.
  4. `damage(i)` (`dmg`, cost `c_d`): if `x_i=1`, write `x_i=0`. It does **not**
     clear links in the same event (one-site-write discipline).
  5. `break(k)` (`brk`, cost `c_b`): if `r_k=1`, write `r_k=0`.
  A **site-loss burst** at site `i` is the word `damage(i)` followed by one
  `break(k)` event for each active link incident to `i`; each event in the word
  writes one site/register. A **link-loss** is one `break(k)` event.
- **Matched budgets.** Identical memory (6 link registers), initial state
  (all sites vacant, all links off), local-event alphabet, per-event cost vectors
  and lifetime rate model across all worlds. Maintenance is modeled in the
  local-event runs as re-formation of a broken link at cost `c_m=c_f`; the
  round-cost analysis below keeps `c_m` symbolic so the maintenance versus
  communication crossover is general. No world receives free persistent links
  or a supplied seed.
- **Cost vectors (nucleate, form, propagate, damage, break-link).**
  - `high_nucleation`: `(10,1,1,5,1)`
  - `high_formation`: `(1,10,1,5,1)`
  - `high_communication`: `(10,1,10,5,1)`
  - `balanced`: `(2,3,5,2,2)`

### 1.2 Worlds and organization predicates

- **`O_common` (functional 2-hop organization).** All 4 sites active and the
  realized active-link graph connected with graph diameter `≤2`. On 4 vertices
  this requires at least 3 active links (a spanning star) and is monotone in
  adding links.
- **`O_fixed_intact` (strict fixed connectivity).** `O_common` **and** every
  declared fixed link of that world is active. A fixed topology must keep its
  entire declared connectivity intact, not merely some functional subgraph.
- **Worlds** (`b1_worlds.py`):
  | World | Allowed pairs | Fixed declared links | Target | Rootless? |
  |---|---|---|---|---|
  | `A` | all 6 | – | `O_common` | yes (S4-equivariant rules, S4-invariant initial state, 24 automorphisms) |
  | `F_C4` | ring `{01,12,23,03}` | same 4 | `O_common` | yes (vertex-transitive, 8 automorphisms) |
  | `F_K4_strict` | all 6 | all 6 | `O_fixed_intact` | yes (24 automorphisms) |
  | `F_K4_common` | all 6 | – | `O_common` | yes; event-system control identical to `A` |
  | `F_star0` | star hub 0 `{01,02,03}` | same 3 | `O_common` | **no** (orbits `{0}`, `{1,2,3}`); supplied-hub control |
  | `F_path0` | path `{01,12,23}` | same 3 | `O_common` | **no** (orbits `{0,3}`, `{1,2}`); boundary/insufficient-shape control |
  | `F_2K2` | matching `{01,23}` | same 2 | `O_common` | yes (8 automorphisms); disconnected negative control |
- **Cap-3 variants.** `A_cap3`, `F_C4_cap3`, `F_K4_strict_cap3`,
  `F_K4_common_cap3`, `F_star0_cap3`, `F_path0_cap3`, `F_2K2_cap3` have the same
  6-register memory but at most 3 simultaneously active link registers;
  formation is disabled at the cap. Allowed pairs remain as in the base world:
  `F_K4_common_cap3` allows all 6 pairs but can hold ≤3 active at once.
- **Rootlessness.** For fixed worlds we require the allowed-link topology `T`
  to be vertex-transitive under `Aut(T)` (no site orbit is privileged). The
  adaptive world's event family is uniform over all sites and pairs; its initial
  state `(0,0)` is S4-invariant. `F_star0` and `F_path0` are included only as
  non-rootless controls. A supplied star/path is not counted as a rootless
  fixed baseline.

---

## 2. Exact accessibility from the rootless empty state

For a world whose allowed-link graph can realize `O` with `k_O` active links,
the minimum cost from `(0,0)` is

\[
  C_{\min}=k_O\,c_f+\min_{r=1..4}\{r\,c_n+(4-r)\,c_c\},
\]

because every active link of the target must be formed at least once (`k_O c_f`),
every site must be activated either by `nucleate` (`c_n`) or by one propagation
across an already-formed link (`c_c`), and at least one seed site must be
nucleated. Since `r c_n+(4-r)c_c` is linear in `r`, the activation term equals
`4c_n` if `c_n≤c_c` and `c_n+3c_c` if `c_n>c_c`. Exact forward Dijkstra matches
this formula in all 4 cost vectors and all worlds (including cap variants).

| Cost vector | `A` | `A_cap3` | `F_K4_common_cap3` | `F_C4` | `F_C4_cap3` | `F_K4_strict` | `F_K4_strict_cap3` | `F_star0` | `F_K4_common` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| high_nucleation `(10,1,1,5,1)` | 16 | 16 | 16 | 17 | unreachable | 19 | unreachable | 16 | 16 |
| high_formation `(1,10,1,5,1)` | 34 | 34 | 34 | 44 | unreachable | 64 | unreachable | 34 | 34 |
| high_communication `(10,1,10,5,1)` | 43 | 43 | 43 | 44 | unreachable | 46 | unreachable | 43 | 43 |
| balanced `(2,3,5,2,2)` | 17 | 17 | 17 | 20 | unreachable | 26 | unreachable | 17 | 17 |

`F_path0` is connected but has diameter 3, and `F_2K2` is disconnected, so
neither can ever satisfy `O_common` (`unreachable`); their minimum costs to
their maximal declared topologies are 16 and 24 respectively under
high_nucleation (path: 1 nucleate + 3 forms + 3 props; matching: 2 nucleates +
2 forms + 2 props), but those endpoints fail `O_common`. Reachable state counts
from `(0,0)` (constructive-only / full event family):
`A` 545/1024, `F_K4_common` 545/1024, `F_K4_strict` 545/1024, `F_C4` 161/256,
`F_star0` 91/128, `F_path0` 89/128, `F_2K2` 49/64, `A_cap3` 399/672,
`F_K4_common_cap3` 399/672 (same event system as `A_cap3`).

### 2.1 Rootless fixed enumeration (exact over all 64 allowed-link sets)

Enumerating all `2^6=64` subsets `T` of the six pairs:

- Exactly **four labeled** vertex-transitive allowed-link sets can reach
  `O_common` by activating a subset of their allowed links: three labeled
  4-cycles `C4` (4 allowed links each) and the complete graph `K4` (6 allowed
  links). Up to isomorphism: **two** rootless fixed topology classes; minimum
  **allowed** links **4**. Twenty-two labeled non-vertex-transitive allowed
  sets can reach `O_common`; their minimum is 3 allowed links (the four labeled
  stars, each with a privileged hub). Hence no rootless fixed allowed-link set
  with at most 3 **allowed** pairs reaches `O_common`.
- **Allowed links are not active links.** Under the matched active-link cap 3,
  rootless fixed `F_K4_common_cap3` (all 6 pairs allowed, at most 3
  simultaneously active) reaches `O_common` at cost 16 (high_nucleation)
  identically to `A_cap3` (34/43/17 under high_formation/high_communication/
  balanced), by symmetry breaking to the same 3-link star (`nuc0`, then
  `form0j`/`prop0→j` for `j=1,2,3`). `F_C4_cap3` (needs all 4 ring links) and
  `F_K4_strict_cap3` (needs all 6 declared links) are unreachable; cap ≤2 fails
  for every world because `O_common` needs at least 3 active links; non-rootless
  `F_star0_cap3` also reaches 16. Thus active-link cap 3 does **not** create an
  adaptive accessibility advantage over unrestricted rootless fixed
  potentiality: `F_K4_common_cap3` matches `A_cap3` exactly. The sharp
  restriction is an allowed-link budget ≤3 (or the strict fixed-intact
  predicate), not the active-link cap with all pairs allowed.

**Event-isomorphism boundary.** `A` and `F_K4_common` have the same allowed
pairs (all six), same target `O_common`, same events and same initial state;
they are the same event system (both 1024 full reachable states, same orbit
quotient, same emulated lifetimes for both `star3` and `k4_full6`). Adaptive
connectivity cannot beat *unrestricted fixed potentiality* at matched memory;
the matched cost comparison is informative against restricted fixed topologies
(`F_C4`), against strict fixed-intact maintenance (`F_K4_strict`), and under
rootlessness/link caps.

---

## 3. Repair and bounded persistence (viability)

A canonical state is all 4 sites active with a declared/canonical active-link
set. From it we compute exact minimum repair costs after:
(i) each of four **site-loss bursts** (one `damage(i)` plus one `break` per
incident active link; a word of one-site-write events), and (ii) each of the
active links' single `break(k)` events. Exact values under high_nucleation
`(10,1,1,5,1)` (so `m=min(c_n,c_c)=1`), from `b1_results.json`:

| Canonical world/state | E | degrees | S(G) | site repair min / avg / max | link repair max | link breaks tolerated at cost 0 |
|---|---:|---|---:|---|---:|---:|
| `A::star3` | 3 | 3,1,1,1 | 9 | 2 / **5/2** / **4** | 1 | 0/3 |
| `A::ring4` | 4 | 2,2,2,2 | 8 | 2 / 2 / **2** | 1 | 0/4 |
| `A::tri_pendant4` | 4 | 3,2,2,1 | 8 | 2 / **9/4** / 3 | 1 | **1/4** |
| `A::k4_minus1` | 5 | 3,3,2,2 | 7 | 2 / 2 / 2 | 0 | **5/5** |
| `A::k4_full6` | 6 | 3,3,3,3 | 6 | 2 / 2 / 2 | 0 | **6/6** |
| `F_C4` | 4 | 2,2,2,2 | 8 | 3 / 3 / 3 | 1 | 0/4 |
| `F_star0` | 3 | 3,1,1,1 | 9 | 2 / 5/2 / 4 | 1 | 0/3 |
| `F_K4_strict` | 6 | 3,3,3,3 | 6 | 4 / 4 / 4 | 1 | 0/6 |
| `F_K4_common::full6` | 6 | 3,3,3,3 | 6 | 2 / 2 / 2 | 0 | 6/6 |

Exact qualitative readings:

1. **Self-built diagonal helps repair even from the ring state.** From the same
   all-active 4-ring state, fixed `F_C4` needs 3 events for every site-loss
   burst (re-form an incident ring link, propagate, re-form the other incident
   ring link). Adaptive `A::ring4` needs only 2 events for every site:
   e.g. for damaged site 0 (incident ring links 01,03 broken), it forms the
   diagonal link `02` to surviving site 2 and propagates `2→0`, yielding
   active edges `{02,12,23}`, a 3-leaf star centered at 2 with diameter 2.
   Exact witness in `b1_results.json` (`form02`,`prop2->0`). Thus adaptive
   repair converts a broken cycle into a low-diameter star using a
   self-built shortcut; formation is charged normally (`2` events = 2 cost).
2. **Minimal star tradeoff: lower average, worse worst case.** `A::star3` has
   average site repair `5/2` (leaves cost 2, hub cost 4 = 3 link re-forms +
   one propagation) versus fixed ring average `3`, but its worst case is `4`
   versus ring `3`. Under per-round repair budget `B=3`, fixed `F_C4` is viable
   for every site-loss burst while minimal adaptive star is not (hub burst
   fails). This is an exact persistence hurt of minimal self-built pathways.
3. **Redundancy helps but costs formation.** `A::k4_minus1` and `A::k4_full6`
   have worst site-loss repair `2` and tolerate all single-link breaks at zero
   repair cost (`5/5`, `6/6`), but require 5 or 6 formation events instead of 4
   and therefore more maintenance; at active-link cap `≤4` they are unavailable.
   `A::tri_pendant4` at equal 4 links tolerates one specific link break at zero
   cost (`1/4`) that `A::ring4` cannot (`0/4`) while its site-loss repair
   average/max (`9/4`, `3`) and exact lifetime are slightly worse than ring4
   (see §5 and CE7).
4. **Predicate dependence.** From the same all-active full-K4 state,
   `F_K4_strict` (strict fixed-intact predicate) has worst site-loss repair `4`
   and tolerates 0/6 link breaks; `F_K4_common` (functional `O_common`) has
   worst site-loss repair `2` and tolerates 6/6 single-link breaks. Treating
   fixed connectivity as merely “some functional subgraph survives” versus
   “all declared fixed links must be maintained” changes the viability budget
   exactly.
5. **Bounded-repair viability thresholds `B_min`** = max over the four site-loss
   bursts and all single-link breaks of minimum repair cost. Under
   high_nucleation `(10,1,1,5,1)`: `A::star3` 4, `F_star0` 4,
   `F_K4_strict` 4, `A::tri_pendant4` 3, `F_C4` 3, `A::ring4` 2,
   `A::k4_minus1` 2, `A::k4_full6` 2, `F_K4_common::full6` 2. Under
   high_formation `(1,10,1,5,1)`: `F_C4` 21, `A::star3` 31, `F_K4_strict` 31,
   dense `A::k4_minus1`/`k4_full6` 11. Under high_communication
   `(10,1,10,5,1)`: `F_C4` 12, `A::star3` 13, dense/ring-adaptive 11. These
   are existential bounded-repair viability (B2 LL-∃ style) under the declared
   single-site-loss and single-link-loss burst families; they are not
   typical/fair-schedule persistence and not an infinite-horizon claim.

---

## 4. Maintenance versus communication: exact round-cost crossover

For the realized active-link graph `G` on all 4 active sites define the declared
**round cost**

\[
  C_{\text{round}}(G)=|E(G)|\,c_m + S(G)\,c_c,
  \qquad S(G)=\sum_{i<j} d_G(i,j),
\]

where `c_m` is the per-active-link maintenance renewal cost and `c_c` is the
per-hop communication cost. `S(G)` is a declared effective-causal accounting
observable: it is the total number of link hops needed for one per-pair message
wave in a sequential relay semantics; it is not a primitive clock or metric.
Exact enumeration over all 64 link subsets gives:

- **Twenty-six** subsets realize connected diameter `≤2` `O_common`:
  4 with 3 edges (labeled stars), 15 with 4 edges, 6 with 5 edges, 1 complete
  `K4` with 6 edges.
- **Every one of the 26 satisfies `|E(G)|+S(G)=12` exactly.** (Verifier checks
  all 26; no exception.) Consequently,

\[
  C_{\text{round}}(G)=12c_c+|E(G)|(c_m-c_c).
\]

Therefore, over `O_common` topologies on 4 vertices:

- If `c_m>c_c` (maintenance expensive): optimal `|E|` is **3**, i.e. a star.
- If `c_m<c_c` (communication expensive): optimal `|E|` is **6**, i.e. complete
  `K4`.
- If `c_m=c_c`: every `O_common` topology has identical round cost `12c_m`
  (exact tie).

For star3 versus ring4, both of diameter 2,
`C(star)-C(ring) = (3c_m+9c_c)-(4c_m+8c_c) = c_c-c_m`. Concrete exact examples:

| `(c_m,c_c)` | star3 | ring4 | K4minus1 | K4full | optimal `|E|` |
|---|---:|---:|---:|---:|---|
| `(3,1)` maintenance-heavy | **18** | 20 | 22 | 24 | 3 (star) |
| `(1,3)` communication-heavy | 30 | 28 | 26 | **24** | 6 (K4) |
| `(2,2)` tie | 24 | 24 | 24 | 24 | all 26 tie |

**Help/hurt conditions (exact, under this declared accounting).**
Self-built pathways help in the maintenance-heavy regime by building a sparser
star (saving `c_m-c_c` per round versus fixed ring), and help in the
communication-heavy regime by building a denser low-distance graph (K4 saves
`2(c_c-c_m)` per round versus ring). A minimal 3-link self-built star *hurts*
relative to fixed ring exactly when `c_c>c_m` (`star-ring = c_c-c_m >0`);
if the adaptive world is restricted to cap 3 it cannot build the communication-
optimal denser topology and pays that penalty. Fixed `F_C4` is never strictly
optimal when `c_m≠c_c`; it ties only at `c_m=c_c`. Fixed `F_K4_strict` pays
for maintaining all six links, so is optimal only in the communication-heavy
limit (where `K4` is also the functional optimum).

---

## 5. Lifetime under a declared rate-weighted local-event process

We also declare a finite stochastic process measure to measure lifetime: at each
event, among all enabled events of a world, an enabled event of kind `k`
(`nuc`, `form`, `prop`, `dmg`, `brk`) is chosen with rate `r_k` (then scaled to
small integers). Rates are proportional to `1/cost` for the corresponding cost
vector (scaled by 10 or 30); exact rate scenarios are recorded in
`b1_results.json`. The measurement boundary is the all-vacant, all-links-off
state `(0,0)`, treated as absorbing for the lifetime computation; we call this
“first collapse lifetime”. (If nucleation were allowed to restart after a hit,
the process would re-seed; that restart convention is excluded from this
measure and noted as an assumption.) Starting states are canonical `O` states
(all 4 sites active with the stated active-link topology).

Exact solution uses the automorphism orbit quotient. For every event system and
every reachable state, the orbit partition was verified equitable (exact
transition counts to orbits and kinds constant on each orbit):
`A`/all-6 1024 states/90 orbits; `F_C4` 256/51; `F_star0` 128/40;
`F_path0` 128/72; `F_2K2` 64/21; `A_cap3` 672/58. Solving the exact rational
linear systems gives expected event steps, continuous time and cumulative event
cost to first collapse. Selected high_nucleation `(10,1,1,5,1)`, rates
`(1,10,10,2,10)` values (decimals shown; exact rationals with numerator/
denominator and all four scenarios are in `b1_results.json`):

| Start state | expected steps | expected time | expected cost |
|---|---:|---:|---:|
| `A::star3` | 2307.2046 | 32.0716 | 3353.0830 |
| `A::ring4` | 2308.0522 | 32.0829 | 3354.2932 |
| `A::tri_pendant4` | 2308.0283 | 32.0826 | 3354.2595 |
| `A::k4_minus1` | 2308.7700 | 32.0924 | 3355.3187 |
| `A::k4_full6` | 2309.4362 | 32.1013 | 3356.2698 |
| `F_K4_common::star3` | 2307.2046 | 32.0716 | 3353.0830 |
| `F_K4_common::k4_full6` | 2309.4362 | 32.1013 | 3356.2698 |
| `F_K4_strict::k4_full6_strict` | 2309.4362 | 32.1013 | 3356.2698 |
| `F_C4::ring4` | 626.0892 | 12.5395 | 1038.4780 |
| `F_star0::star3` | 295.0425 | 7.5251 | 544.2122 |
| `F_path0::path3_not_O_common` | 279.0876 | 7.2487 | 519.2098 |
| `F_2K2::match2_not_O_common` | 100.7164 | 3.9192 | 231.7831 |
| `A_cap3::star3` | 1234.0445 | 21.4900 | 1938.0548 |

Exact observations:

- `A` and `F_K4_common` are event-isomorphic, so their lifetimes agree exactly
  for `star3` and for `k4_full6` (same rational numerators/denominators; CE1).
- `F_K4_strict` has the same lifetime as `A::k4_full6` because the lifetime
  process depends on the event system and starting state, not on the
  organization predicate; strict vs functional repair/viability separates them
  (§3, CE11), lifetime alone does not.
- In all four rate scenarios and at all tested starts, expected lifetime is
  finite, and more allowed/active links gave longer expected lifetime:
  `A::star3 < A::tri_pendant4 < A::ring4 < A::k4_minus1 < A::k4_full6`
  (differences for tri vs ring are tiny exact inversions; the broad ordering
  with density holds). `F_C4` is much shorter than `A::ring4` because allowed
  pairs differ (4 ring pairs vs all 6), even though both start from the same
  ring state; `F_star0 < F_C4 < A::star3` etc. `A_cap3` is intermediate.
- `F_star0::star3` ties `A::star3` in accessibility (16) and star repair
  profile (min 2, avg 5/2, max 4), but **not** in lifetime: 295.0425 vs
  2307.2046 expected events under high_nucleation (CE2; exact fraction ratio
  7.8199...). `F_star0` allows only the three star pairs, so it has fewer
  enabled `form` events and recovery routes than `A` (all six pairs allowed).
  The tie is an accessibility/repair tie only.
  Thus in this declared process, extra allowed/formed links **help lifetime**;
  the hurt regimes are not lifetime-to-empty but worst-case repair cost (§3),
  round-maintenance/communication cost (§4) and the adaptive cap-3 restriction
  (`A_cap3` cannot build dense K4; matched by `F_K4_common_cap3`, CE10).
  This is a finite n=4 exact observation, not an asymptotic survival law.
- The selection/rate model is declared, not claimed canonical; lifetime values
  depend on rates, starting state and the first-collapse boundary. No
  quasi-stationary or scaling claim is made.

---

## 6. Counterexample and boundary witness register

All 13 exact witnesses are machine-readable under `counterexamples` in
`b1_results.json`; the key ones:

- **CE1 — No universal adaptive benefit / event-isomorphism.** `A` and
  `F_K4_common` have identical allowed pairs (all 6), identical events/target
  and identical initial state; accessibility (16) and lifetimes
  (`star3`, `k4_full6`) match exactly. Any claimed adaptive advantage relative
  to full fixed potentiality at matched memory is false.
- **CE2 — Non-rootless fixed star ties accessibility and repair, not lifetime.**
  `F_star0` (supplied privileged hub) and `A` have the same accessibility (16)
  and same star repair profile (min 2, avg 5/2, max 4), but not the same
  lifetime from `star3`: 295.0425 vs 2307.2046 expected events under
  high_nucleation, because `F_star0` allows only the 3 star pairs while `A`
  allows all 6 pairs (fewer enabled formation events and recovery routes). The
  cheap 3-link star itself requires symmetry breaking (allowed adaptively,
  forbidden for rootless fixed topology), but adaptive `A` retains broader
  potential connectivity than fixed `F_star0`.
- **CE3 — Minimal star hurts when communication dominates.** `c_m=1,c_c=3`:
  star3 round cost 30 > ring4 28 (`star-ring=2`); `S(star)=9 > S(ring)=8`.
- **CE4 — Same star helps when maintenance dominates.** `c_m=3,c_c=1`:
  star3 18 < ring4 20 (`star-ring=-2`).
- **CE5 — Exact tie at `c_m=c_c`.** `(2,2)`: star, ring, tri-pendant,
  K4-minus-one, K4-full all round cost 24; exact identity `|E|+S=12`.
- **CE6 — Hub worst-case hurts adaptive star.** High-nucleation costs:
  star site-loss worst 4 > ring 3 (star avg 5/2 < ring 3); at budget `B=3`,
  fixed ring is viable for all site bursts while minimal adaptive star is not.
- **CE7 — No scalar order at equal 4 links.** `A::tri_pendant4` vs
  `A::ring4`: same `|E|=4`, diameter 2, `S=8`, round cost identical; tri
  tolerates 1/4 single-link breaks at cost 0 vs ring 0/4, but tri site-loss
  avg/max `9/4,3` is worse than ring `2,2`, and tri exact lifetime is slightly
  lower than ring in all four rate scenarios. No single scalar orders them.
- **CE8 — Dense redundancy helps repair but costs formation.** `A::k4_minus1`
  tolerates 5/5 link breaks at cost 0 and worst site repair 2 vs ring 3, but
  adds `1c_f` formation and its round cost is `+2` vs ring when `c_m=3,c_c=1`
  and `-2` when `c_m=1,c_c=3`.
- **CE9 — Shape, not link count.** Fixed path `P4` (3 links) is connected but
  diameter 3, so cannot reach `O_common`; fixed/adaptive star3 (3 links) is
  diameter 2 and reaches `O_common`. Connectivity alone is insufficient.
- **CE10 — Allowed-link vs active-link budget boundary.** All 64 allowed sets
  enumerated: the four labeled vertex-transitive allowed sets that can reach
  `O_common` are three labeled `C4` (4 allowed links) and `K4` (6 allowed
  links), two isomorphism classes; minimum **allowed** links is 4, and no
  rootless fixed allowed set with ≤3 allowed pairs reaches `O_common` (22
  non-vertex-transitive allowed sets can, minimum 3 allowed links, four labeled
  stars with privileged hubs). However, active links are distinct from allowed
  links: under active-link cap 3, rootless `F_K4_common_cap3` (all 6 pairs
  allowed, ≤3 active) reaches `O_common` at cost 16 under high_nucleation,
  identically to `A_cap3` (34/43/17 under the other three cost vectors), by
  forming a star of 3 active links. `F_C4_cap3` (needs all 4 ring links) and
  `F_K4_strict_cap3` (needs all 6 declared links) are unreachable; cap ≤2 fails
  for all worlds because `O_common` needs ≥3 active links; non-rootless
  `F_star0_cap3` also reaches 16. Thus active cap 3 does not create an adaptive
  accessibility advantage over unrestricted rootless fixed potentiality; the
  sharp restriction is allowed-link budget ≤3 (or the strict fixed-intact
  predicate).
- **CE11 — Predicate matters (strict fixed intact vs functional).** From the
  same full-K4 state, `F_K4_strict` site-loss worst 4 and link tolerance 0/6
  vs `F_K4_common` 2 and 6/6. “Fixed connectivity” must say whether all
  declared links or only functional 2-hop organization must survive.
- **CE12 — No supplied structure/zero-step.** Initial state `(0,0)` is not
  organized; all 4 sites vacant, 0 links active; every `O_common` state has
  at least 3 active links and all 4 sites active, reached only by paying events.
- **CE13 — Adaptive diagonal repair help.** From all-active ring4, every
  site-loss burst repairs in 2 events adaptively (`form` diagonal + `prop`)
  vs 3 in fixed C4 (`form`, `prop`, `form`); exact words recorded.

**Additional negative/calibration controls.** (i) Do-nothing static: `(0,0)` is
not organized and no supplied organization state exists; (ii) disconnected
`F_2K2` (rootless, 2 links) cannot reach `O_common`; (iii) path `F_path0` is
connected with 3 links but diameter 3, which refutes “connected enough”;
(iv) finite rate-weighted process reaches `(0,0)` in finite exact expected
time (no eternal-persistence claim); (v) supplied privileged star `F_star0`
calibrates the adaptive star, showing the benefit is symmetry breaking, not
label/self-assembly magic; (vi) adaptive minimum-cost schedule is a
planner-achievable witness and is reported separately from the stochastic
lifetime process, which does not follow that plan; (vii) all values are
identical for labeled relabelings (S4 equivariance checked on all 24
permutations; 264,192 event images; fixed autos 290,464 images; ring rotation
preserves distance sum and repair multiset), so no label leakage/privileged
site is present.

---

## 7. External prior-art relation and qualifications

Full primary-source bibliography, URLs, read portions and exact locators are in
`experiments/spontaneous_organization/round2/b_endogenous_geometry/b1_sources.md`.
Summary of the load-bearing comparison:

- **Gross, Dommar D'Lima & Blasius (2006, PRL 96:208701; arXiv:q-bio/0512037v2)**
  give adaptive rewiring in a fixed-`K` network and derive the invasion
  threshold Eq. (1) `p* = w/(<k>(1-e^{-w/r}))` (p. 1), with first-order
  transitions/bistability (p. 3) and limit cycles. They motivate when adaptive
  topology changes persistence thresholds; their rewiring is not charged
  memory/formation/maintenance budgets and their analysis is mean-field ODEs,
  not exact finite matched-cost local-event comparisons.
- **Gross & Blasius (2008, J R Soc Interface 5(20):259-271)** review
  adaptive/coevolutionary networks (state-topology feedback, robust topological
  self-organization from local rules) and mention network-creation games with
  costs; they supply terminology/context only.
- **Blin, Potop-Butucaru & Rovedakis (2009, arXiv:0902.3528)** give a
  distributed superstabilizing `log|S|`-approximate dynamic Steiner tree, note
  that maintaining long links reduces network perennial (p. 2), and explicitly
  **assume a special root node/leader oracle** (p. 4). This is direct prior art
  that dynamic topology maintenance is nontrivial and that many formulations
  rely on a privileged root; B1's rootless allowed-link/active-cap boundary is
  a finite exact contrast, not a competitive-ratio claim.
- **Gu, Gupta & Kumar (2013, arXiv:1307.3757v2)** prove Theorem 1.1 (p. 2):
  one edge swap per arrival maintains a constant-competitive online Steiner
  tree; Theorem 1.2 (p. 2) gives tight amortized `≤2n/ε` swaps; p. 1-2 recounts
  Imase-Waxman no-recourse `Θ(log n)` vs recourse 2-competitive/O(√n) swaps.
  This is prior art for adaptation-budget versus cost tradeoffs; B1's
  formation/maintenance round-cost identity is an exact finite local-event
  analogue in a different, non-metric model.
- **Linker & Remenik (2020, Electron. J. Probab. 25 paper 80; arXiv:1905.02641v3)**
  prove dynamic-edge contact-process results on `Z` and vertex-transitive
  regular graphs: Theorem 2.3 `lim_{v→∞} λ_0(v,p)=λ_c/p`; Theorem 2.4 small-v
  extinction; Theorems 2.5-2.8 immunity/survival regimes. Their introduction
  explicitly notes increasing edge speed opens and closes edges, so it is not
  a priori clear whether dynamics helps or hurts. This is the closest
  help/hurt prior art; their edges are state-independent on infinite graphs
  without finite memory/formation/maintenance cost accounting, and B1 makes no
  transfer of their thresholds.
- **Imase & Waxman (1991, SIAM J Discrete Math 4(3):369-384, DOI
  10.1137/0404033)** full text was inaccessible; cited only via metadata and
  secondary descriptions in Gu et al./Blin et al., explicitly flagged in
  `b1_sources.md`.

**Novelty statement.** No priority claim is made for the finite model,
identity, counterexamples or exact values. The contribution here is a
matched-cost exact finite comparison located in the B1 gap left open by B2 §7
and B3 §5, with explicit rootlessness, predicate and scope qualifications.

---

## 8. Validation, files and reproducibility

Artifacts (B1 `b1_*` files plus `test_b1.py`; existing B2/B3 files untouched):

- `experiments/spontaneous_organization/round2/b_endogenous_geometry/b1_core.py`
- `.../b1_worlds.py`
- `.../b1_study.py`
- `.../b1_verify.py`
- `.../test_b1.py`
- `.../b1_results.json`
- `.../b1_verification.json`
- `.../b1_README.md`
- `.../b1_sources.md`
- this note

Commands run and outputs:

```text
python3 b1_study.py
  wrote b1_results.json; worlds 7; counterexamples 13
python3 b1_verify.py
  B1 VERIFY: checks=693 errors=0 probes=12 detected=12
  B1 VERIFY PASS
python3 -m pytest -q test_b1.py
  12 passed
```

A rerun of `python3 b1_study.py` produced byte-identical `b1_results.json`
(sha256 `0031c65d2145b74f205217d4ce6906b1cab6794604cb731ce539a98da7f95ae4`).

`b1_verify.py` is an independent code path (no import of `b1_core`,
`b1_worlds`, `b1_study`): it reimplements local-event semantics, uses reverse
cost-to-go shortest paths instead of forward Dijkstra, independently enumerates
all 64 link subsets and rootless topologies, checks S4/automorphism
equivariance, builds the orbit quotient and solves exact rational linear systems
for all four rate scenarios. It reports exact expected steps/time/cost matching
`b1_results.json` for all recorded rows, all accessibility/repair words replay
to the claimed costs and organization predicates, and 10 value-integrity probes
assert committed exact values against independent recomputation (mutating a
probed result field would fail the assertion). No staged files were created by
this work; only the listed new files were written.

---

## 9. Scope limits and open questions

- **Finite n=4 only.** All exact results are for 4 sites, 6 binary link
  registers and the declared event/cost/rate families. No asymptotic scaling,
  dimension, manifold, curvature, physical or quantum-gravity claim is made.
- **Rootlessness definition.** Operationalized as vertex-transitivity of fixed
  allowed-link topologies and S4-equivariance/invariance of adaptive rules and
  initial state. Other notions (e.g. no leader election possible, anonymous
  ports, stronger symmetry) need separate testing; `F_2K2` shows
  vertex-transitivity alone does not imply connectedness or organization.
- **Persistence senses.** Bounded-repair viability here is existential per
  declared single-site-loss/single-link-loss burst; it is not fair-schedule or
  typical persistence. Lifetime is for one declared rate-weighted first-collapse
  process, not a quasi-stationary/asymptotic survival theorem, and more links
  helped lifetime in all tested scenarios; no lifetime-hurt was found in that
  process (hurt is in worst-case repair, round cost and the adaptive cap-3
  restriction, which blocks dense K4 while `F_K4_common_cap3` matches `A_cap3`).
- **Communication accounting.** `S(G)` in the round cost is a declared
  sequential-relay/effective-causal observable; it is not an implemented
  all-pairs message protocol and not a primitive metric or clock. The identity
  `|E|+S=12` is specific to connected diameter-2 graphs on 4 vertices and is
  verified only there; it is not claimed for larger n or other diameters.
- **Full memory nuance.** `F_C4` has 6 link registers available but only four
  ring pairs formable; the two unused registers are dead memory. “Same memory
  budget” means identical register capacity (6), not identical usable topology;
  the adaptive world's broader potential pair set is part of what “adaptive”
  means here. The `F_K4_common` control shows that once all six pairs are
  allowed in a fixed world, adaptivity itself adds no event-system advantage
  under `O_common`.
- **Reconfiguration.** Because n=4 has only six pairs and memory is six
  registers, adaptive worlds can form any subset without deleting links; a
  genuine rewire/cut cost with tighter memory or larger n remains open. The
  round-cost analysis treats maintenance symbolically and does not claim a
  full dynamic reconfiguration protocol.
- **Cumulative organization.** B1 compares fixed/adaptive maintenance of a
  single 2-hop organization predicate; cumulative growth of organization
  profile, organizational depth, and observer-recoverable endogenous geometry
  under restricted interfaces remain open. No claim is made that these finite
  worlds solve the Round-2/3 central question in general.
- **No physical lift.** Nothing here asserts physical spacetime, dimension,
  curvature, quantum structure, gravitational response, agency or evolutionary
  selection; any physical reading would require explicit additional axioms.

---

## 10. Disposition summary

- **Established in declared finite class (exact):** matched-cost accessibility
  formula and values; rootless allowed-link boundary (only three labeled C4 +
  K4 rootless allowed sets reach `O_common`, minimum 4 allowed links; no
  rootless fixed allowed set with ≤3 allowed pairs succeeds; active cap 3 is
  matched by `F_K4_common_cap3` at 16 = `A_cap3`, while
  `F_C4_cap3`/`F_K4_strict_cap3`/cap≤2 fail); adaptive diagonal
  repair advantage; star/ring/complete repair and link-tolerance tradeoffs;
  predicate-dependence strict vs functional; exact `|E|+S=12` identity and
  maintenance/communication crossover; event-isomorphism `A≅F_K4_common`; exact
  orbit-quotient finite lifetimes; 13 counterexamples.
- **Contingent on model/interface/predicate:** which topology is “best”;
  maintenance vs communication winner; strict fixed-intact vs functional
  predicate; rate-weighted lifetime ordering; rootlessness/active-link cap;
  choice of site-loss burst family.
- **Representation artifact / chosen definitions:** graph diameter 2 as
  functional organization; `S(G)` sequential-relay accounting; vertex-
  transitivity as rootlessness; first-collapse absorbing boundary for lifetime;
  finite n=4 cost vectors.
- **Open / redirected:** larger n, true link reconfiguration with cut/rewire
  costs, cumulative organization and depth, fair/typical persistence bounds,
  quasi-stationary lifetime scaling, restricted-interface observer recovery,
  and all physical/quantum/gravity lifts (conditional, unclaimed).
