# R4 — Damage, Repair, Replacement Lineages and Extended-Object Identity

*Wave 3, Computation as Spacetime laboratory. Exact finite experiment; pure Python
standard library; running `r4_repair.py` regenerates `results.json`.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question.** What must a causal fabric possess for coherent, extended,
   generative computation to exist? R4 attacks the object-level part: when is an
   extended object's identity a structural continuity across damage, repair and
   replacement rather than an instantaneous state or shared-event identity? Which
   replacement/repair closures are forced, and where do threads, copies and spurious
   identities diverge?
2. **Alternatives tested, not assumed.** (i) identity as event/support identity
   (same snapshot); (ii) identity as overlap-connectedness of states (UCP-style);
   (iii) identity as equality of labelled pattern/type (copies are "the same");
   (iv) identity as connected component of the replacement graph through a declared
   interface (T8 D4 thread); (v) identity as repair reachability; (vi) identity as
   fabric automorphism orbit / role (fabric-indistinguishable). All six are computed
   on the same realizations and their disagreements counted.
3. **Advance / boundary / failure.** Advance: exact finite lineaging/thread graphs,
   exact damage-record injectivity and repair-closure cases, and explicit boundaries
   where literal T8 D4 replacement is too weak, where repair reachability is coarser
   than turnover threads, and where copies are same-pattern but distinct threads.
   Boundary: the printed T8 Prop. 3.3 finite witness is incorrect (see below) and is
   replaced by a checked witness. Failure would be installing a supplied object
   identification, slicing or object label as intrinsic; the experiment instead
   computes several identity criteria and reports divergence.
4. **Avoiding proxy progress.** No theorem/example count is progress. The load is
   carried by exact definitions, exhaustive finite enumerations, and controls where
   repair must fail or identity must be spurious. No single score is maximized.
5. **Unresolved / redirection.** All fabrics are finite labelled posets; no CA
   spacetime dynamics is simulated here. Whether a non-supplied schema/scale can be
   selected intrinsically remains open (T8 open problem). Damage is declared at the
   event-support level; labels are treated as data payload under a free-label schema,
   which is a modelling choice and is varied explicitly (`chain2_typed_L0_L1`).

## Files

- `r4_repair.py` — the entire experiment; writes `results.json`.
- `results.json` — exhaustive exact outputs.
- `tests/test_wave3_r4_repair.py` — independent validation of committed results and
  recomputation of key counts.

## Carrier

Finite complete labelled causal fabrics (posets): events with labels and a
reflexive-transitive causal order; **no global time, slices, coordinates or update
schedule are used in any definition**. A schema `O` is a finite labelled poset with
a declared boundary `∂O` (and optional label variable groups). A realization is an
induced labelled order embedding. Realizations related by a schema automorphism
fixing the boundary are identified as one node (relevant for the symmetric V
schema).

**Replacement step** `A ⇒ B` through `∂O` (T8 D4):
(i) the boundary is handed over identically (`A|∂ = B|∂`);
(ii) interiors are disjoint;
(iii) `supp(B) ⊆ ↑ supp(A)` (causal future).

The **literal** condition (iii) is often satisfied through the shared boundary alone
whenever the boundary is a common lower bound; this makes many disjoint realizations
mutually replaceable. We therefore compute both:
- `literal` — exactly T8 D4;
- `strict_interior` — additionally `B.interior ⊆ ↑ A.interior` whenever `A` has an
  interior. `strict_interior` is the primary lineage notion below; literal counts
  are reported alongside as a boundary finding.

**Threads** are connected components of the replacement graph (undirected).
**Identity proxies** are computed on the same realizations: identical support,
overlapping support, identical canonical labelled type (pattern), and fabric
automorphism orbits.

## Fabrics (all small enough for exhaustive enumeration)

| fabric | events/order | purpose |
|---|---|---|
| `relay_chain` | total order `e0<...<e5`, distinct labels `L_i` | turnover through a persistent boundary; exact state labels unique |
| `fork_no_successor` | `a<b`, `a<c`, `b∥c` | overlap without replacement (symbol ∨ shape) |
| `branch_merge` | `a<b<d<f`, `a<c<e<f`, no cross `b∥c`, `d∥e` | branching and merging lineages; non-functional and non-injective replacement |
| `y_ambiguous` | `p<q`, `p<r`, `q∥r` | two automorphic successors, successor ambiguity |
| `two_sources_one_sink` | `q<s`, `r<s`, `q∥r` | two predecessors merge into one future event |
| `two_copies` | `a<b` and `c<d`, no cross relations | two identical copies, automorphism swaps them |
| `terminal_chain` | `a<b` | damaged terminal object has no future repair |
| `redundant_repair` | shared boundary `s`; per state `j∈{0,1}` parallel arms `a_j,b_j` (label `L_j`) and parallel future copies `a'_j,b'_j` above both arms | single-arm damage leaves a surviving identical arm as record; two-arm damage erases it |

