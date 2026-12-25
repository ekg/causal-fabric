# The Inverse Theory of Necessary Organization

## Abstract

This foundational manuscript records the inverse reconstruction programme
motivated by the Round-25 memory theorem and the Round-26 vacuity repair.  Time
and phase are derived local coordinates; causal intervals and boundary
residuals are the primitive objects for distributed organization.  At an
extremal resource boundary, external behavior forces state cardinality and
transition path counts (`A^D=J`) but allows inequivalent labeled internal
dynamics (cumulative-recoding counterexample).  Finite causal intervals compose
transfer relations by matrix multiplication, independent source chains produce
product residual profiles, and representation choice changes interval height
and volume; geometry claims must therefore be representation-scoped.

## 1. Endogenous causal cuts and intervals

A causal network consists of local commitment/pass chains and message
production/consumption edges, with no global clock, universal present or
external scheduler.  A cut is a downset, its maximal frontier is an antichain,
and a causal interval is an ordered pair of boundary cuts with admissible
internal histories.  For finite boundary states `s,t`, define transfer count
`T_I(s,t)` as the number of distinct admissible internal histories realizing
the boundary transition; exchange of independent events does not create a new
history unless distinguished in the declared observation alphabet.  Serial
concatenation of intervals composes transfer relations by exact matrix
multiplication (`round26_lab`).  At an extremal common-source cut with D local
commitments the residual classes number `q^(2D)`; two independent binary D=1
chains yield `4×4=16` product residual classes and require at least
`ceil(log_2 16)=4` communication bits if all classes must be transported.
This boundary-profile law replaces a universal numeric capacity law without a
declared source/cut structure.

## 2. Inverse reconstruction hierarchy

The levels examined are: (1) state cardinality; (2) reachable-state
cardinalities; (3) transition incidence/path counts; (4) unlabeled transition
graph; (5) labeled transition system; (6) residual partition; (7) algebraic
structure; (8) internal causal dependency order; (9) spatial geometry.  At
exact saturation, levels 1 and 3 are determined: `|State|=q^(2D)` and
`A^D=J`, formalized in `CausalRigidity`.  Level 5 is not unique: the cumulative
recoding and the shift register have the same state count and incidence matrix
but are not conjugate under fixed original-input relabeling; state-dependent
input-edge relabeling restores equivalence, while synchronizability differs.
Level 6 residual classes distinguish all four binary D=1 states in the exact
lab; levels 7–9 require additional declared structure and are explicitly
scoped research directions.  Resource costs of any recoding are accounted for
rather than quotiented away.

## 3. Geometry and representation

For finite causal posets, height and directed interval volume are exact derived
quantities.  The diamond and its chain refinement represent the same boundary
interaction but have heights 3 and 4 respectively; residual-memory growth along
a common source chain is exactly `q^(2D)` on binary D=0..4.  Thus necessary
geometry is meaningful only after declaring the allowed causal presentation
and refinement/coarsening structure.  No claim of physical-spacetime emergence
is made.

## 4. Operational Cadence relation

The actual pinned `cadence-lean` snapshot remains clean and hashed; Round-25
actual-step/run/commitment/message-flow bridge is preserved as historical
foundation.  Round-26 causal intervals use the same commitment-bounded local
semantics: messages are produced and consumed at events, local passes derive
positions on local chains, and no external clock is introduced.  Extending the
finite transfer relation to general asynchronous liveness/fairness and variable
causal widths remains a research frontier.

## 5. Formal status and open directions

Established: historical vacuity impossibility and retraction; inhabited
finite-slice model and nonstationary memory bound; all-state history bijection
and `A^D=J`; cumulative-recoding counterexample; exact projective prefix and
N=4 transition-graph enumerations; resource counterexample; finite interval
composition; inverse reconstruction first levels.  Open: general nonlinear
prefix/resource/transition classifications, full finite-mixing central-groupoid
classification, arbitrary nonlinear labeled-system reconstruction, infinite
distributed liveness and full intrinsic geometry.  All exact bounded results
are certified in the executable laboratory; no priority, physical-spacetime,
biological or agency claim is made.


## 6. Formal models and exact transfer results

