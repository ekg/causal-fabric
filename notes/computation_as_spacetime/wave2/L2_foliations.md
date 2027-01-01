# L2 — Foliations, linearizations and slice artifacts (Wave 2)

*Computation as Spacetime, Wave 2, lane L2. Strict timebox; executable artifact:*
`experiments/computation_as_spacetime/wave2/L2_foliations/` (`l2_foliations.py`,
`results.json`, `README.md`, `tests/test_l2_foliations.py`). *Run:*
`python3 experiments/computation_as_spacetime/wave2/L2_foliations/l2_foliations.py`;
`python3 -m pytest -q experiments/computation_as_spacetime/wave2/L2_foliations/tests`.

## Orientation record

1. **Question from `DIRECTION.md`.** The central question is what properties a causal
   fabric must have for coherent, extended, generative computation. This lane asks the
   representation-level part: when is a slicing/linearization/time evolution a genuine
   invariant of the fabric, and when is simultaneity, a slice state, or a slice-presented
   object merely a presentation choice? The direction explicitly warns against assuming a
   primitive global clock, foliation or advancing present; a slice dynamics is a
   specialization to be checked, not installed as the default.
2. **Alternatives, formulations, assumptions.** (a) *Time-first* synchronous global
   slices vs (b) *order-first* partial causal order with slice/linear-extension
   presentations vs (c) *fabric-first* event structures with conflict/alternatives, where
   a single actual history is a declared specialization (Wave-2 redirect 1). We adopt a
   finite conflict-free labelled poset `(E,<)` for the main enumeration, with one
   conflict boundary example `(E,<,#)`; this is an explicit scoping restriction, not a
   claim that all fabrics are conflict-free. "Strict layering" is a surjective
   order-preserving clock `tau:E→{0..k−1}`; it is weaker than a Bleybel–Zaiour foliation
   (no link-path requirement, no temporal/Cauchy condition) and stronger in no other
   direction, as explained in the README. "Cover-preserving" adds unit steps along covers.
   Retiming and subdivision are treated as changes of presentation, not of causal order.
3. **Advance / boundary / failure.** Advance: an exact, reproducible separation of
   invariant causal order from presentation-dependent simultaneity and slice counts, with
   explicit witnesses where a slice hides a genuine extended link or manufactures a
   spurious paired object, and where retiming/subdivision changes counts while preserving
   named invariants. Boundary: the N poset (maximal antichain not a cutset; hidden cover
   `x⋖y`), disjoint chains (synchronous paired object is a slicing artifact), conflict
   boundary (causally admissible antichain `{a,b}` with no consistent configuration), and
   unbounded antichain refinement of an event (homology jumps). Failure would be treating
   a single antichain/slice as a complete state, or simultaneity as intrinsic, without
   checking the full causal order and configuration family.
4. **Avoiding the checklist trap.** The count table (2–13 layerings etc.) is not the
   point; the load-bearing outputs are the distinctions and witnesses above. No scalar
   (number of slices, simultaneous pairs, event count, Betti number) is a proxy for
   generative organization or progress. The 25-minute scope is used to obtain exact
   finite counterexamples, not to claim necessity or novelty.
5. **Unresolved / redirect.** Full enumeration for conflict-bearing, disjunctive-cause
   and indefinite-order fabrics; infinite and locally finite fabrics (Bleybel–Zaiour's
   existence and temporal-foliation questions); whether every strict layering with link
   paths admits a slice-local dynamics without boundary memory; observer-bounded access
   to slices; and whether cover-preserving ranks carry computational meaning beyond the
   present examples. The findings support the Wave-2 emphasis on treating a single
   actual poset as a specialization and on distinguishing observed slice data from the
   complete causal fabric.

## Results (all exact; see `results.json` and tests)

**Enumerations.** For `diamond` (a<b,a<c,b<d,c<d): linear extensions 2, ideals 6,
strict layerings 3, cover-preserving 1. `n_poset` (x<a, b<y, x<y): 5 linear extensions,
8 ideals, 11 strict layerings, 1 cover-preserving. `two_chains` (a0<a1, b0<b1): 6 linear
extensions, 9 ideals, 13 strict layerings, 5 cover-preserving. In every example the
intersection of all linear extensions equals the causal order (recovery identity), no
comparable pair is simultaneous in any strict layering, and every strict layering refines
to linear extensions.

**Invariant causal order vs presentation-dependent simultaneity.** On `diamond`,
simultaneous pairs across strict layerings range over `{0,1}`, and `{b,c}` is forced
simultaneous only in the unique cover-preserving layering. Retiming
`tau_sync=(a:0,b:1,c:1,d:2)` vs `tau_seq=(a:0,b:1,c:2,d:3)` gives 3 vs 4 slices and 1 vs
0 simultaneous pairs with identical causal order and 2 linear extensions; a strictly
increasing reparameterization `2*tau_sync+5` gives the same foliation. On `two_chains`
three clocks give 2/3/4 slices and 2/1/0 simultaneous pairs with one causal order.
Cover-preserving foliations on `two_chains` also realize counts `{0,1,2}`: unit steps
along covers do not force cross-component simultaneity.

