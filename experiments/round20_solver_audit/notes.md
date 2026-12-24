# Round 20 — `round20_solver_audit` notes

## 1. What this lane is

An independent, second exact solver and auditor for the finite deterministic
message-network model declared in `ROUND19_BRIEF.md` sections 1–3 and
documented in the committed Round-19 foundation text/JSON.  It is built from
**message functions and collision sets** (`C_e = {(x,y) : m_e(x)=m_e(y)}`), not
from restriction-growth-string partition tables, and it never imports
`experiments.round19_foundation` or `experiments.round19_gap`.  The committed
`experiments/round19_foundation/data/results.json` is read as JSON text only
for differential comparison.

Everything is exact Python integer arithmetic.  No floats, RNG, wall clock,
third-party imports or sibling-lane imports appear in `core.py`, `sections.py`
or `run_all.py`.

## 2. Collision-set formulation (independent re-derivation)

A message `m_e: X -> A_e` is represented by the equivalence relation `C_e` of
equal-value pairs, encoded as an `n*n`-bit integer.  All model constraints are
then exact collision-set inclusions/counts:

- **source** with available inputs `A`: `meet_{I in A} ker(I) subseteq C_e`
  (empty `A` gives the universal relation, so only a constant message);
- **vertex** `v -> e`: `meet_{i in In(v)} C_i subseteq C_e`;
- **fanout/copy**: consumers read the same `C_e`; `copy_of` edges belong to a
  root group sharing one collision set, effective cap `min` over group members,
  and root-edge cost charging;
- **output** `j`: `meet_{i in In(j)} C_i subseteq ker(F_j)`; a boundary bypass
  output uses declared boundary input kernels (empty list = universal meet,
  constant outputs only);
- **capacity**: `class_count(C_e) <= cap_e`, where class count is the number of
  distinct rows/message values (never a label maximum);
- **forbidden intermediate state**: an exact collision set on any member edge of
  a group removes that relation from the group domain;
- **budget inequality**: exact integer upper bounds on
  `total_classes_root_edges`, `total_communication_bit_ceiling`,
  `max_edge_classes`, `total_classes_all_edges`.

Because every local condition is a pairwise collision implication, inaccessible
tuples of a joint input product are never constrained.  Local truth tables are
built on realised (accessible) tuples; inaccessible product rows are filled
with default 0 and explicitly ignored by the auditor.  Repeated and gapped
labels are handled only through equality/collision sets; the canonical labels
are assigned by first occurrence.

Equivalence relations are enumerated independently by iterating over all subsets
of unordered pairs of `X` and taking the transitive closure
(`core.enumerate_equivalence_relations`).  This yields every equivalence
relation exactly once: Bell numbers `1, 2, 5, 15` for `n = 1, 2, 3, 4`, zero
duplicates.

## 3. Independent solver, witnesses and negative certificates

`core.solve_network(net, want_tree=False)`:

- compiles a network with the declared schema (plus optional
  `forbidden_relations`, `fixed_relations`, `budgets`, and `bypass_inputs`
  outputs);
- builds per-edge-group static collision-set domains from source/capacity/
  forbidden/fixed constraints;
- runs exact backtracking in deterministic topological group order with
  vertex, output and partial-budget pruning;
- returns exact feasibility, exact feasible-assignment count, lexicographic min
  cost `(total_classes_root_edges, total_communication_bit_ceiling,
  max_edge_classes, assignment)`, and either:
  - an explicit **message-function witness**: per-edge message values, exact
    collision masks/blocks, source/vertex/output tables including
    accessible/inaccessible tuple counts, cost and budgets; or
  - an independently checkable **collision refutation tree**: splits whose
    children cover the exact static domain and leaves that are genuine
    unary/vertex/output/budget violations.

Checkers:

- `core.audit_witness(net, witness)` recomputes all constraints from the raw
  message values and collision sets, never trusting declared tables on
  inaccessible rows; it rejects capacity, copy-group, forbidden, fixed, output,
  decoder-row, budget and missing-message corruptions.
- `core.check_refutation_certificate(net, cert)` recompiles the network,
  recomputes domains from scratch and verifies split coverage, no duplicate
  children, and each leaf's violation under the path assignment.
- `core.brute_force_feasible(net)` is a plain product enumeration cross-check.
- `core.finest_forced_relations(net)` independently reproduces the capacity-free
  forward least-collision propagation.

Declared audit caps: `|X| <= 4`, edge groups `<= 6`, domain product `<= 50000`,
table entries `<= 4096`, refutation tree nodes `<= 50000`.  All finite results
certify only these declared caps.

## 4. Semantic coverage (all exact finite checks passed)

Section `semantic_edge_case_audit` covers, with explicit checks:

1. **Identical partitions**: chain `n=3, caps(3,3)` has 3 feasible assignments
   including equal-partition pairs `(K,K)` and `(D,D)`; duplicate relations are
   not double-counted (`direct n=3 cap=2` count 1).
2. **Constants**: empty `available` source forces universal relation; constant
   output costs 1 class and 0 bits; constant incoming meet forces constant
   outgoing relation; constant output decodable from cap 1.
3. **Repeated labels**: `[5,2,2,9]` / `[7,3,3,8]` match canonical
   `[0,1,1,2]` kernels; class count 3 is distinct-label count, not `max+1`;
   relabeled witness accepted.
