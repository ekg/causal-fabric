# G4 — Operational causal-realization complexity, structural lower bounds, and scalar-proxy refutations

*Round-2 Program G working note (G4). Governing vision: [`DIRECTION.md`](../../../DIRECTION.md);
Round-2 orientation: [`orientation.md`](orientation.md); operator directive:
[`OPERATOR_DIRECTIVE.md`](OPERATOR_DIRECTIVE.md). Artifacts:
`experiments/spontaneous_organization/round2/g_information_tensor/g4_*` and
`data/g4_results.json`, `data/g4_sources.json`. G1 and G3 artifacts in the same
directory are read-only and unmodified.*

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? This lane asks a focused operational question inside
   that programme: what does it mean for a *behavior* to have a causal
   realization, which structural quantities lower-bound the local events needed
   to realize it, and which scalar proxies fail to predict organizational
   capability across representations and realizations? `DIRECTION.md` requires
   separating observable behavior/interventions, causal realization, and
   geometric/mathematical representation; G4 makes this separation exact in
   finite local-event worlds.
2. **Alternatives and assumptions.** Apparent complexity or capability could be
   attributed to (a) the number of raw states/sites, (b) the minimal behavioral
   residual-state count, (c) a one-step or per-action realization cost, (d) code
   distance/tolerance or support cardinality, (e) correlation/tensor geometry,
   or (f) graph diameter/degree. Declared assumptions: finite sites and
   alphabets; deterministic, one-site-write local events; fixed finite action
   words as interventions; observation traces as behavior; finite exact damage
   (known/unknown single-site overwrite) and i.i.d.-erasure models inherited
   from G1/G3; declared rule vocabularies and optional interaction-graph read
   radius. No global clock, metric, lattice, topology, physical or biological
   substrate is assumed; the only probabilities are the explicitly declared
   i.i.d. site-erasure law at p=1/2 and the uniform-on-support choices inherited
   from G1/G3. No physical/quantum/gravity lift is claimed.
3. **What counts as advance, boundary, failure.** Advance: an operational
   definition of realization cost relative to a declared realization class, four
   class-conditional structural lower bounds with exact tight witnesses,
   same-behavior realization comparisons (direct, arbitrary-depth relay, hidden
   padding, relabeling, rule-vocabulary change, path/star/complete locality),
   and exact finite refutations of candidate scalar proxies for organizational
   capability. Boundary/counterexamples: every lower bound is relative to a
   declared class (one-site-write, fan-in, rule vocabulary, read radius); raw
   state/site counts are padding-arbitrary; repair cost is rule-class relative;
   topology diameter/degree do not determine pairwise realization cost. Failure
   would have been a single scalar ordering capability or an unverified
   universal lower bound outside its declared class.
4. **Avoiding count/checklist progress.** The 200 grouped recomputation checks,
   10 pytest tests and finite certificates are validation scaffolding, not the
   conceptual output. The conceptual content is the separation of:
   (i) behavior-determined residual index and behavior-level capability;
   (ii) class-relative causal realization cost (per action vector);
   (iii) declared multidimensional capability profile; and
   (iv) exact necessary structural lower bounds that are not sufficient
   predictors. No theorem count or probe count is presented as progress on the
   central question.
5. **Unresolved and redirection.** All results are finite exact statements for
   declared event/damage/erasure models. Open: asymptotic families of
   self-generating organizations under class-relative costs; stochastic and
   interactive realizations where event cost is itself a random variable;
   richer rule vocabularies and dynamic interaction graphs; a representation-
   invariant sufficient predictor (if any) of sustained generativity. G4
   redirects attention from "find an entropy/rank/state-count scalar" to
   "declare the realization class and capability coordinates, then prove
   class-relative necessary bounds"; generativity (not only persistence under
   damage) remains to be coupled to this realization-cost framework.

## 1. Operational definitions (finite and exact)

The inherited Stage-1 local-event model (`experiments/necessary_fabric/stage1/core.py`,
read-only) is used throughout: a finite set of sites with a state tuple, events
`(reads, write, rule, cost)` that are deterministic and write exactly one site
(disabled events return `None`), protocols as finite event expansions, and
observation traces on declared read sites for all finite action words.

