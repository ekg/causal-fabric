# Wave 3 R4 — Repair, replacement lineages and extended-object identity

*Experiment note. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`,
`notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`, Wave-2 T8 (`T8_objects_identity_replacement.md`),
L3 (`L3_objects_gliders.md`), L6 (`L6_observer_views.md`) and
`FALSIFICATION_PROGRAM_WAVE2.md` before acting. 25-minute timebox; no other file modified; no commit.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Question from `DIRECTION.md`.** What organization does sustained computation
   require? R4 takes Wave-3 priority 6/9 (objects, repair closure, replacement
   lineages) and the `DIRECTION.md` demand to study "continuity of identity under
   replacement, repair, alternative encodings" rather than assume a privileged
   material implementation or a preferred slicing. It asks: in a complete finite
   causal fabric, when is an extended object's identity a structural continuity
   across replacement/damage, and when do candidate identity criteria diverge?
2. **Alternative formulations and assumptions.** Six identity criteria are computed
   on the same schema realizations: identical support (event/snapshot identity),
   overlapping support (UCP-style overlap path connectedness), identical labelled
   pattern/type (copies are "the same"), connected component of the replacement
   graph through a declared boundary (T8 D4 thread), repair reachability, and
   fabric automorphism orbit (role). Carrier: finite complete labelled posets; no
   global time, foliation, coordinates or update schedule. Schema family, interface,
   damage class, label/data distinction (`free` vs `typed`) and scale are declared,
   not derived. Primary lineage notion uses a strengthened `strict_interior`
   future condition; literal T8 D4 is computed alongside.
3. **What would be an advance / boundary / failure.** Advance: exact finite
   realizations where replacement is non-functional/non-injective, where threads
   are disjoint-support turnovers, where exact repair is decided by damage-record
   injectivity, and where repair reachability is coarser than turnover threads.
   Boundary: printed T8 Prop. 3.3 witness fails (erratum); literal T8 D4 replacement
   is weakened by a persistent common-lower-bound boundary; catastrophic damage
   erases the record and lets repair cross lineages; copies are same-pattern but
   distinct threads. Failure: installing an identity proxy or a global slice and
   calling it intrinsic; the experiment instead reports exact disagreements.
4. **Avoiding proxy progress.** Not counting schemas, fabrics or theorems. The
   contribution is the exact enumeration, the separation of identity criteria, the
   two erratum/boundary findings, and controls where repair must be impossible or
   identity spurious.
5. **Unresolved and redirection.** Finite posets only; no asynchronous CA
   spacetime. Schema/scale selection remains supplied (T8 open problem). Repair is
   event-support deletion with damaged events excluded from reuse; an observer
   record is the labelled causal past of the surviving support. Whether a
   fabric-intrinsic schema selection exists is untouched. Findings redirect object
   claims toward interface-indexed structural continuity and away from single
   overlap/snapshot criteria.

## What was implemented

`experiments/computation_as_spacetime/wave3/R4_repair/r4_repair.py` (stdlib only)
writes `results.json`. It implements:

- finite labelled posets with reflexive-transitive closure, canonical labelled
  type of induced subposets, exhaustive induced labelled order embeddings;
- T8 D4 replacement `A ⇒ B` (boundary handed over, interiors disjoint, successor
  in causal future), in both `literal` and `strict_interior` variants;
- thread graph (connected components), out/in-degree histograms, functional and
  injective flags; support-overlap and pattern partitions; fabric automorphism
  groups (exact, pruned by order profile) and realization orbits;
- state-space damage-record injectivity and exact vs functional repair closure;
- fabric-level damage with record = labelled causal past of surviving support,
  eligible future repair candidates, exact-labelled-type candidate existence, and
  record identifiability across different original types;
- repair-reachability graph vs replacement threads.

Eight fabrics and six schemas; full tables in `results.json`; README has the
orientation record, tables and run commands. 12 independent tests in
`tests/test_wave3_r4_repair.py`.

## Exact results (all recomputed from committed code)

### 1. Replacement, threads, alternatives

- **`relay_chain`** (total order `e0<...<e5`, distinct labels `L_i`; schema
  2-chain rooted at the bottom boundary): 15 realizations `(e_i,e_j)`, 20 strict
  replacement edges, **5 threads `[5,4,3,2,1]`** indexed by the handed-over
  boundary event `e_i`. `out_degree_max = in_degree_max = 4`: replacement is
  neither a function nor injective even in the simplest turnover chain. 20
  same-thread pairs have distinct supports and disjoint interiors (object identity
  without interior event overlap). Literal D4 yields 40 edges (bidirectional via
  boundary) but the same 5 threads. Overlap partition is a **single component**
  over all 15 realizations, so overlap identity is strictly coarser than threads.
- **`branch_merge`** (11 realizations): strict edges 8, **5 threads `[5,2,2,1,1]`**,
  `out_degree_max=2`, `in_degree_max=4`. The size-5 thread includes both initial
  incomparable branches and the common successor `f`; connected-component identity
  merges two branches into one object. Literal D4 has 24 edges, same 5 threads.
- **`fork_no_successor`** (boundary-free 2-chain): 2 realizations share event `a`;
  **0 replacement edges, 2 threads**, overlap partition 1 component. Exact
  divergence in the other direction: overlap says same, replacement says distinct.
  Rooted version: strict 0 edges/2 threads; literal D4 2 edges/1 thread (boundary
  handover switches branches).
- **`y_ambiguous`**: edges `p→q`, `p→r`; `out_degree_max=2`; `|Aut|=2` swapping
  `q,r`; orbits `[1,2]`; one thread. Two fabric-indistinguishable successors.
- **`two_sources_one_sink`**: `q→s`, `r→s`; `in_degree_max=2`; `|Aut|=2`; one
  thread. Many-to-one successor merges predecessor roles.
- **`two_copies`** (2-chain rooted): 2 realizations, 0 edges, **2 threads**; `|Aut|=2`,
  one orbit `[[0,1]]`; `same_pattern_but_different_thread = 1`. Copies are the same
  pattern/role but distinct threads. Under a point schema, 4 realizations, 2 threads,
  4 same-pattern-different-thread pairs.
- **Alternative decompositions.** On `relay_chain`, the same fabric yields 1 thread
  (`point_free`), 1 (`chain2_free`), 5 (`chain2_rooted`), 1 singleton realization
  (`chain2_typed_L0_L1`), 8 (`chain3_rooted`). Typing labels removes turnover
  entirely: whether data labels belong to the identity schema or are mutable
  payload changes identity. On `branch_merge`: 1, 1, 5, 8. Thus object/thread count
  is schema- and interface-indexed, not fabric-intrinsic.

### 2. Exact replacement injectivity facts

- `y_ambiguous`: out-degree 2 at `p` (non-functional successor, two automorphic
  options).
- `two_sources_one_sink`: in-degree 2 at `s` (non-injective replacement).
- `branch_merge`: both non-functional (outdeg 2) and non-injective (indeg 4).
- `relay_chain`: non-functional and non-injective, yet threads remain well defined
  because connected components ignore direction multiplicity; canonicity of
  *successor* still fails (T8 Prop. 3.2's uniqueness premise fails).

### 3. State-space repair injectivity and erratum

- **T8 printed witness erratum.** T8 §3.3 witness (i) says valid states `{00,11}`
  (or `{01,10}`), delete first bit → both records `?0`. Computation: deleting bit 0
  leaves records `0` vs `1` for both sets, so the record map is injective and exact
  repair is possible. The corrected two-state erasure is `{00,10}` (or `{01,11}`):
  bit-0 deletion collapses both to `?0`; exact restoration is impossible, while a
  canonical functional repair maps both to `00` (closure collapses to `{00}`).
  Stored in `results.state_space_repair.t8_witness_audit`; tested.
- `{000,111}`: exact for all damage masks of size `k ≤ 2`, fails at `k = 3`;
  exact repair closure stays `{000,111}`. `{00000,11111}`: exact for `k ≤ 4`, fails
  at `k = 5`. Even-parity 3-bit design set: exact for single deletion, fails at
  double deletion. This confirms Prop. 3.3's pigeonhole/data-processing content on
  corrected, independently checked witnesses.

### 4. Fabric-level damage, repair and repair closure

- **`redundant_repair`** (4 realizations after quotienting schema-symmetric
  embeddings; strict replacement edges `A0→B0`, `A1→B1`; 2 threads `[[0,1],[2,3]]`):
  - *one-arm damage* (8 realization-damage cases): 4 repair cases (`A0,A1` leaves;
    prime states `B0,B1` have no future), 4 exact-labelled-restoration cases, no
    ambiguous record across types (`L0` vs `L1` separated by the surviving parallel
    arm), strict repair reachability = threads. Exact type repair is identifiable
    although there are 4 record collisions within the same type/realization pair.
  - *all nonempty damage* including two-arm loss (12 cases): 8 repair cases, 8 exact
    labelled candidates exist, but **1 record `{s}` is shared by all four
    occurrences across types `L0` and `L1`** ⇒ no deterministic exact type repair
    (`exact_type_repair_identifiable = False`). Strict repair reachability collapses
    to one component of all 4 realizations, coarser than the 2 replacement threads:
    after catastrophic damage the record is erased and existential repair can cross
    lineages. Literal D4 reachability merges everything even for one-arm damage
    (boundary-only handover).
- **`relay_chain`**: 14/15 damage cases have a repair candidate; the only impossible
  case is `(e4,e5)` damaged at `e5` (maximal event, no future event). 0 cases can
  restore the same labelled type (labels unique); 4 ambiguous boundary records
  (each prefix `e0..e_i` shared across all `j>i`) ⇒ no exact type repair.
  Strict repair reachability components = 5 threads.
- **`fork_no_successor` rooted**: 2/2 repair cases possible (damage interior leaves
  boundary `a`; the parallel branch is a candidate), 1 ambiguous record across
  types, no exact labelled restoration. Strict repair reachability is 1 component
  while strict replacement threads are 2 — repair closure is coarser than turnover.
- **`terminal_chain`**: 1 case, **0 repair candidates**; impossible-repair control.

## Boundary findings for the program

1. **Literal T8 D4 is too weak when the boundary is a common lower bound.**
   Condition (iii) `supp(B) ⊆ ↑ supp(A)` is automatically satisfied through the
   shared boundary for any future realization, so replacement degrades toward
   "disjoint interiors above the boundary" (relay literal 40 edges, 5 threads;
   branch_merge 24 edges; redundant_repair literal 12 edges, one thread). The
   `strict_interior` condition (`B.interior ⊆ ↑ A.interior`) restores staged
   turnover and should be considered an explicit strengthening in Wave-3 theory.
2. **Thread identity conflates branching and merging.** Connected components of an
   arbitrary replacement relation identify `a`-branch and `c`-branch through `f`
   (`branch_merge`, size-5 thread) and two predecessors through one sink
   (`two_sources_one_sink`). Canonical lineage requires the anchored rigidity
   condition of T8 Prop. 3.2, not connected components alone.
3. **Repair closure is not turnover closure.** Under single-arm damage the surviving
   arm is a redundant record and strict repair reachability coincides with threads;
   under two-arm damage the bare boundary record is ambiguous and existential repair
   crosses threads (`redundant_repair`, `fork_no_successor`). Identifiability and
   existential candidate existence come apart exactly as Prop. 3.3 predicts.
4. **Overlap identity and replacement identity diverge both ways.** `fork_no_successor`
   gives overlap-without-replacement; `relay_chain` gives replacement-without-interior-
   overlap and an overlap component that merges all five boundary-indexed threads.
   `two_copies` gives pattern identity without thread identity. No single proxy is
   adequate.

## Literature / prior art checked

- **Internal primary definitions:** T8 `T8_objects_identity_replacement.md` D1–D6,
  Prop. 3.1–3.4, Criterion 4.2. The printed Prop. 3.3 witness (i) erratum is
  documented in `README.md` and `results.json`; the formal proposition stands with
  the corrected witness.
- **Doubrovinski, K. (2026).** *Individuality from information and intervention:
  lineages, separation and persistence in cellular automata.* arXiv:2611.29287
  (v1, 22 Nov 2026; abstract fetched from arxiv.org). Defines lineages as space-time
  regions determining each other up to a few bits under interventions; explicitly
  notes that two exact copies cannot be told apart by contents and are distinguished
  by causal relations; describes a genealogy with fission, fusion and reticulation
  and a directed bottleneck ultrametric/persistence filtration. This is close
  prior art for our copy/fusion/spurious-identity controls. We do not claim novelty
  for lineage/thread notions; our contribution is the exact finite poset carrier,
  the T8 erratum and the literal-vs-strict boundary.
- **Ignatov, B. (2025).** *Unremoved Continuity: A Resolution of the Ship of Theseus.*
  Zenodo, doi:10.5281/zenodo.17538399 (abstract/metadata fetched). Defines identity
  as undirected path-connectedness in a state graph whose edges have nonzero
  unremoved overlap. This is precisely the overlap-connectedness proxy tested here;
  our `fork_no_successor` and `relay_chain` witnesses show where it diverges from
  boundary-indexed replacement threads on a complete causal fabric.
- **Öztürkeri, C. & Johnson, C. G. (2014).** *Self-repair ability of evolved
  self-assembling systems in cellular automata.* GPEM 15:313–341,
  doi:10.1007/s10710-014-9216-2 (abstract read via Kent repository; qualitative
  anchor inherited from T8). Self-repair as reconfiguration to a defined normal
  state; used only as motivation, not as a formal definition.

No claim of novelty is made for replacement/thread/decomposition concepts or for
the repair-injectivity proposition; those are T8's. The concrete findings claimed as
this experiment's contribution are the exact enumerations, the T8 witness erratum,
the literal-D4 weakness with `strict_interior` comparison, and the repair-reachability
vs thread divergence.

## Residual risks

- Finite labelled posets only; no CA spacetime dynamics or asynchronous schedules.
- `strict_interior` is an experiment-side strengthening; T8 D4 is literal and its
  weakness should be resolved by the theory lane, not silently replaced.
- Realization deduplication collapses schema-automorphism-related embeddings fixing
  the boundary; counts depend on this declared equivalence.
- Free-label schemas treat labels as mutable data; typed schema variant shows the
  alternative, but no intrinsic choice between them is established.
- Literal vs strict replacement and repair are both reported; readers must not mix
  the two tables. All numbers are regenerated from `r4_repair.py`.
- The external literature was read at abstract/metadata level (Doubrovinski,
  Ignatov, Öztürkeri–Johnson); no theorem from them is load-bearing here.

## Manifest

- Added: `experiments/computation_as_spacetime/wave3/R4_repair/r4_repair.py`
- Added: `experiments/computation_as_spacetime/wave3/R4_repair/results.json`
- Added: `experiments/computation_as_spacetime/wave3/R4_repair/README.md`
- Added: `tests/test_wave3_r4_repair.py`
- Added: `notes/computation_as_spacetime/wave3/R4_repair_lineages.md`
- No other files modified; no commit.
