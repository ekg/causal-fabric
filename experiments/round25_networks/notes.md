# Round-25 causal networks without a distinguished common source

We model independently advancing commitment-bounded nodes as finite event
systems: each node has a local pass/commitment chain, message send/recv edges
give cross-node causal prerequisites, and causal order is the transitive
closure.  There is no global clock or common source index.  Local pass counts
remain derived coordinates only.

## Invariance, refinement and observation charging

- Independent events commute: two linear extensions of `{A0,B0} -> C` give the
  same causal trace multiset/behavior while raw linear-order presentation
  differs.
- Refining an event into a chain preserves reachability among declared
  primitive events but changes raw event count and height; raw height is not an
  intrinsic invariant without declared refinement/valuation structure.
- Coarse-graining that collapses distinct primitive labels can collapse trace
  behavior; admissible coarse-graining must declare its observation map.
- If occurrence, ordering, silence, multiplicity or scheduling is observable,
  it must be included in the observation alphabet and charged.  In the
  two-independent-sources example, an uncharged arrival-order bit doubles the
  observable trace classes (8 vs 4); charging it costs one explicit bit and
  removes the hidden channel.

## Cut specialization and frontier

When a causal cut contains a declared common-source commitment chain of length
`D` with `q^2` independent states, the memory/capacity theorem applies locally
at that cut (`q^(2D)` histories, stream bound `(q+1)q^D`).  Without such a cut
there is no canonical `q,D` and no universal numeric capacity law; the general
asynchronous problem is a research frontier, with cut residual equivalence and
charged observation alphabets as the operational interface.

Round-25 additionally gives general intrinsic geometry/foliation invariants, a complete charged-observation program, the cut-residual capacity replacement law with scalable independent-source product synthesis, and payload-carrying send-before-receive DAGs; details in core/general_theory.py and claims R25NET-08..11.
