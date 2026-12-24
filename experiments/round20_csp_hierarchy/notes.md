# Round-20 lane `round20_csp_hierarchy` — relation/CSP hierarchy and gluing

Owner: `round20-csp-hierarchy`; claim prefix `R20CSP-`; round 20.
Owned paths: `experiments/round20_csp_hierarchy/**` and
`tests/test_round20_csp_hierarchy.py` only.  Nothing is imported from any other
lane and no root document is edited.

Reproduce:

* full: `python3 -m experiments.round20_csp_hierarchy.run_all`
* tests: `python3 -m pytest -q tests/test_round20_csp_hierarchy.py`

## 0. Short verdict

* **Simulation question (answered, both directions).**  The message-kernel
  relation language *does* simulate every finite CSP exactly, and the declared
  edge-bit cost of the simulation is `0` or `1` bit on the universe
  `X = W` (the assignment space) — zero overhead beyond the output's own
  information (`log2 |image F|`), because every finite behavior `F` has a
  one-edge realization with message `1_{ker F}` and nothing is cheaper
  (Theorem T7).  The overhead is hidden in the universe: `|W| = prod_v |D_v|`
  is exponential in the number of variables, the least universe that
  represents all `2^(2^n)` relations on `n` Boolean variables must satisfy
  `Bell(N) >= 2^(2^n)` (exactly `N = 3, 5, 7` for `n = 1, 2, 3`; hence
  `|X| >= 2^n / log2 |X|`), and the kernel language represents a relation only
  up to complementation (Theorem T8).  So: **yes with zero declared-cost
  overhead, no at polynomial universe size, and no at all as soon as the
  relation orientation matters** (Theorem T9).
* **Join-tree theorem (proved + counterexample).**  Under the running
  intersection property (RIP), pairwise overlap consistency (POC) implies
  marginal consistency (MC); the proof is the standard subtree induction and is
  written out in §2 (T1).  Without RIP the implication fails: the triangle
  hypergraph `{ab, bc, ac}` has no join tree and admits 240 POC families that
  fail MC out of 4096 enumerated families (witness `a=b, b=c, a != c`), and the
  same parity obstruction works around any alpha-cycle (4-cycle witness).  RIP
  is *exactly* what makes adjacent-scope agreement sufficient (T2), verified on
  65536 three-bag chain families.
* **Hierarchies and inclusions.**  Six independently defined hierarchies —
  `POC`, `NVE(k)` (next-variable extension), `MC`, `HOL` (relabeling holonomy /
  sheaf gluing), `PAM` (partition amalgamation in the kernel language), `MAT`
  (GF(2) affine / linear-message amalgamation, the linear special case of
  matroid amalgamation) — are defined in §1 and their inclusion table is proved
  or refuted with explicit witnesses in §6.
* **Exact finite certificates.**  All finite statements are exact enumerations
  at declared caps: 256 / 4096 / 65536 relation families, `12^3 = 1728` affine
  family triples over GF(2), `15^3 = 3375` partition triples with a brute-force
  cross-check over all `Bell(8) = 4140` joint kernels, all `6^3 = 216` bijection
  triples for the holonomy, and 10/10 checks green.
* **Open items.**  Declared in §7 (alpha-acyclicity as a *characterisation* of
  POC-tightness, exact bounded-capacity kernel cost, general matroid
  amalgamation, widths `w >= 3`, relational-width collapse).

## 1. Definitions

### 1.1 Message-kernel relation language

Fix a finite **universe** `X`.  A message is `m: X -> A` with `A = image(m)`; it
carries the kernel partition `ker(m)` of `X` together with the labelling of its
blocks by `A`.  The **kernel language** is the partition lattice of `X` with
labelled blocks:

* class count `q = |A|`, exact cost `log2 q` bits, total cost over a network
  `log2 prod_e q_e` (the `ROUND19_BRIEF.md` finite-network model);
* a kernel family has meet partition `ker(x -> (m_i(x))_i)`; a vertex may send
  any message coarser than the meet of its incoming messages (local kernel
  containment), fan-out is free, and an output `F: X -> Y` is decodable iff the
  meet of the incoming kernels refines `ker(F)`;
* a **relation** `R subset X` is represented by the indicator message `1_R`,
  whose kernel is the two-block partition `{R, X \ R}` (one block when `R = X`
  or `R = empty`).

Two immediate exact facts, both verified by enumeration
(`checks.kernel_language_simulation_and_counting.relation_kernel_table`):

* `ker(1_R) = ker(1_{X \ R})`: **the kernel language represents a relation only
  up to complementation**;