## Exact findings

### Replacement, threads and identity proxies

- **`relay_chain`** (`chain2_rooted`): 15 realizations `(e_i,e_j)`, strict edges 20,
  **5 threads with sizes `[5,4,3,2,1]`**, one per handed-over boundary event.
  `out_degree_max = in_degree_max = 4`, so replacement is neither functional nor
  injective. 20 same-thread pairs have distinct supports and disjoint interiors
  (turnover without shared non-boundary events). The overlap partition has a
  **single component** (`overlap_partition = [[0..14]]`): UCP-style overlap connects
  states with different boundaries and therefore different threads. Literal D4 has
  40 edges (bidirectional turnover through the boundary) but still 5 threads.
- **`branch_merge`** (`chain2_rooted`): 11 realizations, strict edges 8,
  **5 threads `[5,2,2,1,1]`**, `out_degree_max = 2`, `in_degree_max = 4`,
  replacement not functional and not injective. The size-5 thread contains both
  incomparable initial branches and the common successor `f`; a connected-component
  thread therefore identifies both branches with one object. Literal D4 has 24 edges,
  still 5 threads.
- **`fork_no_successor`**: with boundary-free `chain2_free`, 2 realizations sharing
  event `a`, **0 replacement edges, 2 threads, overlap partition 1 component**
  (`overlap_but_different_thread = 1`): overlap identity is strictly coarser than
  replacement identity. With `chain2_rooted`, strict has 2 threads while literal D4
  connects the two branches through the shared boundary (1 thread).
- **`y_ambiguous`** (`point_free`): 3 realizations, edges `p→q`, `p→r`, one thread,
  `out_degree_max = 2`; `|Aut| = 2` swapping `q,r`; automorphism orbits `[1,2]`.
  The two successor realizations are fabric-indistinguishable; no structural
  predicate selects one.
- **`two_sources_one_sink`** (`point_free`): edges `q→s`, `r→s`, one thread,
  `in_degree_max = 2` at `s`; `|Aut| = 2` swapping `q,r`; orbits `[[0,1],[2]]`.
  Two predecessors merge into one future event; the thread loses predecessor
  distinctness.
- **`two_copies`** (`chain2_rooted`): 2 realizations, **0 edges, 2 threads**;
  `|Aut| = 2` and one realization orbit `[[0,1]]`; `same_pattern_but_different_thread
  = 1`. Copies are the same pattern/role but distinct threads. Under `point_free`,
  4 realizations, 2 threads `[2,2]`, 4 same-pattern-different-thread pairs.

### Alternative decompositions of one fabric

Thread counts depend on the declared schema/interface (table in
`results.alternative_decompositions`):

| fabric | `point_free` | `chain2_free` | `chain2_rooted` | `chain2_typed_L0_L1` | `chain3_rooted` |
|---|---|---|---|---|---|
| `relay_chain` | 1 | 1 | 5 | 1 (only 1 realization) | 8 |
| `branch_merge` | 1 | 1 | 5 | — | 8 |
| `two_copies` | 2 | 2 | 2 | — | — |
| `two_sources_one_sink` | 1 | 2 | — | — | — |

Typing the labels (`chain2_typed_L0_L1`) leaves a single realization on the relay
chain and no turnover: whether data labels are part of the identity schema or a
mutable payload changes the lineage from 5 threads to 1 singleton.

### Exact state-space repair (damage-record injectivity)

Exact restoration requires the damage-record map to be injective on the design set
(T8 Prop. 3.3). Computed cases:

| design set | damage | result |
|---|---|---|
| `{00,11}` printed T8 witness, delete bit 0 | records `0`,`1` | **injective** (does *not* collapse) |
| `{01,10}` printed T8 witness, delete bit 0 | records `1`,`0` | **injective** (does *not* collapse) |
| `{00,10}` corrected witness, delete bit 0 | records `0`,`0` | collision; exact impossible; functional closure collapses to `{00}` |
| `{000,111}` repetition | all masks of size `k` | exact for `k ≤ 2`; fails at `k = 3`; max exact `k = 2` |
| `{00000,11111}` repetition | all masks of size `k` | exact for `k ≤ 4`; fails at `k = 5` |
| even-parity 3-bit | all masks of size `k` | exact for `k = 1`; fails at `k = 2` |

**Erratum recorded.** T8 §3.3 witness (i) states that `{00,11}` (or `{01,10}`) with
the first bit deleted yields record `?0` for both. In fact deleting bit 0 leaves
`0` vs `1` in both sets, so the printed witness is injective; the corrected
two-state erasure witness is `{00,10}` (or `{01,11}`). This is recorded in
`results.state_space_repair.t8_witness_audit` and tested.

### Fabric-level damage, repair and closure

