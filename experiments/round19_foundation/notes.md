# Round 19 lane `round19_foundation` — Finite deterministic spacetime-network foundations

Owner: `round19-foundation`, round 19, claim prefix `R19FND-`.
All arithmetic is exact (`int` and finite partition-lattice tables). No floats,
numpy/scipy, RNG, clock, third-party or sibling-lane imports. Finite enumerations
certify only the declared finite caps; the local compatibility and global
realization theorems are analytic for all finite `X` and all finite DAGs.

## 1. Declared model (R19FND-01)

- **Behavior:** a finite-set map `F: X -> Y` (or tuple `F_j: X -> Y_j`), finite
  nonempty sets, deterministic only. Only `ker(F) = {(x,x') : F(x)=F(x')}`
  matters for decodability; behaviors are normalized to their canonical kernel
  quotient `X -> X/ker(F)` with class labels `0..k-1` by first occurrence.
- **Network:** finite DAG with declared boundary input legs `I_j: X -> X_j`
  normalized to canonical quotient maps of `ker(I_j)`; source edges (no
  incoming edge) with declared available input subset `S(e)`; internal vertices
  with `In(v)`/`Out(v)`; free fanout consumers; optional forced copy edges
  `copy_of` (zero extra charge, equal canonical message, effective group cap =
  `min(n, min member caps)`); output legs with behaviors `F_k`; edge alphabets
  `A_e` and deterministic message maps `m_e: X -> A_e`; declared positive
  integer caps `cap_e` (`null` = `|X|`, no effective restriction).
- **Normalized alphabets:** `A_e := image(m_e) = X / ker(m_e)`; `|A_e|` =
  class count. Integer capacity cost is `|A_e|`; exact bit ceiling is
  `ceil(log2 |A_e|) = (|A_e|-1).bit_length()` (0 for a constant message).
- **Boundary source semantics:** a source edge `e` with available boundary
  inputs `S(e)` must have `m_e` computable from `(I_j)_{j in S(e)}`; equivalently
  `B_e := intersection_{j in S(e)} ker(I_j) subseteq ker(m_e)`. Convention:
  intersection over the empty family is the universal relation `X x X`, so a
  source with no available input can only emit a constant message.
- **Internal vertex (unrestricted deterministic local operations):** for every
  `e in Out(v)` there is a deterministic
  `g_{v,e}: prod_{i in In(v)} A_i -> A_e` with
  `m_e(x) = g_{v,e}((m_i(x))_i)` for all `x in X`. Distinct outgoing edges may
  compute distinct messages from the joint incoming tuple.
- **Fanout:** free copying of an edge message to any number of consuming
  vertices/outputs (same normalized map; no extra charge); optional `copy_of`
  declares a forced equal-message zero-cost copy.
- **Output boundary:** `F_k = d_k((m_i)_{i in In(k)})` for a deterministic
  decoder `d_k`, equivalently `intersection_{i in In(k)} ker(m_i) subseteq
  ker(F_k)`. Boundary input/output maps are not separately charged (no boundary
  resources declared).
- **Topology / locality:** declared by DAG incidence. No geometric metric is
  declared here (`declared_geometry = "none"`); the declared locality proxy is
  maximum vertex in-degree.
- **Resource signature / costs:** topology counts (vertices, total/source/
  internal/copy edges, edge groups, depth = longest path in internal vertices
  from a source edge to an output, max in-degree, boundary alphabet sizes,
  declared caps) plus realization cost coordinates:
  `total_classes_root_edges` (primary scalar `C(R)`), `total_communication_
  bit_ceiling`, `max_edge_classes`, `total_classes_all_edges`,
  `root_edge_count`, `total_edge_count`.

## 2. Theorem R19FND-02 — local compatibility (all finite X)

**Statement.** Let `m_i: X -> A_i` (`i in S`, finite possibly empty) and
`m_e: X -> A_e` be finite maps. There exists deterministic
`g: prod_{i in S} A_i -> A_e` with `m_e(x) = g((m_i(x))_{i in S})` for all
`x in X` iff
```
    intersection_{i in S} ker(m_i)  subseteq  ker(m_e).
```
For `S = empty`, `intersection = X x X`, so `m_e` must be constant.
On normalized alphabets `A_i = image(m_i)`, `A_e = image(m_e)`, the truth table
`g` on the reachable product is well-defined and unique; it extends arbitrarily
on unreachable tuples.