* the number of distinct indicator kernels on an `N`-point universe is
  `1 + S(N,2) = 2^(N-1)` (verified: 4 kernels for `N = 3` from 8 relations, 8
  kernels for `N = 4` from 16 relations).

### 1.2 CSP instances

A **normalized finite CSP instance** is `(V, D, R)`: variables `V`, finite
nonempty integer domains `D_v`, distinct scopes `S` (sorted tuples of
variables) each with a relation `R_S subset prod_{v in S} D_v`.  The
**assignment space** is `W = prod_{v in V} D_v`, the **solution set**
`sol = {w in W : w|_S in R_S for all S}`, the **indicator behavior**
`1_sol: W -> {0,1}`.  Scopes are distinct by construction, so "a partial
assignment is consistent" unambiguously means: it satisfies every relation
whose scope lies inside the assigned set.

A **scope hypergraph** has scope set `E`; its **primal graph** joins variables
that occur in a common scope; its **treewidth** is the minimum over variable
elimination orders of the maximum induced neighbour count.

**Running intersection property (RIP).**  A spanning tree `T` on `E` satisfies
RIP iff for every variable the scopes containing it induce a connected subtree
of `T`; such a `T` is a **join tree**.  A hypergraph is **alpha-acyclic** iff it
has a join tree (cross-checked here against GYO reduction on the 15 scope
families over three variables).

### 1.3 The six hierarchies (each defined independently)

| tag | data | condition |
|-----|------|-----------|
| `POC` | relations on scopes | for every scope pair `(S,T)` with nonempty overlap: `proj_{S cap T}(R_S) = proj_{S cap T}(R_T)` (empty overlap declared vacuous) |
| `NVE(k)` | relations on scopes | every assignment to `A subset V`, `|A| <= k`, satisfying all relations with scope in `A`, extends to any `v not in A` while satisfying all relations with scope in `A + {v}` |
| `MC` | relations on scopes | `proj_S(sol) = R_S` for every scope `S` |
| `HOL` | bijections `phi_ij: D_u -> D_u` on a collapsed-cycle cover plus marginals `M_i subset D_u` | `phi_ij(M_i) = M_j` on all three cover pairs; holonomy `h = phi_31 phi_23 phi_12`; holonomy group orbits on `D_u` |
| `PAM` | local partitions `sigma_S` of the scope state sets `D_S` over `W` | exists a joint kernel `rho` of `W` with marginals `ind_rho(S) = sigma_S`, where `ind_rho(S)` is the partition of `D_S` generated by the pairs `(w|_S, w'|_S)` over `w rho w'` |
| `MAT` | affine subspaces `R_S subset GF(2)^S` | exists an affine subspace `U subset GF(2)^V` with `proj_S(U) = R_S` for all `S` (linear-message special case of matroid amalgamation) |

`NVE(k)` is stated quantificationally so that no `(i,j)`-consistency
convention is imported; it is the next-variable extension condition at level
`k`.  Note `NVE(k)` is *monotone decreasing in `k`* (higher `k` is stronger),
so `NVE(2)` can fail on a tree where `NVE(1)` holds (verified:
`checks.hierarchy_definitions_and_inclusion_table.evaluated_instances`).

## 2. Theorems

**T1 (join-tree gluing).**  *Let `H = (V,E)` have a join tree `T` and let
`(R_S)` be nonempty relations satisfying `POC`.  Then `MC` holds.*
Proved by the subtree induction in `sections.THEOREMS["T1-join-tree-gluing"]`:
root `T`; the claim is
`proj_{f cap p}(join_{g in T_f} R_g) = proj_{f cap p} R_f` for a node `f` with
parent `p`, by induction on `|T_f|`; the only facts used are (i) RIP, which
forces the subtrees below `f` to interact only through the separators
`f cap c_i` and to contain no variable of `T_{c_i} cap f` outside `c_i`, and
(ii) `POC`, which identifies `proj_{f cap c_i} R_{c_i}` with
`proj_{f cap c_i} R_f`.  Taking `e` as the root gives `proj_e(join R) = R_e`.
Verified exhaustively: path `{ab, bc}` 256 families, star `{ab, bc, bd}` 4096
families, `POC = MC` in every case (`POC_not_MC = 0`, `MC_not_POC = 0`).