**Behavior and equivalence.** For a world `W`, initial state `s0` and interface
`I = (read_sites, actions)`, the behavior `B(W,s0)` maps every finite word
`w ∈ A*` to the observation trace (initial observation, post-action
observations, terminal disabled marker). `B(W,s0)=B(W',s0')` on `I` iff all
finite words agree; checked exactly by finite product BFS
(`mapped_interface_bisimulation`; agrees with Stage-1 `interface_bisimulation`
when read-site lists coincide).

**Residual index.** Let `R(W,I)` be the set of states reachable from `s0` by
interface actions. Two reachable states are behaviorally equivalent iff every
finite action continuation yields the same observation/enabledness trace. The
**residual index** `n_B` is the number of equivalence classes of `R(W,I)`. It
is computed exactly by Moore partition refinement and is invariant under
realization and site relabeling; it is the deterministic finite analogue of the
Myhill–Nerode index and of causal-state equivalence (Shalizi–Crutchfield 2001,
Def. 5 pp. 9–10; Appendix H.4 p. 26). It is behavior-determined, not
realization-cost-determined.

**Realization cost and causal realization complexity.** For a world `W` and an
interface action `a`, `cost_W(a)` is the number of primitive one-site-write
events in the expansion of `a` (a declared cost layer, not a clock; weighted
rational costs may be added without changing the definitions). Fix a declared
**realization class** `C`, specified by any of: (i) one-site-write events
(possibly restricted by rule vocabulary); (ii) event dependency fan-in `≤ r`
(new value depends on at most `r` currently stored site values); (iii) optional
interaction graph `G` and read radius `q` (new value depends only on sites at
graph distance `≤ q` from the write site); (iv) declared finite alphabets/site
budget. Then the **causal realization complexity** of behavior `B` on class `C`
is the vector

`CR_C(B) = ( rc_C(B,a) )_{a ∈ A}`, where
`rc_C(B,a) = min{ cost_W(a) : W ∈ C, B(W,s0)=B on I, a enabled at s0 }`.

The minimum is over behaviorally equivalent realizations; any particular
realization may use strictly more events. A scalar summary such as
`max_a rc_C(B,a)` is a deliberate task-weighted choice, not a behavior invariant;
`min_a rc_C(B,a)` can be blind to expensive actions (Section 3). G4 therefore
reports the vector/per-action costs.

**Capability profile.** For finite code/support relations `E ⊆ ∏ Q_i`, G4 uses
four declared exact operational coordinates inherited from G1/G3: persistence
capacity under known single-site damage `cc(G_1(E))`, persistence capacity under
unknown single-site overwrite `cc(G_2(E))`, adversarial erasure tolerance
`d_min(E)−1`, and one-round i.i.d. site-erasure survival at `p=1/2`. These are
declared coordinate definitions, not a claim to exhaust organizational
capability or to be a scalar measure of it.

## 2. Structural lower bounds (class-conditional, exact, tight)

### 2.1 Residual-state lower bound (LB-S)

**Theorem 1.** Let behavior `B` have finite reachable residual index `n_B` at an
interface. Any deterministic realization of `B` has at least `n_B` distinct
reachable states. The canonical behavioral quotient attains equality.

*Proof.* Map each reachable state of a realization to its residual behavior
(trace function on all finite words). If two distinct residual classes were
represented by the same state, all continuations would give identical traces,
contradicting distinguishability. Hence the map is surjective onto `n_B`
classes, so the realization has at least `n_B` reachable states. The quotient
of reachable states by residual equivalence realizes the same traces. ∎

Exact witnesses: the relay/direct interface (`read_sites=(0,1)`, actions
`pulse,reset,toggle`) has residual index 4 in every realization; direct worlds
have 4 reachable states; relay worlds with `k≥1` have 6 raw reachable states
(4 behavior classes, hidden relays distinguish two configurations per some
observable pairs). The raw count exceeds the lower bound and is padding
dependent (Section 3). The theorem is a state-count bound, not an event-cost
bound.

### 2.2 One-site-write activation bound (LB-W)