**Definition 6.1 (causal network, cut, frontier).**  A finite causal network
consists of local event chains (each node's commitments in local pass order)
and message edges from a producer event to a consumer event, with no global
clock or scheduler.  The causal partial order is the transitive closure of
local and message edges.  A cut is a downset; its maximal frontier is the set
of maximal events of the cut.

**Definition 6.2 (interval transfer relation).**  For a finite state set `B`,
an interval transfer relation is a matrix `T : B × B -> Nat` whose entry counts
distinct admissible internal histories between boundary states.  Serial
intervals compose by matrix multiplication
`(T1 * T2)[s,u] = sum_t T1[s,t] * T2[t,u]`; independent parallel components
compose by Kronecker/tensor product.  On the downset graph of a causal poset,
the interval path count from cut C to cut D counts maximal chains of downsets
and composes by splitting at all intermediate cuts of a fixed cardinality.

**Theorem 6.3 (interval product and boundary residual profile).**  For the
single-chain `q=2,D=2` boundary with 16 histories, the one-interval transition
matrix has row degree `q^2=4` and its exact square is `J_16`.  Two independent
D=1 binary chains have four single-chain boundary classes; their tensor
transfer has 16 product classes and satisfies the square entry value
`4*4=16`.  If all residual classes must be distinguished across the boundary,
any injective q-ary observation requires `ceil(log_2 16)=4` communication
bits.  This is a boundary-profile replacement for a common-source numeric law,
not a universal asynchronous capacity formula.  Exact matrices and their
multiplication are recorded by `causal_interval_transfer` in the Round-26 lab.

**Theorem 6.4 (actual Cadence two-node interval audit).**  Starting from the
actual Round-25 mirrored Cadence `step`/`run` two-node traces with delivered
payloads, the induced global causal DAG has 8 events (two local chains and two
message edges).  It has 40 linear extensions, one commutation trace class under
adjacent swaps of incomparable events, 19 order-ideal downsets (computed by
the predecessor-closed cutoff test), 19 realizable boundary pass-count states,
and 40 interval path counts from empty to full.  Every frontier is checked to
be an antichain covering its cut, and an explicit non-downset cut {5} is
rejected.  Decomposing the path count at cuts of fixed size 3 reproduces
40 exactly; message send-before-receive holds in every extension with causal
distances `[1,1]`; splitting the first event into a two-event chain preserves
primitive reachability among original events while increasing poset height
from 4 to 5.  This is a finite actual-Cadence construction, not an infinite
liveness theorem.

## 7. Inverse reconstruction hierarchy: detailed status

1. **State count:** determined at saturation: `|State|=q^(2D)` by history-state
   bijection (`CausalRigidity`, `CausalOperationalCollision`).
2. **Reachable-state cardinalities:** at equality every state is reached by a
   unique length-D history from any start state; the phase slice in the
   reachable-slice model has cardinal at least `q^(2D)` and exactly `q^(2D)` at
   equality constructions.
3. **Transition incidence counts:** the matrix `A` satisfies `A^D=J` (Lean);
   for D=1 binary it is forced to `J_4`; for general D, `A^D=J` is forced but
   multiple matrices with that power may exist (indeed the classical central-
   groupoid literature studies `A^2=J_N`), so uniqueness of `A` itself is not
   claimed beyond the declared D=1 case.
4. **Unlabeled transition graph:** constrained by the walk-count identity;
   for N=4 binary there is one isomorphism orbit; for larger N the central-
   groupoid/line-digraph/larger classification remains partly open.
5. **Labeled transition system:** not unique from extremal profile alone.  The
   cumulative recoding and shift register have identical state count, stream
   count, delay, decoder delay and transition incidence matrix but are not
   conjugate under fixed original-input relabeling; state-dependent input-edge
   relabeling and causal invertible recoding restore equivalence.
6. **Residual-state partitions:** for D=1 binary, projective future-output
   signatures distinguish all four states; in general residual equivalence is
   the Myhill-Nerode residual relation and requires declared observation
   contexts.
7. **Algebraic structure:** central groupoid operations exist on all N=4
   `A^2=J` solutions and standard `B(Q,2)`; full algebraic classification of
   all extremal causal encoders is not claimed.
8. **Internal causal dependency order:** not fixed by boundary I/O profile;
   the cumulative counterexample shows different synchronization/contextual
   order properties with the same resource profile.  Additional causal
   experiments are required and the row is marked note-only in the lab.
9. **Spatial geometry:** poset height and interior interval sets are computed
   from declared edge closures.  Diamond (height 3, interior `{1,2}`) and a
   refinement splitting an event (height 4, interior `{1,3,2}`) show
   representation dependence; residual-memory growth for binary D=0..4 is
   exactly 1,4,16,64,256 states (0,2,4,6,8 bits).  No physical geometry is
   inferred.

## 8. Exact geometry and stability tables

| object | height | interior events between boundaries |
|---|---:|---|
| diamond 0->{1,2}->3 | 3 | `{1,2}` (2) |
| refined split 1->3 | 4 | `{1,3,2}` (3) |
| causal chain residual memory q=2 D=0..4 | — | states 1,4,16,64,256; bits 0,2,4,6,8 |

For the projective subfamily at q=2,D=1 the Pareto frontier is
`(S,M)={(1,3),(2,5),(4,6)}`; at q=2,D=2 it is
`{(1,3),(2,5),(4,9),(8,10),(16,12)}`.  The single-stream jump `S=2,M=5` to
`S=4,M=6` shows memory doubling for one additional stream.  Exhaustive q=2
balanced memoryless functions are all affine with max family 3; q=3 gives 280
balanced partitions, 4 affine partitions and 840 max orthogonal families of size 4; one is the all-affine projective family and 839 contain a non-affine partition.  This confirms nonlinear
extremizers exist at q=3 D=0 while keeping all claims bounded and exact.

## 9. Operational semantics, nonvacuity and research frontier

Round-25's historical finite-state `PhasedCausalEncoder` is formally empty for
nonempty source alphabets (finite max-phase contradiction).  Round-26 preserves
that file as a counterexample and replaces it with `ReachableSliceEncoder`
(unrestricted state, finite phase slices), inhabited trivial/saturated D=0 and
projected D=1 examples, and a genuine `q^(2D)` slice memory lower bound.  The
standing nonvacuity audit covers all Lean modules and records the five affected
Round-25 declarations.  Round-26 recoding hierarchy, actual-Cadence interval
DAG and exact labs are all finite/exact; no external clock, uncharged schedule
or primitive global present is used.  Open frontiers: arbitrary nonlinear
extremizers, general larger-N central digraph classification, finite-time
mixing/stability universal laws, general distributed async capacity and full
representation-independent geometry.  Primary-source prior art includes
central-groupoid papers and finite Markov-chain mixing work; no priority claim
is made.