**T2 (adjacent agreement).**  *Under RIP, agreement on tree-adjacent
overlapping scopes implies agreement on all overlapping scope pairs; without
RIP it does not.*  Proof: `S cap T` is contained in `S cap e_1` for the first
edge of the path `S = e_0, ..., e_k = T`, so the projections can be shuffled
along the path.  Verified on the 3-bag RIP chain `{ab}, {abc}, {ac}` (65536
triples examined, 256 with adjacent agreement, all 256 also all-pairs
consistent, 0 counterexamples) and refuted without RIP by the non-RIP path
`{ab} - {bc} - {ac}` with `R_ab = {(0,0)}`, `R_bc = {(0,1)}`,
`R_ac = {(1,1)}`: adjacent agreement holds on both tree edges while
`proj_a R_ab = {0}` and `proj_a R_ac = {1}`.

**T3 (RIP is necessary).**  *`POC` does not imply `MC` without RIP.*  Witness:
`{ab}, {bc}, {ac}` with `R_ab = {a=b}`, `R_bc = {b=c}`, `R_ac = {a != c}`:
`POC` holds (all three overlaps are single variables with full projections),
`sol = empty`, `MC` fails.  All three spanning trees of the scope intersection
graph fail RIP (each has a middle scope missing the variable shared by the
endpoints), the hypergraph is not GYO-reducible, and its treewidth is 2.
Exhaustive counts over the 4096 triangle families: 406 `POC`, 166 `MC`, 240
`POC`-but-not-`MC` (4 unsatisfiable, 236 satisfiable; all 240 have nonempty
relations); the unique `MC`-and-unsatisfiable family has all three relations
empty.  4-cycle analogue: `{ab},{bc},{cd},{da}` with three equalities and one
inequality: `POC` holds, `sol = empty`, `MC` fails, no join tree, treewidth 2.

**T4 (width-consistency).**  *If `(T, {B_u})` is a tree decomposition with
`|B_u| <= w + 1` and every scope inside a bag, and the instance satisfies
`NVE(w)`, then `MC` holds; in particular `NVE(nvars - 1)` implies
satisfiability.*  Proof: root `T`; build bag tuples variable by variable inside
each bag — at every step the assigned set `A` has `|A| <= |B_c| - 1 <= w` and
satisfies all relations inside `A`, so `NVE(w)` extends it; RIP of the
decomposition makes distinct subtrees agree on the parent separator.  The
corollary takes the single bag `V`, `w = nvars - 1`.  Verified exhaustively:
width 1 — path (256) and star (4096) have `NVE(1) => MC` with no exception
(`NVE_1 = 49`, `MC = 100` on the path; `NVE_1 = 343`, `MC = 784` on the star;
`MC` does *not* imply `NVE(1)`: 51 and 441 counterexamples); width 2 — triangle
(4096): `NVE(2) => MC` (0 exceptions), `NVE(2) => satisfiable` (0 exceptions),
while `NVE(1) => MC` fails in 240 families and `NVE(1) => satisfiable` fails in
4.

**T5 (canonical amalgam criterion).**  *With `rho0 = meet_S
pullback(sigma_S)`, a joint kernel `rho` with marginals `sigma_S` exists iff
`ind_{rho0}(S) = sigma_S` for all `S`.*  Proof: any amalgam must satisfy
`rho <= rho0` (else a `rho`-pair would put two different `sigma_S`-classes in
one marginal class), marginals are monotone in the joint kernel, and every
generator pair of `sigma_S` realises inside `ind_{rho0}(S)`.  Counts over the
3375 partition triples on the 8-state space: 503 amalgamable, 2872 defective
(histogram by number of defective scopes: 1221 / 1131 / 520); a declared
16-triple sample agrees with brute-force search over all 4140 partitions of
`W`.  Defect witness: `sigma_ab = sigma_bc =` "by the second coordinate",
`sigma_ac =` parity — no joint kernel exists and `ind_{rho0}` is discrete
(4 classes) against the declared 2.  Defects are always *forced separations*
(`ind_{rho0}` strictly finer than the declared `sigma`), the dual of the
relation-level defect where a tuple has no global extension.

**T6 (holonomy coboundary).**  *(a) `HOL`-consistency forces the holonomy
`h = phi_31 phi_23 phi_12` to fix `M_1`, and `M_1` is a union of orbits of
`<h>`.  (b) The relabeling datum is a coboundary iff `h = identity`, and then
`HOL` is `POC`.*  Proof: chain the three defining equations; telescope the
cycle product; conversely from `h = id` set `psi_1 = id`, `psi_2 = phi_12`,
`psi_3 = phi_23 phi_12`.  Verified over all `6^3 = 216` bijection triples on a
3-element domain: 36 identity holonomies, 108 transpositions, 72 three-cycles;
864 `HOL`-consistent marginal triples, of which 480 are `POC` and 384 have
proper nonempty non-`POC` marginals; `h(M_1) = M_1` holds in every case,
marginals are unions of orbits in every case, and coboundary `<=> h = id`
holds in every case.  Invariant-subset counts by holonomy kind: 8 (identity),
4 (transposition), 2 (three-cycle) — a three-cycle holonomy admits only the
trivial marginals `empty` and `D_u`.