**Theorem 2.** Suppose a behavior family has observable sites `0..k−1`, all
initially at value `0`, and an action after which all `k` sites must read `1`
for every initial state in the family. Any realization by one-site-write events
uses at least `k` primitive events for that action.

*Proof.* Each event writes exactly one site. Every one of the `k` observable
sites must change from `0` to `1`, so each must be written at least once;
`k` distinct sites require at least `k` writes. ∎

Tightness: `activation_world(k)` sets each site with one event, cost exactly
`k = 2,3,4` in `g4_results.json`. Boundary: if the one-site-write condition is
dropped, a single multi-write transition attains cost 1; the bound is
class-conditional. This is the operational generalization of the Stage-1
resource lower bound.

### 2.3 Dependency fan-in lower bound (LB-D)

**Theorem 3.** Let a behavior family on `d≥2` binary input sites require an
output coordinate equal to a Boolean function `f` that depends essentially on
all `d` input coordinates (for each input coordinate there is a setting of the
others at which flipping it changes `f`). In any one-site-write realization
where each event's new value depends on at most `r≥2` currently stored site
values, a protocol realizing the output uses at least

`t ≥ ceil((d−1)/(r−1))`

events.

*Proof.* Track each site value as a Boolean function of the input `x∈{0,1}^d`.
Each event creates a gate whose indegree is at most `r` in the derivation DAG of
the output coordinate. Consider the transitive fan-in cone of the output after
`t` events: it is a DAG with `t'≤t` internal gates, `L` leaves (initial input
coordinate leaves or constants), and internal edges `E ≤ r t'` (sum of
indegrees). Every node of the cone except the sink has outdegree at least 1, so
`E ≥ t'+L−1`. Combining, `t'+L−1 ≤ r t'`, hence `L ≤ 1 + t'(r−1) ≤ 1+t(r−1)`.
If `f` depends essentially on `d` input coordinates, each of the `d` inputs
must occur as a leaf in the cone; otherwise the output function would be
independent of that coordinate. Thus `d ≤ L ≤ 1+t(r−1)`, giving
`t ≥ ceil((d−1)/(r−1))`. ∎

Tightness: `xor_parity_world(d,r)` groups `r` inputs at the first event and
`r−1` fresh inputs at each subsequent event (writes the output site; rules use
at most `r` site values). Exact events vs bound for `d=2..6`, `r=2,3`:
`r=2`: `1,2,3,4,5`; `r=3`: `1,1,2,2,3`; both equal `ceil((d−1)/(r−1))`, and all
`2^d` input assignments produce the parity output with inputs preserved
(`g4_results.json`, `dependency_fan_in`). Corollary: repairing one erased site
of `even_parity4` requires computing parity of `n−1=3` essential survivors with
fan-in 2, so at least `3−1=2` events; explicit XOR tree attains 2. `R4`
repetition needs 1 copy event.

### 2.4 Locality / influence-radius bound (LB-L)

**Theorem 4.** Declare an interaction graph `G` and event class in which an
event writing site `w` may depend only on current values at sites at graph
distance `≤ q` from `w`. If an output at target `v` depends essentially on the
initial value at source `s` at distance `L`, any realizing protocol uses at
least `ceil(L/q)` events.

*Proof.* Induction on `t`: after `t` events, every site's value depends only on
initial values at sites within graph distance `q t` of it. Initially each site
depends only on itself (distance 0). An event writing `w` reads sites `u` with
`dist(u,w)≤q`; by induction each `u`'s support lies within `q(t−1)` of `u`, so
the support of `w` lies within `q t` of `w` by the triangle inequality. If the
output depends essentially on `s`, then `dist(s,target) ≤ q t`, so
`t ≥ ceil(L/q)`. ∎

This is the finite asynchronous one-site-write analogue of the radius-`t`
locality observation and lower bounds of Linial (1992, p. 194, Theorem 2.2
p. 196); no novelty is claimed for the radius principle itself. Tightness on
the common observable copy behavior (`read_sites=(0,3)`, actions
`send,reset,toggle`) — all realizations are behaviorally equivalent for every
finite word (exact product bisimulation relation size 6 each):