**Inclusion direction (careful).** Partitions are ordered by refinement:
`a <= b` iff `ker(a) subseteq ker(b)` (a is finer, b is coarser). The condition
is that **`ker(m_e)` is coarser than / contains the meet** of the incoming
kernels. Reversing it is wrong.

**Proof.** (=>) If `(x,x') in ker(m_i)` for every `i`, then the tuples of
incoming values agree, so `m_e(x) = g(tuple) = m_e(x')`; hence the intersection
is contained in `ker(m_e)`. (<=) Let `R = intersection_i ker(m_i)` and suppose
`R subseteq ker(m_e)`. On the image product `P = {(m_i(x))_i : x in X}` define
`g(y) := m_e(x_y)` for any `x_y` with tuple `y`. If `x, x'` have the same tuple
`y`, then `(x,x') in R subseteq ker(m_e)`, so `m_e(x) = m_e(x')`; `g` is
well-defined. For `y not in P` choose any element of the nonempty `A_e`. Then
`g(tuple(x)) = m_e(x)` for all `x`. The empty-`S` case: the only tuple is `()`,
`R = X x X`; a constant `g` exists iff `m_e` is constant. Normalizing alphabets
removes unused values and leaves the reachable table unchanged; canonical
first-occurrence labels give the RGS quotient map.

Exhaustive finite certificates (`|X| in {2,3,4}`) are in section 7.

## 3. Theorem R19FND-03 — global fixed-network realization (all finite DAGs)

**Statement.** Fix finite nonempty `X` and a finite DAG network `N` with
normalized boundary inputs `I_j`, source availability sets `S(e)`, vertices,
free fanout/copies, outputs `F_k`, and declared caps `cap_e`. Then `N` realizes
`(X, {F_k})` iff there exists a **single simultaneous assignment** of
equivalence relations / partitions `R_e` on `X` (`e in E`) satisfying:

- **(S) Source:** for every source edge `e`,
  `B_e := intersection_{j in S(e)} ker(I_j) subseteq R_e` (empty `S(e)` gives
  `B_e = X x X`).
- **(V) Vertex:** for every internal vertex `v` and every `e in Out(v)`,
  `intersection_{i in In(v)} R_i subseteq R_e`.
- **(F) Fanout / copies:** each edge has one relation `R_e` shared by all its
  consumers; every copy edge `e'` with `copy_of e` satisfies `R_{e'} = R_e`.
- **(O) Output:** for every output `k`,
  `intersection_{i in In(k)} R_i subseteq ker(F_k)`.
- **(C) Capacity:** for every edge `e`, `|X/R_e| <= cap_e`.

The passage is canonical. A realization gives `R_e = ker(m_e)`. An assignment
gives normalized alphabets `A_e = X/R_e`, canonical quotient maps
`m_e(x) = [x]_{R_e}`, and well-defined truth tables `h_e` (source), `g_{v,e}`
(vertex), `d_k` (output) by R19FND-02.

**Proof.** (=>) Set `R_e := ker(m_e)`. Source: if `x,x'` agree on all available
boundary inputs then `(x,x') in B_e` and `m_e(x) = m_e(x')` (function of those
inputs), so `B_e subseteq R_e`. Vertex: if `(x,x')` lies in every incoming
`R_i`, the input tuples agree, so `m_e(x) = g_{v,e}(tuple) = m_e(x')`. Fanout:
consumers read the same `m_e`; copies carry the same normalized map. Output: if
`x,x'` agree on all incoming messages, `d_k` gives `F_k(x) = F_k(x')`.
Capacity: `|X/R_e| = |image(m_e)| <= cap_e`.
(<=) Given relations, normalize `A_e := X/R_e` and `m_e` the canonical quotient
map; then `|A_e| <= cap_e`. R19FND-02 produces `h_e` from `(I_j)_{j in S(e)}`
because `B_e subseteq R_e`, produces `g_{v,e}` because the incoming meet is
contained in `R_e`, and produces `d_k` because the incoming meet is contained in
`ker(F_k)`. Free fanout copies the single map; copy edges carry the root's
canonical map. Hence one relation assignment yields a full realization. Local
compatibility at each vertex separately is **not** sufficient: the relations
must be one simultaneous global assignment in the finite product
`Pi(X)^E`.

## 4. Theorem R19FND-04 — capacity-free characterization and partial extension