**T7 (kernel universality).**  *Every finite behavior `F: X -> Y` is realized
by the kernel language at exact cost `log2 |image(F)|` bits (one edge with
message `1_{ker F}`); nothing is cheaper.  Hence every finite CSP instance is
simulated at cost 0 or 1 bit on `X = W`.*  Lower bound: any edge set
separating source from output carries partitions whose meet refines `ker(F)`,
so the class-count product is at least `|image F|`.  Exact cost table
(`checks.kernel_language_simulation_and_counting.cost_rows`):

| instance | `|W|` | constraints | `sol` | exact kernel cost | indicator coding | scope-projection coding |
|----------|-------|-------------|-------|-------------------|------------------|-------------------------|
| `triangle_parity` | 8 | 3 | 0 | 0 bits (product 1) | 3 bits (product 8) | 6 bits (product 64) |
| `triangle_all_equalities` | 8 | 3 | 2 | 1 bit (product 2) | 3 bits (product 8) | 6 bits (product 64) |
| `path_equality` | 8 | 2 | 2 | 1 bit (product 2) | 2 bits (product 4) | 4 bits (product 16) |
| `single_empty_relation` | 4 | 1 | 0 | 0 bits (product 1) | 0 bits (product 1) | 2 bits (product 4) |

The meet of the individual indicator kernels refines the solution indicator in
every row, the meet of the *scope-projection* kernels is the discrete partition
of the assignment space in every row (so the flat scope-projection coding is
always exact whenever the scopes cover `V`; what the join-tree condition buys
is *local tree-shaped* message passing, not exactness of the flat coding), and
the minimum over all partitions of `X` refining the target is attained exactly
at the target partition itself (verified by enumerating all `Bell(4) = 15` and
`Bell(8) = 4140` partitions).

**T8 (counting obstruction).**  *Representing all `2^(2^n)` relations on `n`
Boolean variables needs a universe with `Bell(N) >= 2^(2^n)`; the exact least
sizes are `N = 3, 5, 7` for `n = 1, 2, 3` (assignment spaces `2, 4, 8`), and
`Bell(N) <= N^N` gives `N log2 N >= 2^n`, hence `N >= 2^n / n` whenever
`N <= 2^n`.*  So the universality of T7 is purchased with an exponentially
large universe that the declared cost model does not charge — reported here as
a separate declared fact, not absorbed silently.

**T9 (orientation blindness).**  *The kernel language cannot see the
relation-level gluing obstruction.*  For the triangle parity instance
(`R_ab = {a=b}`, `R_bc = {b=c}`, `R_ac = {a != c}`: `POC`, `sol = empty`, `MC`
fails) and for the satisfiable instance obtained by replacing `R_ac` with its
complement, the three local indicator partitions of the scope state sets are
*identical* — all equal to the parity partition `(0,1,1,0)` — the corresponding
partition datum is amalgamable (T5) with canonical joint kernel of four blocks
`(0,1,2,3,3,2,1,0)` (block sizes 2,2,2,2), and the oriented all-satisfied cell
is empty in the first case and has size 2 in the second.  Resolution:
`ker(1_R) = ker(1_{X \ R})` forgets the block orientation, and orientation is
exactly what the relation-level join-tree obstruction turns on.

## 3. Linear / affine (MAT) results

`GF(2)` affine subspaces on a two-variable scope: 12 (`empty`, 4 points,
6 lines, the full space).  All `12^3 = 1728` family triples on the triangle:
66 `POC`, 50 `MC`, 16 `POC`-but-not-`MC`; every one of the 16 has an exact
obstruction certificate — 4 GF(2) dependency circuits, 12 projection
defects.  Named witness: `R_ab = {a=b}`, `R_bc = {b=c}`, `R_ac = {a != c}`, the
combined equation system has rank 2 and the circuit
`a+b=0, a+c=1, b+c=0` (lhs sum `0`, rhs sum `1`).  Flip `R_ac` to `{a=c}`:
`MC` holds with 2 solutions.  Join-tree control: on the path `{ab, bc}`, all
144 affine family pairs have `POC = MC` (44 of 144 pairwise consistent, 0
exceptions), as T1 predicts.

## 4. Structural (treewidth / alpha-acyclicity) results