| graph world | `G` on 4 sites | source→target distance `L` | read radius `q` | lower bound | `send` cost | diameter | max degree |
|---|---|---:|---:|---:|---:|---:|---:|
| path4 | 0–1–2–3 | 3 | 1 | 3 | 3 | 3 | 2 |
| star_leaf_leaf | center 2, leaves 0,1,3 | 2 | 1 | 2 | 2 | 2 | 3 |
| star_hub_leaf | center 0, leaves 1,2,3 | 1 | 1 | 1 | 1 | 2 | 3 |
| complete4 | K4 | 1 | 1 | 1 | 1 | 1 | 3 |
| path4_q2 | 0–1–2–3 | 3 | 2 | 2 | 2 | 3 | 2 |
| star_leaf_leaf_q2 | center 2 | 2 | 2 | 1 | 1 | 2 | 3 |

`star_leaf_leaf` and `star_hub_leaf` are isomorphic `K_{1,3}` graphs with the
same diameter 2, max degree 3 and degree sequence `[3,1,1,1]`, yet the declared
endpoint pair has `send` cost 2 vs 1. Thus a global topology scalar (diameter,
degree) does not determine pairwise realization cost; the pairwise distance and
declared read radius do. Path4 (geometric, low degree, cost 3) vs complete4
(low-diameter, cost 1) shows the same copy behavior has different realization
cost without any dimension claim: fast global communication is not spatial
dimension (cf. `DIRECTION.md` standing constraint).

### 2.5 What the lower bounds do and do not give

All four bounds are conditional on their declared realization class: dropping
one-site-write permits a single multi-write transition; restricting rule
vocabulary raises repair cost (Section 3); adding relay sites raises event cost
at fixed behavior; changing the read radius changes the locality bound. They
are **necessary constraints** on any realization in the class and are tight on
explicit witnesses. They do not provide a sufficient scalar predictor of
capability: realizing a behavior with `t` events in a class says nothing by
itself about persistence under an independently declared damage model (Section
4).

## 3. Comparing representations and realizations of the same behavior

### 3.1 Direct vs arbitrary-depth relay chains

For `k=0..4`, `direct_world(k)` has source site 0, output site 1, `k` inert
hidden sites; `relay_world(k)` has source 0, output 1, `k` relay sites through
which `pulse` copies the source value. Interface: `read_sites=(0,1)`, actions
`pulse,reset,toggle`.

| `k` | sites `n` | behavior equiv. all words | relation size | direct / relay `pulse` cost | `reset`, `toggle` cost | raw reachable direct / relay | residual index |
|---:|---:|---|---:|---|---|---|---:|
| 0 | 2 | true | 4 | 1 / 1 | 1,1 in both | 4 / 4 | 4 |
| 1 | 3 | true | 6 | 1 / 2 | 1,1 in both | 4 / 6 | 4 |
| 2 | 4 | true | 6 | 1 / 3 | 1,1 in both | 4 / 6 | 4 |
| 3 | 5 | true | 6 | 1 / 4 | 1,1 in both | 4 / 6 | 4 |
| 4 | 6 | true | 6 | 1 / 5 | 1,1 in both | 4 / 6 | 4 |

All five relay realizations produce identical observation traces/enabledness for
every finite word, have the same residual index 4 and the same minimum enabled
one-step action cost 1, yet the per-action realization cost vector changes from
`(1,1,1)` to `(k+1,1,1)`. Raw reachable states are 6 for every `k≥1`, constant
while the pulse depth grows arbitrarily. The direct family with inert hidden
sites shows the complementary padding: `n` grows from 2 to 6 while pulse cost
remains 1. These are exact finite witnesses that behavior determines the
residual index (and any capability defined solely from observable traces) but
not causal realization complexity. They also concretely instantiate the warning
of Shalizi–Crutchfield (2001, p. 15) that one "could trivially elaborate
internal states, while still generating the same observed process"; for
`ε`-machines the statistical complexity would grow without bound, and here the
raw state/site count grows without affecting behavior or the residual index.

### 3.2 Hidden padding, relabeling, and rule vocabulary

