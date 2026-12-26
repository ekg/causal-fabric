# Unbounded Finite-Memory Distributed Realization for the Availability Protocol

*Round 29 manuscript; additive to preserved Rounds 1–28.*

## 1. Model and compatible sets

Round-28 two-or-more-component asynchronous subclass: finite local states,
private actions and shared communication/commitment actions with participant
sets, partial local guards, conjunctive readiness, disabled self-loops, local
updates depending only on local state and committed action, no clock/scheduler.
Availability observation exposes component output tuple and enabled-action mask.
For a finite deterministic spec let R be reachable residual classes with next,
mask, component outputs. For component i and action set A_i, define
`cl_i(Y)` closure under successful actions not involving i; initial
`X0_i=cl_i({q0})`; local transition `step_i(X,a)=cl_i({next(q,a): q in X,
mask_a(q)=1})`. Reachable local sets L_i are subsets of R so |L_i|<=2^r.

## 2. Criterion and cutoff

Finite realization exists iff (i) `mask_a(q)=0 => next(q,a)=q` (disabled
stutter), (ii) every X in L_i has constant component output, and (iii) for every
canonical tuple reachable by successful actions, `mask_a(q)=1` iff all
participants have ready(a,X_i) (`X_i` contains a mask1 residual); for mask0 at
least one participant has no mask1 residual (collective refusal). Guards are
forced; canonical machine maps participant action a to step_i(X,a), and realizes
spec with <=2^r local states. Any oversized local component can be replaced by
its canonical compatible-set machine without increasing other budgets; exact
check replaces an 8-state component by 2 states while another remains 2.
Lean `CausalAvailabilityRealization.lean` constructs successful commitment histories, projected viewSet subsets, and proves `netRun_view` and `viewCriterion_realizes` from ViewCriterion (stutter, output consistency, ready equivalence, view updates) plus shared-action C3 local-ready/collective-refusal instance (7 declarations, standard axioms only).

## 3. Exact six-event Pareto profile

Fixed six-event A/B participant architecture and parity outputs, R=12. Canonical
local sets are 7 per component and partition R. Partition reduction (every
local state compatible set is a union of canonical view blocks) over all
Bell(7)=877 partitions per component yields only local sizes 6 or 7 locally valid;
feasible profiles `[6,6],[6,7],[7,6],[7,7]`. Exact Pareto `[6,6]`, bits `[3,3]`,
with persisted product-BFS/criterion-verified witness; Round-28 `[7,7]` is
dominated. Scope: reduction assumes disjoint canonical blocks; no claim outside
this certified case.

## 4. Protocol/coarser and cross-checks

E4 availability deadlock fails disabled-stutter criterion; outputs-only
projection collapses E4 to one residual and trivial (1,1) realization, identifying
which proof steps use observed enabledness. Criterion agrees with independent
bounded exhaustive synthesis on E5 availability-lift, E4, two-flip availability.
Round-28 scalar parity P2/C1/C2 do not satisfy availability hypotheses; they are
protocol-qualified. Parametric law: private parity residual2 requires each local
state >=2 and reachable >=2^k; C2 residual3/min product3 vs P2 residual2/product4
shows residual count does not order product.

## 5. Scope and prior art

Classical asynchronous automata/trace theory/distributed synthesis/bounded
synthesis are fully acknowledged (Zielonka 1987; Genest et al. 2010; Mazurkiewicz
1987; Diekert–Métivier 1997; Pnueli–Rosner 1989/1990; Finkbeiner–Schewe 2005;
Schewe–Finkbeiner 2007; Madhusudan–Thiagarajan 2001; Brand–Zafiropulo 1983).
General distributed synthesis can be undecidable; this is a finite availability
subclass result. No priority, physical-spacetime, biological or agency claim.


## Exact cover lower bound and remediation scope

The general local cover lower bound enumerates all I-closed output/private-readiness-consistent residual subsets (26 per six-event component) and all local-state families up to size 5 (83681 families per component) with initial-closure and action-step target containment; zero valid families exist and size-6 families exist, certifying min 6 per component with digests and without any matrix-merger assumption. The 6x6 witness and product-BFS/criterion verification establish exact Pareto [6,6]/[3,3]. A fixed shared-action 3-residual case with A locally ready and B refusing at mask0 plus six generated held-out availability networks are cross-checked against independent bounded exhaustive synthesis. Replacement uses an 8-reachable-state component replaced by 2 canonical states while retaining the other component table unchanged. Lean constructs successful-history view sets and proves `netRun_view` and `viewCriterion_realizes` (7 declarations, standard axioms), with nonvacuous shared-action C3 collective-refusal instance. Remaining general overlapping-set Pareto runtime and full Lean view-update proof automation are scoped future work; all claims are finite/residual-protocol relative.