Damage excludes the selected interior event(s) from reuse. The observer record is
the labelled causal past of the surviving support. Repair candidates are future
realizations sharing the surviving boundary, with interiors disjoint from the
surviving support and from the damaged events, under `strict_interior` when a
surviving interior exists (otherwise future of the surviving boundary).

- **`relay_chain`**: 15 realization-damage cases, 14 repair candidates exist; the
  single impossible case is `(e4,e5)` damaged at `e5` (no future event). 0 cases can
  restore the same labelled type because labels are unique. 4 ambiguous records
  (boundary prefixes `e0..e_i`, each shared by all `j>i`) ⇒ no deterministic exact
  type repair; functional replacement always changes state. Strict repair
  reachability components = threads (5).
- **`redundant_repair`** (`V_rooted_same_label`; 4 realizations after identifying
  schema-symmetric embeddings; strict edges `A0→B0`, `A1→B1`; 2 threads):
  - *one-event damage*: 8 cases, 4 repair cases (only undamaged leaf states `A0,A1`;
    prime states have no future), **no ambiguous record across types**, exact
    labelled restoration exists in all 4 leaf cases, strict repair reachability =
    threads `[[0,1],[2,3]]`. The surviving parallel arm is a record that separates
    `L0` from `L1`. Literal D4 repair reachability merges all 4 (boundary-only
    handover).
  - *all nonempty damage* (includes two-arm damage): 12 cases, 8 repair cases,
    8 exact labelled restoration cases, but **1 ambiguous record** — the bare
    boundary `{s}` shared by `L0` and `L1` originals (4 occurrences) — so
    `exact_type_repair_identifiable = False`. Strict repair reachability becomes
    **one component of all 4 realizations**, coarser than the 2 replacement threads:
    catastrophic damage erases the record and lets repair cross lineages.
- **`fork_no_successor`** (`chain2_rooted`): 2 cases, repair possible in both
  (damage interior leaves boundary `a`; the parallel branch is an eligible repair
  candidate), 1 ambiguous record across types, no exact labelled restoration.
  Strict repair reachability = 1 component while strict replacement threads = 2.
- **`terminal_chain`**: 1 case, **0 repair candidates**, exact identifiable
  vacuously; impossible-repair control.

## Controls

- Impossible repair: `{00,10}` erasure and `terminal_chain`; relay terminal state
  `(e4,e5)`.
- Erased-record ambiguity: `{000,111}` at `k=3`; bare boundary in
  `redundant_repair` two-arm damage; relay boundary prefixes.
- Copies / spurious identity: `two_copies` same-pattern different-thread; Y-poset
  automorphic successor ambiguity; `two_sources_one_sink` many-to-one successor;
  `branch_merge` thread merging two initial branches.
- Proxy divergence: overlap vs replacement (`fork_no_successor`; relay overlap
  one component vs 5 threads); event/support identity vs turnover (relay 20
  same-thread disjoint-interior pairs).

## Limitations

Finite posets only; no CA spacetime or asynchronous rule dynamics; schema family,
interface, scale and damage class are supplied (T8's open problems remain).
`strict_interior` is an addition motivated by the literal-D4 boundary weakness, not
a claim about T8's intent. Label-free schemas treat labels as data; the typed variant
shows the boundary. No physical, quantum or agentive claim is made.

## Run and validate

```bash
cd experiments/computation_as_spacetime/wave3/R4_repair
python3 r4_repair.py
python3 -m pytest ../../../../tests/test_wave3_r4_repair.py -q
```

## Primary/prior-art notes

- T8 `notes/computation_as_spacetime/wave2/T8_objects_identity_replacement.md`:
  D1–D6, Prop. 3.1–3.4, Criterion 4.2 — the definitions implemented here; the
  printed Prop. 3.3 witness (i) erratum is documented above.
- Doubrovinski (2026), *Individuality from information and intervention: lineages,
  separation and persistence in cellular automata*, arXiv:2611.29287 [abstract read
  via arXiv]. Defines lineages as space-time regions linked by intervention/contents,
  explicitly notes exact copies are distinguished only by causal relations, and
  models genealogy with fission, fusion and reticulation. Adjacent prior art for the
  copy/branch controls; no novelty claim for thread/lineage notions here.
- Ignatov (2025), *Unremoved Continuity: A Resolution of the Ship of Theseus*,
  doi:10.5281/zenodo.17538399 [abstract/metadata read]. Formalises identity as
  undirected path-connectedness of an overlap graph of assembled states. This is
  the "overlap identity" proxy used as a control; the poset experiment shows where
  overlap-connectedness and boundary-indexed replacement threads disagree.
- Öztürkeri & Johnson (2014), *Self-repair ability of evolved self-assembling
  systems in cellular automata*, GPEM 15:313–341 [abstract read; qualitative anchor
  via T8]. Defines self-repair as reconfiguration to a defined normal state.