**(a) Capacity-free (`cap_e >= |X|`).** Define `R^min` in topological order:
source group `R^min_g = B_g`; internal vertex group
`R^min_e = intersection_{i in In(v)} R^min_i`; copies share the root relation.
Then for every capacity-free realization `R`, `R^min_e subseteq R_e` for all `e`
(induction: source, then vertex meet monotonicity). Consequently `N` is
realizable iff for every output `k`,
`intersection_{i in In(k)} R^min_i subseteq ker(F_k)`. Necessity holds because
any realization's incoming meet contains the `R^min` meet; sufficiency holds
because `R^min` itself then satisfies (S),(V),(F),(O),(C trivial). The
capacity-free feasible set is closed under intersection: for realizations `R,R'`
set `S_e = R_e intersection R'_e`; source/vertex/output containments and copy
equalities are preserved. Since `Pi(X)^E` is finite, the intersection of all
realizations is feasible and equals `R^min`, the unique least (finest) element.

**(b) Partial extension.** Given fixed relations `P` on edges `E_P`, compute the
forced closure: in topological order, non-fixed groups equal `B_g` or the meet
of predecessor forced relations; fixed groups are held at `P_g` and must contain
their propagated lower bound; copies of one root must have one common fixed
value. Check all output conditions on the closed assignment. Then `P` extends to
a capacity-free realization iff all these checks pass. Proof: any realization
matching `P` dominates the closure by induction (fixed groups equal `P`; non-fixed
groups contain propagated lower bounds), so output conditions on the closure are
necessary; conversely the closure itself is a realization if the checks pass.
Implemented by `core.forced_closure`.

## 5. Theorem R19FND-05 — capacities: monotonicity, minima, extension reduction

- **(a) Monotonicity.** Constraints (S),(V),(F),(O) do not depend on caps; (C) is
  monotone in `cap_e`. Hence increasing caps preserves realizability and the
  same assignment/cost (it may enable lower-cost coarsenings, never raises the
  minimum cost). Checked on 3 declared cases (`capacity_monotonicity`).
- **(b) Minimum cost.** If feasible, `C(R) = sum over root edge groups |X/R_e|`
  is an integer on the finite nonempty feasible subset of `prod_e Pi(X)`, so it
  attains a positive minimum.
- **(c) Capacitated partial extension.** A partial assignment `P` on `E_P`
  extends under caps iff
  `{R in prod_e Pi(X) : R agrees with P on E_P, |X/R_e| <= cap_e, (S),(V),(F),(O)}`
  is nonempty. This is the same finite lattice CSP as global realizability with
  fixed group domains restricted to singletons `{P_g}`; `solve_network(...,
  fixed_relations=P)` decides it exactly for declared small caps. When caps are
  vacuous it reduces to the forced-closure test of R19FND-04(b).
- **No least element under caps.** Feasible sets are not closed under
  intersection: on `X={0,1,2}`, the two 2-class partitions `(0,1,1)` and
  `(0,0,1)` both satisfy `cap=2` but their meet (intersection of equivalence
  relations) is the discrete partition `(0,1,2)` with 3 classes, violating
  `cap=2` (`capacitated_nonclosure_witness`). No lattice least-element claim is
  made under caps; exhaustive search is used.

## 6. Exact solver and API (R19FND-06)

Entry point `experiments.round19_foundation.core.solve_network(net,
verify=True, fixed_relations=None)`. Declared caps: `|X| <= 4`, at most 6 edge
groups, at most 4096 table entries (all listed in `manifest.json` and
`conventions.caps`).

- **Network schema:** `n`, `boundary_inputs` (`{name: values length n}`),
  `edges` (`[{id, cap, copy_of?}]`), `sources` (`[{edge, available}]`),
  `vertices` (`[{id, in, out}]`), `outputs` (`[{id, in, F}]`); optional
  `fixed_relations` (`{edge_id: partition values}`).
- **Algorithm:** compile/validate the DAG and copy groups; build exact lattice
  tables (`refines`, `meet`, `join`, class counts) for `n`; domain of each root
  group = partitions with `<= cap` classes, restricted by `B_g subseteq R` for
  source groups and to the singleton `{P_g}` for fixed groups; deterministic
  topological backtracking checks vertex lower bounds at each assignment and
  output constraints when the last incoming group is assigned. Every complete
  leaf is a feasible assignment and is counted; `best_key` minimizes
  `(total_classes_root_edges, total_communication_bit_ceiling,
  max_edge_classes, assignment tuple)` deterministically.