- **Hidden padding.** `padding_world(False)` has a no-op hidden flip;
  `padding_world(True)` toggles an unobserved hidden bit. Interface
  `(read_sites=(0,2), actions=pulse,reset,toggle,flip_h)`. Both are equivalent
  on all finite words (relation size 8); residual index 4 and pulse cost 1 in
  both; raw reachable states 4 vs 8. Raw state count is therefore not a
  behavior-determined or cost-determined quantity.
- **Bijective relabeling.** Swapping source/output site indices
  (`old→new = [1,0]`) and mapping read sites `(0,1)→(1,0)` gives exact mapped
  bisimulation equivalence (relation size 4), residual index 4, pulse cost 1.
  Bijective relabeling preserves behavior, residual index and realization cost,
  as expected from the operational definitions.
- **Rule vocabulary.** For the same support `C3 = {0011,0101,1001}` and the same
  single-site erasure, the general Boolean fan-in-2 event class repairs every
  coordinate in 1 event (constants and arbitrary 2-input Boolean rules allowed),
  while the GF(2)-linear pair-read class (copy/XOR of at most two reads, where
  a site may be read twice so `a⊕a=0`, but no constant-1 generator) needs
  `[2,2,2,2]` events; repairing `x₃=1` requires an XOR tree over all three
  survivors. For `B4` both classes give `[1,1,1,1]`: its constant-zero
  coordinate is repaired by `x⊕x` in the linear class, whereas a constant-1
  write is not available there. Causal realization complexity is relative to
  the declared rule vocabulary, not merely to the support relation or the
  erasure/decoding behavior.

### 3.3 Topology as a declared realization constraint

Section 2.4's table compares path4, star and complete graphs realizing the same
observable copy behavior; all are behaviorally equivalent on the interface
(relation size 6 each), while `send` costs 3, 2, 1. The `q=2` variants tighten
the radius bound to `ceil(L/2)`. This separates behavior/interventions, causal
realization cost and mathematical representation: the same behavior admits
representations with different declared interaction geometry and different
minimal event counts; no physical geometry is inferred.

## 4. Capability witnesses and exact scalar-proxy refutations

All five code witnesses are subsets of `{0,1}^4` (so `n=4`, alphabet sum
`∑|Q_i|=8`). Values below are exact and independently recomputed from raw
tuples (`data/g4_results.json`; `g4_verify_results.py`; `R`=repetition,
`P`=even parity):

| witness | `|C|` | `d_min` | tolerance | survival `p=1/2` | known cap `cc(G_1)` | unknown cap `cc(G_2)` | repair general `r=2` | repair linear `r=2` | all cut ranks | MPS bonds | `L_1` |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| `R4` repetition4 | 2 | 4 | 3 | 15/16 | 2 | 2 | [1,1,1,1] | [1,1,1,1] | all 2 | [2,2,2] | 14 |
| `P4` even parity4 | 8 | 2 | 1 | 5/16 | 8 | 1 | [2,2,2,2] | [2,2,2,2] | all 2 | [2,2,2] | 8 |
| `A2` | 2 | 2 | 1 | 3/4 | 2 | 1 | [1,1,1,1] | [1,1,1,1] | {1,2} | [1,1,2] | 2 |
| `B4` | 4 | 2 | 1 | 1/2 | 4 | 1 | [1,1,1,1] | [1,1,1,1] | {1,2} | [1,2,2] | 4 |
| `C3` | 3 | 2 | 1 | 1/2 | 3 | 1 | [1,1,1,1] | [2,2,2,2] | {1,2} | [2,2,1] | 5 |

Exact refutations of candidate scalar proxies (each is a pair/multiset of
witnesses with equal proxy value and different declared capability, or with a
different proxy value whose ordering reverses across capability coordinates):

- **R1 repair-event profile is not sufficient.** `R4`, `A2`, `B4` all have
  general repair profile `[1,1,1,1]`, but `R4` has tolerance 3, survival 15/16,
  unknown capacity 2; `B4` has tolerance 1, survival 1/2, known capacity 4,
  unknown capacity 1; `A2` has known capacity 2, tolerance 1, survival 3/4,
  unknown capacity 1.
