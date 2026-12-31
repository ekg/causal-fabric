# Stage 2 Assumptions

Governing vision `DIRECTION.md`; Stage-2 orientation `orientation.md`.

- **A1 Finite exact worlds:** Stage-2 uses Stage-1 `core.py` finite asynchronous
  local-event semantics (one-site writes, finite words, exact event costs, no
  primitive global clock). Stage-1 frozen files are imported but not modified.
- **A2 Policy classes:** common open-loop word = one word restoring all states
  in S; state-feedback policy = deterministic word function of damaged state;
  observation policy = deterministic word function of declared observation of
  damaged state; hidden-label policy = function of damaged state plus original
  class label. Common-word existence is exact via finite product-state BFS over
  all finite words (no length cap). Policy-class results are finite exact
  classifications, not an all-policy theorem.
- **A3 Scaling formulas:** directed ring `d_k(j)=min(j,1+((j-k) mod n))` for
  j>0, d(0)=0, k=floor(n/2); all-pairs formula uses shortest clockwise vs
  0-shortcut routes. Star hub source distances all 1 (sum n-1), leaf1 base
  2n-3/shortcut 2n-4/delta1, diameter2. Formulas verified against exact BFS for
  n=4,6,8,10 source/star and n=4,6,8 all-pairs; arithmetic evaluated n<=64.
  Infinite-state extension is open/scoped and requires extra assumptions.
- **A4 Interface ladder:** restricted signal interface excludes `short_forward`;
  full interface includes all actions including `short_forward`/install/remove;
  flag reading reads all signal + flag sites. Interface equivalence is exact
  finite product bisimulation over all finite words. Restricted interface is a
  declared control, not a claim that geometry is inherently unobservable.
- **A5 No physical claims:** none of the Stage-2 results imply physical
  curvature, Lorentzian dimension, quantum reconstruction, gravity, agency, or
  evolutionary selection; all physical/quantum/gravity lifts remain unclaimed.
- **A6 Preservation:** Stage-1 frozen stage files remain byte-identical; living
  docs may change; Stage-1 manifest changes only living-doc file_hashes entries
  (verified by Stage-2 checker) so Stage-1 checker remains PASS. Stage-1
  retention/correspondence theorems have no axioms; Stage-1 resource theorems
  use standard Mathlib axioms; Stage-2 theorems no axioms.