- **Outputs:** `feasible`, `search` (`groups`, `domain_sizes`,
  `domain_product_upper_bound`, `search_nodes`, `complete_leaves`,
  `pruned_branches`, `exhausted=True`), `solution_count`, `min_cost`,
  `best_relations`, `realization` (`relations`, `edge_relations`, `edge_maps`,
  `edge_alphabet_sizes`, `source_tables`, `vertex_tables`, `output_decoders`,
  `cost`, `verification`) or `infeasibility_certificate` (exhaustive declared
  domains statement with exact counts).
- **Certificate construction:** `build_realization` emits canonical edge maps
  (RGS class ids), relations with blocks, source truth tables on available
  boundary alphabets, per-vertex local truth tables `g_{v,e}` on incoming
  alphabets, and output decoder tables; unreachable tuples default to class `0`.
  `verify_realization` independently re-evaluates every edge map, canonicality,
  capacity, copy equality, source/vertex/output table entry and normalized
  behavior value for every `x in X`, reporting exact check counts.
- **Independent cross-check:** `brute_force_feasible` enumerates the raw product
  of source/capacity domains with no pruning, checking (V),(O),(C) directly.
- **Other APIs:** `forced_closure`, `partition_tables`, `all_partitions`,
  `refines`, `meet_rgs`, `join_rgs`, `local_table_exists`,
  `local_compatibility_predicted`, `network_signature`, and template builders
  `template_direct`, `template_chain2`, `template_two_source`,
  `template_two_index`, `template_broadcast`, `template_fanout_separate`,
  `template_diamond`, `template_fanout_copy`.

**Correctness sketch.** The invariant is that a partial assignment lies in the
declared domains and satisfies all vertex/output constraints whose groups are
already assigned. Domain membership is necessary by (S),(C); vertex and output
checks test exactly (V),(O) in the partition tables. Every realization in the
domains survives every check and reaches a counted leaf, and every leaf
satisfies all constraints; hence `solution_count` is exact, the chosen leaf
minimizes `C`, and empty leaves prove infeasibility by exhaustive coverage of
the finite product. Certificate soundness follows from
`verify_realization` evaluating all `x in X`; a well-definedness conflict would
raise an error.

## 7. Bounded lattice and local-compatibility certificates (R19FND-07)

Exact exhaustive checks on `Pi(X)` for `|X| = 2, 3, 4` (Bell numbers 2, 5, 15):

| n | triples checked (meet/join universal properties) | failures | single-input pairs (predicted/actual) | joint two-input triples (predicted/actual) | empty-input compatible candidates |
|---|---|---|---|---|---|
| 2 | 8 | 0 | 4 pairs: 3/3, 0 mismatches | 8 triples: 7/7, 0 mismatches | 1 of 2 |
| 3 | 125 | 0 | 25 pairs: 12/12, 0 mismatches | 125 triples: 94/94, 0 mismatches | 1 of 5 |
| 4 | 3375 | 0 | 225 pairs: 60/60, 0 mismatches | 3375 triples: 2188/2188, 0 mismatches | 1 of 15 |

Total single+joint local-compatibility pairs/triples checked: 3762. Non-distributivity
counterexamples are recorded for n=3 (e.g. `a=(0,0,1), b=(0,1,0), c=(0,1,1)`)
and n=4; n=2 is distributive. No distributivity argument is used anywhere.

## 8. Solver verification suite (R19FND-08)

- 15 declared representative instances: 8 feasible, 7 infeasible.
- All 8 feasible certificates independently verified by exhaustive evaluation
  over all `x in X`: 0 failures (`certificates_verified=8`).
- Feasibility of all 15 agrees with `brute_force_feasible`: 15/15.
- 95 declared cross-check instances (all n=2/n=3 normalized behaviors on
  several direct/chain budgets plus n=4 two_source subset): feasibility AND
  exact feasible-assignment count agree with brute force on 95/95 (0 mismatches).
- 4 capacity-free representative instances: `forced_closure` agrees with solver
  feasibility on 4/4 (0 mismatches).
- Exact representative highlights:
  - `direct_n3_injective_cap3_feasible`: min 3 classes; cap2 infeasible.
  - `chain2_n3_two_class_cap_2_2_feasible`: min total classes 4; cap (1,2)
    infeasible.
  - `two_source_n4_injective_c_2_2_4_feasible`: 6 feasible assignments, min total
    classes 8 (2+2+4), realizing the 4-class discrete kernel from two 2-class
    source messages; caps (1,1,4) infeasible.
  - `broadcast_n3_cap2_infeasible` / `cap3_feasible`: min 3 classes; local
    per-output minima are 2 classes each.
  - `two_index_n3_cap1_infeasible` vs `(2,2,3)` feasible (min 7 classes);
    constant boundary inputs cap-free infeasible.
  - `fanout_copy_n3_cap2_feasible`: root charged 2 classes, total across both
    edges (copy counted) 4; copy is free.
  - `diamond_n3_injective_unrestricted_feasible`: 15 feasible assignments, min
    total classes 10 (intermediates coarsened to 2+2 classes whose meet is the
    3-class discrete partition; e0=3, e3=3).