4. **Inaccessible tuples**: copy-paired inputs give 2 accessible / 2
   inaccessible joint tuples; inaccessible row tampering accepted, accessible
   row tampering rejected.
5. **Fanout**: shared broadcast edge charged once; copy group effective cap
   `min(3,2)=2`, root cost 2 vs all-edge cost 4, `min(3,1)=1` infeasible;
   diamond shared source edge min total classes 10.
6. **Shared sources**: multi-available meet gives discrete (5 allowed
   relations); shared kernel forces coarse domain (2 allowed); two sources from
   the same boundary input choose independently.
7. **Forbidden intermediate states**: unused relation preserves; unique relation
   forbidden makes infeasible with checked certificate; copy-member forbidden
   applies to the whole group; chain intermediate forbidding leaves one relay.
8. **Budget inequalities**: chain count ladder budgets 2..7 -> counts
   `0,0,1,2,3,3`; direct coordinate thresholds 3/2/3/3 and one less; max-class
   budget 3 infeasible on two-source `n=4`; copy all-edge charging counts
   `0/1/2`; exact bit table `ceil(log2 k)` = `0,1,2,2` for `k=1..4`.
9. **Output bypasses**: zero-edge boundary bypass feasible/infeasible, empty
   bypass constant-only, shortcut output edge bypassing a vertex min total
   classes 5.

## 5. Metamorphic tests (all passed)

- **Relabeling X**: 82 case/permutation comparisons (all permutations for
  `n=2,3`; four declared permutations for `n=4`) preserve feasibility,
  solution count and min cost.  Injective gapped alphabet relabeling preserves
  outcomes on all 15 representative cases.
- **Add message**: constant-source auxiliary message gives exact feasibility
  and count invariance and exact `+1` class / `+0` bits cost transform; primary
  source message on injective boundary multiplies solution count by the Bell
  number and has the same exact cost transform; witness extension verified.
- **Cap relaxation**: 15 representative cases plus 45 `n=3` behavior/cap sweep
  checks: feasibility monotone, solution count non-decreasing, min total classes
  non-increasing; 6 newly feasible transitions recorded.
- **Add constraint**: forbidding unused/used relations and imposing budgets
  never enlarges the feasible set, never turns infeasible into feasible, never
  lowers min cost; 32 comparisons passed.

## 6. Differential comparison against committed Round-19 foundation JSON

Source: `experiments/round19_foundation/data/results.json` (text read only,
no import; SHA-256 recorded in results and manifest).

- **Representative instances**: 15/15 agreed on `feasible`, exact
  `solution_count`, exact six-coordinate `min_cost`, plain brute-force
  feasibility/count/assignments-checked, and `forced_closure` relations/class
  counts/extendability.  Suite aggregates reproduce feasible 8, infeasible 7,
  witnesses verified 8, brute-force agreements 15, cap-free forced-closure
  agreements 4.  Our 8 feasible witnesses and 7 refutation certificates were
  all independently verified.
- **Family enumerations**: all 13 declared families, all rows, 7425 solver calls
  reproduced; feasible/infeasible counts and family totals agree everywhere.
- **Cross-check**: 95/95 declared instances agree between our solver and our
  plain product enumeration.
- **Partition-lattice counts**: single-input (4/25/225), joint two-input
  (8/125/3375), empty-input (1/2/5/15) counts and predicted/actual compatible
  totals agree with the Round-19 JSON.
- **Behavior labeling**: binary map kernel counts for `n=2,3,4` agree.

### Agreed / refuted / unknown caps report

- **Agreed scopes (5)**: representative instances, enumeration families,
  solver cross-check, partition-lattice counts, behavior labeling counts.
- **Refuted records (0)**: no mismatch in any compared scope.
- **Unknown scopes (9)**: `|X|>4`, edge groups `>6`, domain product `>50000`,
  topologies/behaviors outside the declared family list, budget inequalities,
  forbidden intermediate states, output bypasses, the Round-19 gap log-bit cost
  model (not imported or compared), and refutation tree emission above the node
  cap.  These are declared non-comparability/cap limits, not negative claims.

## 7. Reproduction

```
python3 -m experiments.round20_solver_audit.run_all
python3 -m pytest -q tests/test_round20_solver_audit.py
```

`run_all` deterministically writes `data/results.json` and `manifest.json`
(clean run also prints `all_checks_passed=True`, 43/43 checks, 10 claims).

## 8. Honest scope and residual risks

- This is a bounded exact audit of the declared finite model and declared small
  Round-19 cases; it is not an asymptotic or all-`n` theorem and does not prove
  Tractability or hardness.
- The differential comparison proves only agreement of the declared finite
  solver outputs in the committed JSON, not that either implementation is free
  of every possible semantic misunderstanding of the prose brief; the
  independent collision-set derivation is the cross-check.
- Budget, forbidden-state and output-bypass semantics are declared in this lane
  and have no Round-19 solver JSON counterpart; they are tested internally only.
- The refutation-tree certificate checker recomputes domains using the same
  declared semantics; independent soundness rests on the collision-set
  equivalence argument and brute-force cross-check.
- No Round-19 foundation solver outcome was refuted in the compared scope; no
  claim beyond the finite audited scope is made.