- **R2 repair profile ordering reverses.** `R4` has lower repair cost (1 vs 2)
  and higher tolerance/survival/unknown capacity than `P4` (3 vs 1, 15/16 vs
  5/16, 2 vs 1), but lower known-damage capacity (2 vs 8). The order flips
  across declared capability coordinates and damage models.
- **R3 support size is not sufficient.** `A2` and `R4` both have 2 states on 4
  binary sites (alphabet sum 8), same known capacity 2 and same general repair
  profile, yet tolerance 1 vs 3, survival 3/4 vs 15/16, unknown capacity 1 vs 2.
- **R4 alphabet sum is not sufficient.** All five witnesses have total alphabet
  sum 8 and show different repair profiles and capability vectors.
- **R5 tensor geometry is blind.** `R4` and `P4` have identical complete sets of
  cut flattening ranks (every cut rank 2) and identical minimal MPS bond
  profile `[2,2,2]`, yet differ in repair profile (1 vs 2 events), tolerance
  (3 vs 1), survival (15/16 vs 5/16), known capacity (2 vs 8) and unknown
  capacity (2 vs 1). This complements G3's `R4/P4` and `C1/C2` blindness pairs
  and G1's capacity/TC/L1/rank separations; G4 adds the causal-repair-cost layer.
- **R6 rule vocabulary changes cost at fixed support.** `C3` has general repair
  profile `[1,1,1,1]` but linear profile `[2,2,2,2]`; the constant-1 write is
  outside the linear vocabulary. `B4` has `[1,1,1,1]` in both classes because
  its constant-zero coordinate can use `a⊕a=0`. The "complexity" of a support
  relation is not intrinsic without a declared event class.
- **R7 residual index / raw states / minimum one-step cost are not enough.**
  Across the relay family every realization has residual index 4 and minimum
  enabled one-step cost 1; raw direct/relay reachable states are 4/6; yet pulse
  cost ranges 1..5. Any capability defined from observable traces is identical;
  implementation cost varies.
- **R8 site count is padding-arbitrary.** `direct_world(k)` has `n=k+2` sites
  but pulse cost 1 and behavior unchanged for `k=0..4`.
- **R9 graph diameter/degree are not enough.** `star_leaf_leaf` and
  `star_hub_leaf` have identical diameter 2, max degree 3 and degree sequence
  `[3,1,1,1]` (isomorphic `K_{1,3}`), but copy cost 2 vs 1 for the declared
  endpoint pairs; path4 vs complete4 realize the same copy behavior at costs 3
  vs 1; path4 with read radius 2 gives cost 2. Pairwise distance plus declared
  radius, not a global topology scalar, bounds cost.
- **R10 realization cost is not capability.** The pulse realization cost takes
  five values 1..5 across behaviorally equivalent worlds; realization cost can
  be changed by adding relays or padding without changing any trace-defined
  capability. Conversely, the code witnesses show that equal repair cost can
  support different capabilities (R1), and capability ordering can reverse at
  fixed cost direction (R2).

These are exact finite refutations of the examined scalar proxies, including the
causal-realization scalars introduced here. They do not claim that no useful
scalar exists in a richer theory; they show that none of raw state/site count,
residual index, minimum/per-action event cost, alphabet budget, support size,
tensor cut ranks/MPS bonds, total correlation/projection loss (G1/G3), graph
diameter/degree, or repair-event profile orders the declared capability
coordinates across the declared realization/damage classes. The reliable
structural statements are the class-relative lower bounds of Section 2 and the
exact multidimensional capability profile.

## 5. External literature and prior-art boundary

Full ledger with URLs, evidence labels and page/theorem labels:
`experiments/spontaneous_organization/round2/g_information_tensor/data/g4_sources.json`.