## 9. Bounded behavior / topology / capacity-budget enumerations (R19FND-09)

Normalized behaviors = all partitions of `X` (one per kernel, 5 at n=3, 15 at
n=4). Binary map kernel counts (`X -> {0,1}`) verified exact: n=2: 4 maps
(kernels 2); n=3: 8 maps; n=4: 16 maps; each kernel with `<=2` blocks gets 2
labelings, kernels with `>2` blocks get 0.

Total 7425 exact solver calls, 0 predictor mismatches. Exact feasible/total
pairs (normalized behavior x declared cap budget):

| family | n=3 feasible/total | n=4 feasible/total | independent predictor |
|---|---|---|---|
| direct | 10/15 | 38/60 | `|X/K| <= cap` |
| chain2 | 22/45 | 104/240 | `|X/K| <= min(c0,c1)` |
| two_source | 81/135 | 546/960 | `c3>=|X/K|` and exists `R1,R2` caps with `(R1 meet R2) <= K` |
| broadcast | 36/75 | 360/900 | `|X/(K1 meet K2)| <= cap` |
| fanout_separate | 100/225 | 1444/3600 | `|X/K1|<=c1` and `|X/K2|<=c2` |
| two_index | 627/1125 (declared pair/cap scan) | — | exists `R1>=B1, R2>=B2` caps with `(R1 meet R2) <= K` |
| diamond | 10/15 (uniform caps 1,2,3) | 9/30 (uniform caps 1,2) | no closed-form claimed; solver only |

All predictors agree with solver counts (0 mismatches). For n=4 injective
behavior and caps (2,2,4) in `two_source`, there are 6 feasible assignments
(2x2 grid row/column partitions) and minimum total classes 8; all 15 normalized
behaviors are feasible for that budget row.

## 10. Minimal infeasible examples and organization gap (R19FND-10, R19FND-11)

Minimal infeasible examples (all verified by solver exhaustion + brute force):

1. `min_direct_n2_cap1`: n=2, direct edge cap1, injective F=[0,1] — infeasible
   (cap2 feasible). Smallest n and edge count.
2. `min_broadcast_n3_cap2`: n=3, one source edge cap2 fanout to F1=[0,1,1] and
   F2=[0,0,1] — infeasible (cap3 feasible, min 3 classes). Each output alone
   needs only 2 classes; shared edge meet is discrete (3 classes). n=3 minimal
   because on 2 points distinct 2-class kernels cannot exist.
3. `cap_induced_two_index_n3`: n=3, boundary kernels B1={0}|{1,2}, B2={0,1}|{2},
   injective output: caps (2,2,3) feasible (min total 7 classes, source caps 2),
   caps (1,2,3) infeasible. Cap-induced infeasibility despite uncapped
   feasibility.
4. `cap_free_obstruction_two_index_n3`: constant boundary inputs B1=B2=universal,
   injective output — infeasible with caps 3,3,3; forced closure certifies
   universal meet does not refine discrete output.
5. `two_source_n4_1_1_4`: n=4 injective, caps (1,1,4) infeasible vs (2,2,4)
   feasible (6 assignments, min 8 classes).

Exact organization-gap instance (declared cost and relaxation):
`X={0,1,2}`, one source edge `e0` cap 3 from `id_X`, fanout to outputs
`F1=[0,1,1]` (`K1={0}|{1,2}`, 2 classes) and `F2=[0,0,1]`
(`K2={0,1}|{2}`, 2 classes). Declared cost `C(R) = |X/R_{e0}|`. Global minimum
`C_realizable = 3` (must have `R subseteq K1 meet K2 = discrete`, min 3 classes).
Declared relaxation: decouple the two outputs, allowing per-output partitions
`Q_j subseteq K_j`; `C_local_bounds = max_j min |Q_j| = max(2,2) = 2`. Every
global realization is feasible for the relaxation (take `Q_1=Q_2=R`), so this
is a valid lower bound; exact gap `Delta = 3 - 2 = 1` class. With `cap=2` the
instance is globally infeasible while each output remains locally feasible with
2 classes; separate source edges of cap 2 each realize both outputs
(`fanout_separate` feasible, min total 4), isolating the shared broadcast edge.