**Slice hides a genuine extended link.** In the N poset, `{a,b}` is a maximal antichain
and a layer of the strict layering `{x}|{a,b}|{y}`, but it is not a cutset: the maximal
chain `{x,y}` and cover `x⋖y` bypass it with level gap 2. The layering is a
Bleybel–Zaiour foliation (indeed linked via `x<a`, `b<y`, `x<y`) but fails their
temporal endpoint condition: inextendible chain `{b,y}` misses bottom slice `{x}`
(and `{x,a}` misses top `{y}`), even though `{x,y}` passes the internal slice `{a,b}`
with points on both sides. It is not cover-preserving; the
unique cover-preserving layering is `{b,x}|{a,y}`. This reproduces Bleybel–Zaiour's
four-point example; the enumeration and layer analysis are this experiment's.

**Spurious object/state.** (i) On `two_chains`, the synchronous cover-preserving
foliation `{a0,b0}|{a1,b1}` presents a persistent paired object though there are no
cross causal relations; the sequential cover-preserving foliation
`{a0}|{a1}|{b0}|{b1}` presents none. (ii) Conflict boundary `r<a, r<b, a#b`: ignoring
conflict yields 2 naive linear extensions and 3 strict layerings, one with slice
`{a,b}`; no configuration contains both, and the only maximal runs are `r,a` and `r,b`.
In conflict-free posets every strict-layering slice is a consistent cut (levels `≤i`
form a down-set), so the conflict example marks a necessary boundary condition for
slice-state arguments.

**Retiming/subdivision.** Retiming preserves causal order, ideal count, linear-extension
count and Betti numbers while changing slice and simultaneity counts. Subdividing `e` in
`antichain2` into a 2-chain changes events 2→3, linear extensions 2→3, height 1→2,
ideals 4→6, strict layerings 3→5, cover-preserving 3→4, while width (2), macro causal
order and β0 (2) stay fixed. Subdividing `b` in `v_poset` changes linear extensions 2→3,
height 2→3, ideals 5→7, strict layerings 3→5, while width 2, macro order and β0=1, β1=0
stay fixed. Refining a single event to a 2-antichain gives β0 1→2 and width 1→2: an
admissible finite conflict-free refinement that breaks order-complex homotopy, so bounded
chain refinement is the controlled case. Betti numbers are exact over Q and are a
cross-check only; the homotopy step is cited to the fiber lemma in Wave-1 E2.

## Primary-source evidence and qualifications

- **Bleybel and Zaiour**, *Foliations and automorphisms of causal sets*, Found. Phys. 48
  (2018) 456, arXiv:1508.01052v3, doi:10.1007/s10701-018-0157-0. Read primary HTML v3:
  Definition 2.1 (slice partition, direct slice link `S→T` iff `∃x∈S,y∈T` with `x≺ y`,
  finite path of links, linked and temporal foliations) and the §2 four-point example
  `x≺ a, b≺ y, x≺ y` where `{a,b}` is maximal antichain but `{x,y}` passes
  without meeting it. Also read the permeable-slice definition and the note that v3
  revises definitions and withdraws earlier temporal-existence claims. URL:
  https://arxiv.org/html/1508.01052v3 (Definition 2.1, PDF p. 3; §2 N-poset example).
- **Lamport**, *Time, Clocks, and the Ordering of Events in a Distributed System*,
  Comm. ACM 21(7) (1978) 558–565, doi:10.1145/359545.359563. Happened-before order,
  Clock Condition, and the statement that only the partial order is uniquely determined
  while any extending total order is realizable by clocks (pp. 559–561). Verified against
  the indexed primary PDF text; the linear-extension recovery identity itself is proved
  in this experiment (`intersection_of_linear_extensions`).
- **Chandy and Lamport**, *Distributed Snapshots*, ACM TOCS 3(1) (1985) 63–75: reference
  point for inconsistent cuts manufacturing extra tokens; used as context only (also
  Wave-1 E1). The conflict boundary here is a finite event-structure construction, not a
  reproduction of their token trace.

No novelty is claimed for the N-poset example (Bleybel–Zaiour), the elementary
poset/trace facts (Lamport), or the enumeration counts. No physical, quantum-gravity or
agency claim is made. Ambiguity in Bleybel–Zaiour's "x not≤ y" in the search snippet was
resolved by reading the primary HTML (link means `x≺ y`); we did not rely on snippets.