Exact treewidth table: path `{ab,bc}` 1; star `{ab,bc,bd}` 1; triangle 2;
4-cycle 2; single scope `{a,b,c}` 2; RIP chain `{ab},{abc},{ac}` 2.  Over the
15 scope families on `V = {a,b,c}`: join-tree existence and GYO reducibility
coincide in all 15; `treewidth <= 1` implies a join tree in all 15; 8 families
have a join tree *and* treewidth 2 (e.g. the single scope `{a,b,c}`); 1 family
is alpha-cyclic with treewidth 2 (the triangle).  Hence **alpha-acyclicity and
bounded treewidth are incomparable**, while `treewidth <= 1` implies
alpha-acyclicity on the enumerated domain.

## 5. Hierarchy cells on the triangle (4096 families)

| `POC` | `MC` | `NVE(1)` | `NVE(2)` | satisfiable | families |
|-------|------|----------|----------|-------------|----------|
| 1 | 1 | 1 | 1 | 1 | 103 |
| 1 | 1 | 0 | 0 | 1 | 62 |
| 1 | 1 | 0 | 0 | 0 | 1 |
| 1 | 0 | 1 | 0 | 1 | 236 |
| 1 | 0 | 1 | 0 | 0 | 4 |
| 0 | 0 | 0 | 0 | 1 | 1996 |
| 0 | 0 | 0 | 0 | 0 | 1694 |

No other cell occurs: `NVE(2) => MC => POC` holds in all 4096 families, and `MC`
does not imply `NVE(1)` (63 families) nor `NVE(2)` (the same 63), so the
hierarchy is strict at both ends.

## 6. Inclusion table (proved or refuted with witnesses)

Proved: `MC => POC`; `POC and join tree => MC` (T1); `HOL with trivial
holonomy => POC` (T6b); `NVE(w) => MC` for treewidth `w` (T4);
`NVE(nvars-1) => satisfiable` (T4); `treewidth <= 1 => join tree` (enumerated);
`join tree <=> GYO acyclic` (enumerated); affine amalgam `=> MC` (linear case
of MAT).

Refuted (explicit witnesses in
`checks.hierarchy_definitions_and_inclusion_table.inclusion_table`):
`POC => MC` (triangle parity); `HOL => POC` (nontrivial holonomy with
non-`POC` marginals); `NVE(1) => MC` (triangle parity, 240 families);
`MC => NVE(1)` (`single_empty_relation`; 51 path families, 441 star families,
63 triangle families); `MC => satisfiable` (`single_empty_relation`;
the unique all-empty triangle family); `join tree => treewidth <= 1` (single
scope `{a,b,c}`); `PAM amalgamable => MC` (orientation blindness, T9).

## 7. Open questions and honest limits

* **O1** Is `POC => MC` on a hypergraph equivalent to alpha-acyclicity for
  *all* hypergraphs with at least three scopes?  Only the join-tree direction
  is proved for all hypergraphs; the parity construction gives the failure
  around any alpha-cycle, but a global characterisation is not proved here.
* **O2** Exact minimum kernel cost of a CSP indicator for a fixed topology with
  bounded per-edge capacities: separator counts are exact on join trees, the
  general bounded-capacity optimum is not determined.
* **O3** General matroid amalgamation (three matroids on a 3-cycle can be
  pairwise amalgamable without a global amalgam): only the GF(2) affine case is
  tested here; the two-matroid theorem is background.
* **O4** T4 is proved for all `w` but verified exhaustively only for `w = 1, 2`
  at domain size 2.
* **O5** Relational width `(2,3)`-consistency and the bounded-width dichotomy
  are not addressed; the lane is purely set-theoretic.

Honest limits: all enumerations are domain size 2 and at most 4 variables; the
holonomy is a finite permutation-group computation on a collapsed-cycle cover,
not a cohomology group; `MAT` is the linear special case; `SOURCES` are
background citations recorded without fetching; the declared cost model does
not charge the universe size, which is the central caveat of the positive
universality answer.

## 8. Sources

Background only, recorded with caveats in `sections.SOURCES` (no fetch tool was
available in this lane): BFMY1983 (join tree / alpha-acyclicity), GYO
reduction (1983), FREUDER1985 (k-consistency and width), DECHTER2003 (induced
width, adaptive consistency), YANNAKAKIS1981 (join-tree construction),
BARTOKOZIK2009 (bounded width), OXLEY2011 (matroid amalgamation),
ABRAMSKYBRANDENBURGER2011 (sheaf gluing).  Every quantitative statement in this
lane is proved or computed here.

## 9. Data layout

`run_all.py` writes `data/results.json` (definitions, sources, theorems, the 10
checks, summary) and `manifest.json` (claim ids, check count, parameters, caps,
SHA-256 of every lane source, the test file and the results file).
