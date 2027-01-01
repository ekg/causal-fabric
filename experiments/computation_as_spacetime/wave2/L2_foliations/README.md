# L2 — Foliations and linearizations of small asynchronous event fabrics

*Computation as Spacetime, Wave 2, lane L2.* Self-contained exact finite experiment.
Reads `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md` (orientation in the
wave-2 note); uses only the Python standard library.

## Files

- `l2_foliations.py` — definitions, exact enumerators, order-complex Betti numbers,
  subdivision, conflict-boundary example, and the script that writes `results.json`.
- `results.json` — complete deterministic output.
- `tests/test_l2_foliations.py` — 8 exact tests (counts, invariants, witnesses, rebuild).
- `notes/computation_as_spacetime/wave2/L2_foliations.md` — research note.

Run:

```bash
python3 experiments/computation_as_spacetime/wave2/L2_foliations/l2_foliations.py
python3 -m pytest -q experiments/computation_as_spacetime/wave2/L2_foliations/tests
```

## Definitions used

A **conflict-free finite event fabric** is a labelled poset `P=(E,<)`.
A **linear extension** is a total order extending `<`.
A **strict layering** (antichain-slice foliation) is a surjection `tau:E→{0,...,k-1}`
with `x<y ⇒ tau(x)<tau(y)`. Its nonempty fibres are antichains; the ordered partition
is the foliation. A **cover-preserving layering** additionally satisfies
`tau(y)=tau(x)+1` for every cover `x⋖y`. A **maximal antichain** is inclusion-maximal;
a **cutset** is a maximal antichain meeting every maximal chain.

Relation to Bleybel–Zaiour's definition: a foliation in their Definition 2.1 is a
partition into antichains indexed by a total order such that for `i<j` there is a
finite path of direct slice links and no comparison points backwards. "No backwards
comparison" forces `x<y ⇒ level(x)<level(y)`, so every Bleybel–Zaiour foliation is a
strict layering here; our strict layerings add no link-path requirement (for example
the sequential layering of two disjoint chains is strict but not a link-path
foliation), and we impose no temporal/Cauchy condition (Definition 2.1(iv)). The
cover-preserving condition is an extra unit-step condition not taken from that paper.

## Exact enumerations

| fabric | events | maximal chains | height | width | ideals | linear ext. | strict layerings | cover-pres. | β(Q) |
|---|---|---|---|---|---|---|---|---|---|
| `diamond` | 4 | 2 | 3 | 2 | 6 | 2 | 3 | 1 | β0=1 |
| `n_poset` | 4 | 3 | 2 | 2 | 8 | 5 | 11 | 1 | β0=1 |
| `two_chains` | 4 | 2 | 2 | 2 | 9 | 6 | 13 | 5 | β0=2 |
| `v_poset` | 3 | 2 | 2 | 2 | 5 | 2 | 3 | 1 | β0=1 |
| `antichain2` | 2 | 1 | 1 | 2 | 4 | 2 | 3 | 3 | β0=2 |
| `single_event` | 1 | 1 | 1 | 1 | 2 | 1 | 1 | 1 | β0=1 |

Every linear-extension family recovers the causal order by intersection; no comparable
pair is simultaneous in any strict layering; every strict layering refines to linear
extensions; cover-preserving layerings are a subset of strict layerings (all checked
in `results.json/checks`).

## Main findings

1. **Causal order is invariant; simultaneity is presentation-dependent.**
   On `diamond`, strict layerings number 3 with `{b,c}` simultaneous in one and split
   in the other two; simultaneous-pair counts range over `{0,1}`. Retiming clocks
   `tau_sync=(a:0,b:1,c:1,d:2)` and `tau_seq=(a:0,b:1,c:2,d:3)` give 3 vs 4 slices and
   1 vs 0 simultaneous pairs, while causal order, 2 linear extensions, 6 ideals and
   homology are unchanged. `tau_sync` and its strictly increasing reparameterization
   `2*tau_sync+5` induce the same foliation. On `two_chains`, three clocks give 2, 3, 4
   slices and 2, 1, 0 simultaneous pairs, all with the same causal order (6 linear
   extensions, 9 ideals, β0=2).
   Even cover-preserving foliations have simultaneous-pair counts `{0,1,2}` on
   `two_chains`: unit steps along covers do not fix cross-component simultaneity.