- **C. R. Shalizi and J. P. Crutchfield (2001)**, *Computational Mechanics:
  Pattern and Prediction, Structure and Simplicity*, Journal of Statistical
  Physics 104:817–879, arXiv:cond-mat/9907176, fetched from
  `https://csc.ucdavis.edu/~cmg/papers/cmppss.pdf` (`primary_fetched`, 32-page
  PDF). Def. 5 pp. 9–10 defines causal states by equality of conditional future
  distributions; Section V pp. 13–16 proves Theorem 2 (Causal States Are
  Minimal, p. 15, `C_μ(R̂) ≥ C_μ(S)`), Remark 3 p. 15 (causal states are
  minimal sufficient statistics), and Theorem 3 (Causal States Are Unique,
  pp. 15–16); the Remark after Def. 12 p. 15 warns that one can trivially
  elaborate internal states while generating the same observed process, making
  raw state complexity arbitrary; Appendix H.4 p. 26 notes the finite-state
  case is analogous to Nerode equivalence classing. Used as prior art for
  behavior-determined residual-state minimality and arbitrary hidden-state
  elaboration; G4's event-cost vector and local-event lower bounds are a
  different operational layer, and no novelty is claimed for minimality.
- **N. Linial (1992)**, *Locality in Distributed Graph Algorithms*, SIAM J.
  Comput. 21(1):193–201, DOI 10.1137/0221015, fetched from
  `https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf` (`primary_fetched`,
  9-page PDF). p. 193 abstract and p. 194 model observation: processors collect
  data from distance at most `t` in time `t`, and "no further information can
  reach a processor by time `t`"; Theorem 2.2 p. 196 gives an `n−1` time lower
  bound for 2-coloring a labeled `2n`-cycle. Used as prior art for
  radius/locality lower bounds and topology-dependent computation time; G4's
  Theorem 4 is the elementary asynchronous finite-event analogue, and no
  novelty is claimed for the radius principle.
- **A. Nerode (1958)**, *Linear Automaton Transformations*, Proc. AMS 9(4):
  541–544, DOI 10.1090/S0002-9939-1958-0135681-9, and **J. Myhill (1957)**,
  *Finite Automata and the Representation of Events*, WADC TR-57-624,
  pp. 112–137: metadata only (`primary_metadata_only`; AMS PDF returned HTTP
  403). Classical context for residual equivalence; G4's finite residual-index
  theorem is proved directly and recomputed independently, with no load-bearing
  citation or priority claim.
- **Neighboring leads (metadata only, not load-bearing):** max-plus/Boolean
  minimal realization of discrete-event systems and Yao's communication
  complexity (STOC 1979, DOI 10.1145/800135.804414) were surfaced by search as
  alternative terminology for behavior-to-realization lower bounds; neither was
  fetched nor used.
- **Inherited code context via G1/G3 ledgers:** Hamming (1950,
  `data/g1_sources.json`), Singleton (1964), Aho–Beeri–Ullman (1979),
  Pérez-García et al. (2007) (`data/sources.json`), recorded as
  `inherited_from_G1_G3_ledgers_primary_fetched`. G4 does not rely on their
  theorems for its computed claims: code distance, tolerance, survival,
  capacities, cut ranks and repair costs are recomputed directly from raw tuple
  lists; the references are context for standard definitions.

## 6. Verification and nonclaims

Commands and observed results:

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_core.py
# g4_core self-check PASS
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_run_all.py
# writes data/g4_results.json deterministically (66,527 bytes)
python3 experiments/spontaneous_organization/round2/g_information_tensor/g4_verify_results.py
# independent recomputation PASS (200 grouped checks, 0 mismatches)
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/g4_test_exact.py -q
# 10 passed
```

**Nonclaims.** All statements are finite exact statements about declared
one-site-write local-event worlds, declared interfaces, finite code supports,
declared damage/erasure models and declared rule vocabularies/read radii. A
residual class, causal state, indicator tensor, MPS bond dimension, repair event
or graph distance is a mathematical/operational representation, not a physical
object, spatial dimension, spacetime region, quantum state, curvature, agency
or biological individual. The locality-radius principle, minimal automaton
residual state bound, causal-state minimality, Hamming/Singleton coding bounds
and standard graph/Boolean algebra are prior art; no priority, complexity-
hardness, universal-scalar, physical, quantum, gravitational, agency or
evolutionary-selection claim is made. In particular, the scalar-proxy refutations
are finite exact counterexamples within the declared classes and capability
coordinates; they do not establish a general impossibility of all possible
predictors.