## 11. Foundational ledger, prior art and provenance

`data/results.json.foundational_ledger` separates:

- **Definitions** R19FND-D1..D10 (model, alphabets, source/fanout/output
  semantics, realization, partial extension, declared cost/relaxation).
- **Theorems** R19FND-T1..T5 (R19FND-02, 03, 04, 05, 06; analytic).
- **Finite results** R19FND-F1..F5 (R19FND-07, 08, 09, 10, 11; bounded caps).
- **Open questions** R19FND-O1..O6 (general capacity-constrained closed form /
  complexity; all-n families; independent distributed inputs; geometric
  locality and restricted local ops; entropic/scalar relaxation hierarchies;
  independent adversarial source/novelty audits).

Startup `web_search` response ids: `my1iywai2lipyw`, `my1izjbw93acbr`.
Fetched primary/background sources (exact URLs in `conventions.sources`):

- **WALSH2012** (`my1iz8x3mwj7e3`): J. M. Walsh, *Network Coding on Directed
  Acyclic Graphs*, Drexel lecture notes derived from Yeung 2008 Ch. 21, Section
  3 eqs (1)-(3): DAG network code model with source/internal/sink functions and
  topological evaluation order. Caveat: lecture notes; used as model
  correspondence only.
- **HKM2005** (`my1iz96w9zjer4`): N. J. A. Harvey, D. R. Karger, K. Murota,
  *Deterministic Network Coding by Matrix Completion*, SODA 2005 preprint,
  Section 2.1 and displayed source/internal/sink equations (page 3), Theorem 2.1
  (Koetter-Medard). Caveat: conference preprint; no linear-code/multicast claim
  is imported.
- **TORONTO2022** (`my1iz5oteyn127`): T. Pitassi, *Introduction to Communication
  Complexity*, Lecture 2, Section 1: Proposition 1, Definition 2, Fact 2, Fact 3,
  Lemma 5 (rectangle partitions and protocol trees). Caveat: course notes;
  background context only, not the same model (we have a single global input X
  and zero-error deterministic maps).
- **LATTICE_SEARCH** (`my1izjbw93acbr`): terminology search only; no theorem
  imported (lattice facts are proved/checked in-lane).

## 12. Honest negatives, scope, non-claims

- **N1 (topology collapse without caps):** With unrestricted deterministic local
  operations and no capacities, global realizability is exactly the boundary-to-
  output meet propagation `R^min` (R19FND-04). Redundant paths, recomputation
  and free fanout cannot create distinctions absent from boundary meets.
- **N2 (redundancy costs):** The n=3 diamond with injective behavior has
  minimum total classes 10, greater than chain2's 6; redundancy increases cost
  with no feasibility gain on that instance.
- **N3 (capacities):** Feasible sets are not intersection-closed under caps; we
  give only finite exhaustive decisions for declared small caps, not a
  polynomial-time or closed-form characterization.
- **N4 (finite caps):** All enumerations cap `|X|<=4`, declared templates and
  cap lists. No all-n, asymptotic, P-vs-NP, quantum, SR, physics,
  biological/agency or completed-theory claim is made.
- **N5 (novelty):** R19FND-02 is elementary quotient-map algebra; likely related
  to folklore partition-lattice / deterministic communication ideas. No novelty
  beyond the self-contained derivation is claimed; independent adversarial
  source/novelty/proof audits are pending.
- **N6 (model scope):** One global finite input `X`; independent-variable
  distributed function computation (product domains with local observations)
  and geometric locality constraints are not covered by the analytic theorems.
- **N7 (relation to Rounds 1-18):** Historical results are untouched; this lane
  introduces a shared foundational model and does not replace or overclaim any
  prior CA, tensor, spectral or organization result.

## Prior-art audit alignment (`R19AUD` revision 2)

The model's empty-meet convention (`top`), normalized integer edge class
capacities, exact bit ceiling `ceil(log2|image|)`, free fanout/copy convention,
uncharged fixed boundary, fixed topology and unrestricted local-gate class are
normative and match `ROUND19_BRIEF.md` Revision 2. The local
quotient-factorization fact is classical (Armstrong 1974; Witsenhausen 1976;
Appuswamy et al. Definition I.4/Remark I.6; Koulgi et al. 2003); our lane's
contribution is the self-contained finite-network formulation, exact solver,
bounded certificates and fixed-network realization theorem. No priority or
general unification claim is made.