2. **A slice can hide a genuine extended link.** In the N poset
   `x<a, b<y, x<y`, the maximal antichain `{a,b}` occurs as the middle slice of the
   strict layering `{x}|{a,b}|{y}`, but it is not a cutset: the maximal chain `x<y`
   and its cover `x⋖y` bypass it (level gap 2). Reading `{a,b}` as a complete present
   hides the irreducible direct dependence `x→y`. This layering is a Bleybel–Zaiour
   foliation (and linked) but fails their temporal endpoint condition: the
   inextendible chain `{b,y}` misses bottom slice `{x}` (and `{x,a}` misses top
   `{y}`), although the internal slice `{a,b}` is passed with points of `{x,y}` on
   both sides. It is not cover-preserving; the unique cover-preserving layering is
   `{b,x}|{a,y}`.

3. **A slice can suggest a spurious object or state.**
   - On two disjoint chains `a0<a1`, `b0<b1` with no cross relations, the synchronous
     cover-preserving foliation `{a0,b0}|{a1,b1}` presents a persistent paired object.
     The sequential cover-preserving foliation `{a0}|{a1}|{b0}|{b1}` presents none.
     The pairing is a slicing artifact, not a causal substructure.
   - Conflict boundary (`r<a, r<b, a#b`): ignoring conflict yields 2 naive linear
     extensions and 3 naive strict layerings, one with slice `{a,b}`; no configuration
     contains both `a` and `b`. With conflict, the only maximal runs are `r,a` and
     `r,b`. A causally admissible antichain need not be a consistent state once
     conflict is present. (For conflict-free posets every strict-layering slice is a
     consistent cut, because the levels `≤i` form a down-set.)

4. **Subdivision changes counts while preserving specified invariants.**
   - `antichain2` `{e,x}` → subdivide `e` into a 2-chain: events 2→3, constant
     linear extensions 2→3, height 1→2, ideals 4→6, strict layerings 3→5,
     cover-preserving 3→4; width stays 2, macro causal order is preserved, and
     order-complex Betti numbers stay β0=2.
   - `v_poset` with `b` refined to `b0<b1`: linear extensions 2→3, height 2→3,
     ideals 5→7, strict layerings 3→5, cover-preserving 1→1; width 2, macro order,
     and β0=1, β1=0 are preserved.
   - `single_event` → 2-chain: events 1→2, ideals 2→3, height 1→2; width 1 and
     β0=1 preserved.
   - Boundary: refining a single event to a 2-antichain is an admissible finite
     conflict-free refinement but sends β0 1→2 and width 1→2, breaking the order-complex
     homotopy. Bounded chain refinement is the controlled case (E2, order-complex fiber
     lemma).

## Reconstruction and limits

All counts are exact finite enumerations (no sampling, no floats); `tests` rebuild
`results.json` and assert exact values. Order-complex Betti numbers over Q are computed
by exact Fraction Gaussian elimination as a cross-check; a Betti match is weaker than a
proof of homotopy equivalence, so the bounded-subdivision homotopy claim is cited to the
fiber lemma in Wave-1 E2 rather than established by the table alone. The main
enumeration is conflict-free (posets); conflict, disjunctive causation, indefinite order
and infinite/local-finiteness questions are scoped out except for the single conflict
boundary example. No novelty is claimed for the N-poset example (it is Bleybel–Zaiour's)
or for the elementary enumerations.

## Primary-source evidence

- A. Bleybel and A. Zaiour, *Foliations and automorphisms of causal sets*, Found. Phys.
  **48** (2018) 456, arXiv:1508.01052v3, doi:10.1007/s10701-018-0157-0. Read:
  Definition 2.1 (slices, direct slice link, linked and temporal foliations) and the
  four-point `x≺a, b≺y, x≺y` example showing `{a,b}` is a maximal antichain bypassed by
  the inextendible chain `{x,y}`, §2; also the "permeable spacelike slice" definition.
  https://arxiv.org/html/1508.01052v3 (PDF page 3 for Definition 2.1; abstract notes v3
  withdraws earlier temporal-existence claims).
- L. Lamport, *Time, Clocks, and the Ordering of Events in a Distributed System*,
  Comm. ACM **21**(7) (1978) 558–565, doi:10.1145/359545.359563. Happened-before partial
  order and the statement that only the partial ordering is uniquely determined by the
  system of events (pp. 559–561); any total order extending it is realizable by logical
  clocks. Verified against the primary PDF text indexed at
  https://web.stanford.edu/class/archive/cs/cs240/cs240.1076/readings/lamport.pdf.
- K. M. Chandy and L. Lamport, *Distributed Snapshots: Determining Global States of
  Distributed Systems*, ACM Trans. Comput. Syst. **3**(1) (1985) 63–75: inconsistent
  cuts/manufactured token counts motivate the conflict-boundary contrast; cited as
  context (also in Wave-1 E1), not used as a proof in this note.

*Labels: exact counts and examples are derived by this experiment unless attributed;
literature claims are cited to the sections above; no physical, quantum-gravity or
novelty claim is made.*
