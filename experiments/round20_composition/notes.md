# Round-20 lane `round20_composition` — exact composition

Owner: `round20-composition`; claim prefix `R20COMP-`; round 20.
Owned paths: `experiments/round20_composition/**` and
`tests/test_round20_composition.py` only.  Sibling files and root documents
are read only as committed text/JSON/TSV; nothing is imported from siblings.

## 0. Short verdict

* **Deliverable (a) — partial histories and continuations.**  Histories and
  admissible continuations are partial maps on a finite carrier.  Domain+value
  equality `==_d` is an equivalence relation; agreement where both defined
  (`~`) is reflexive and symmetric but not transitive, with an exact minimal
  witness at `X={0}`, `V={0,1}`.  A minimal congruence/canonicity failure is
  recorded: `~` is not a congruence, and its transitive closure is universal,
  so no value function is well defined on the quotient.  Residuals
  `Res(h) = {c in Adm : c ~ h}` are compatibility neighbourhoods; for
  compatible histories they are union-interval, the `(Phi, Psi)` pair is a
  Galois connection with an idempotent closure operator, and with `Adm` the
  proper total colourings of a finite graph residuals are exactly the proper
  colouring extensions of proper partial colourings.
* **Deliverable (b) — constraint hypergraphs / join trees.**  Under running
  intersection (join tree `T`), global solutions correspond exactly to
  separator-consistent local families, and gluing is a constructive witness
  recovery.  Without running intersection the theorem fails (triangle
  hypergraph).  Execution-DAG acyclicity and constraint-hypergraph
  alpha-acyclicity are logically incomparable.  The acyclicity hierarchy
  `Berge ⊊ alpha ⊊ chordal-primal ⊊ all` and the consistency hierarchy
  `Global = SepLocal(T)` (under RIP), `Global ⇒ SepLocal ⇒ SepNonempty`,
  `RelEq ⇒ SepLocal`, `RelEq ⇒ AC` (under RIP) are stated with exact strict
  witnesses.
* **Deliverable (c) — contextual equivalence and serial modular composition.**
  Types are interface representations with exact rational conversion costs
  `w` and min-plus closure `w*`; `K_F(a,b)` is the exact minimum cost of a
  serial chain of declared modules and conversions realizing logical partial
  map `F`.  The min-plus composition inequality
  `K_{G2 o G1}(a,b) <= K_{G1}(a,tau) + K_{G2}(tau,b)` holds for every
  intermediate type `tau`; equality with the min-plus bound `M` is proved
  under a declared factor-separated hypothesis and confirmed exactly
  (`K = M = 5`).  Fusion (cost 2), bypass (cost 3) and shared state (cost 4)
  strictly beat the modular bound `M = 5`; two modules with equal scalar cost
  are separated by a context whose conversion costs are 1 and 3.
* **Deliverable (d) — Pareto resource composition.**  Three composition rules
  (serial-reuse, parallel, additive) are associative and commutative; Pareto
  fronts suffice for composition; scalarised lower bounds are valid but not
  tight; a ledger of exact counterexamples covers masking of strict
  dominance, unsupported Pareto points, per-module scalarisation failure,
  equal scalar sums and frontier sizes.
* **Deliverable (e) — exact bounded certificates and tests.**  All arithmetic
  is exact `int`/`Fraction`; caps are declared; 20/20 checks pass; tests are
  green; manifest hashes are verified; claims ledger `R20COMP-01..13`.

## (a) Deliverable 1 — partial-domain histories, continuations, residuals

### 1. Definitions

Let `X` be a finite nonempty carrier and `V` a finite value set.  A **partial
map** (a *history*, or a *continuation* with partial domain) is a map
`h: D_h -> V` with `D_h ⊆ X`, represented by a tuple over `X` with `-1` for
undefined points.

* **Domain+value equality** (`==_d`): `h ==_d h'` iff `dom(h)=dom(h')` and
  `h(x)=h'(x)` for all `x in dom(h)`.
* **Agreement where both defined** (`~`): `h ~ h'` iff for all
  `x in dom(h) ∩ dom(h')`, `h(x)=h'(x)`.
* **Conflict set**: `conflict(h,h') = {x in dom(h) ∩ dom(h') : h(x) != h'(x)}`;
  `h ~ h'` iff `conflict(h,h')` is empty.
* **Extension order**: `lo <=_ext hi` iff `dom(lo) ⊆ dom(hi)` and `hi` agrees
  with `lo` on `dom(lo)`.
* **Admissible continuation set** `Adm`: a declared finite set of partial maps
  (e.g. all total maps, or all proper total colourings of a graph).
* **Residual** of a history `h`: `Res(h) = {c in Adm : c ~ h}`.
* **Galois maps**: `Phi(H) = {c in Adm : c ~ h for all h in H}` and
  `Psi(X') = {h : c ~ h for all c in X'}`.

### 2. Theorems T1–T3

* **T1 (relations).**  On finite partial maps: `==_d` is an equivalence
  relation; `~` is reflexive and symmetric; `~` is not transitive whenever
  `|X| >= 1` and `|V| >= 2`.  *Minimal witness:* `X={0}`, `V={0,1}` with
  `empty ~ {0->0}`, `empty ~ {0->1}`, `{0->0} not~ {0->1}` (exactly 2 ordered
  transitivity violations; at `|V|=1` there are none).  In the extension
  order, `p ~ q` iff `{p,q}` has an upper bound, and then `p ∪ q` is the unique
  least upper bound.
  *Exact certificate:* carrier 2 (9 partial maps): `==_d` 0 violations; `~`
  reflexive/symmetric 0 violations and 64 ordered transitivity violations;
  729 scanned LUB triples (441 with compatible pairs), 0 failures.
* **T2 (congruence and canonicity).**  `==_d` is a congruence for partial
  composition (6561 quadruples, 0 failures).  `~` is preserved by partial
  composition on overlaps (0 failures) and by restriction to subdomains (243
  checks, 0 failures), but is not an equivalence, hence not a congruence.
  Its transitive closure `~*` is universal on finite partial maps (every two
  maps are joined through a map undefined on the conflict points, e.g. the
  empty map), so the value-at-point function on the single `~*`-class is
  ill-defined: `{0->0} ~* {0->1}` yet the values at `0` differ; all 4 distinct
  total behaviours collapse to one class.  Extension does **not** preserve
  compatibility: `empty ~ {0->0}` while the extension `{0->1}` is not `~`
  `{0->0}`.
* **T3 (residuals, Galois connection, colouring).**  With a declared finite
  `Adm`: if `h ~ h'` then `Res(h ∪ h') = Res(h) ∩ Res(h')`; if `h not~ h'`
  every common admissible continuation is undefined on `conflict(h,h')`
  (81 pairs, 0 failures).  `(Phi, Psi)` is a Galois connection:
  `H ⊆ Psi(X')` iff `X' ⊆ Phi(H)` (8192 checks for all 512 history subsets
  and 16 admissible subsets, 0 failures).  `cl(X') = Phi(Psi(X'))` is
  extensive, monotone and idempotent.  *Colouring instance:* with `Adm` the
  proper total colourings of a finite graph, `Res(p)` is exactly the set of
  proper total colourings extending the proper partial colouring `p`
  (0 failures over K2, P3, K3, P4, C4 with 1–3 colours).  Compatibility is
  not a Helly relation: on `P3` with 2 colours `p={0->0}` and `q={2->1}` are
  compatible (`dom` disjoint) with residuals `{(0,1,0)}` and `{(1,0,1)}`
  whose intersection is empty; on `K3` with 2 colours there are no proper
  total colourings at all.

Chromatic counts obtained exactly (colours 1,2,3): K2 `(0,2,6)`, P3 `(0,2,12)`,
K3 `(0,0,6)`, P4 `(0,2,24)`, C4 `(0,2,18)`.

## (b) Deliverable 2 — join-tree theorem, hierarchy, acyclicity

### 3. Definitions

A **constraint hypergraph** is a finite `(V, E)` with nonempty hyperedges
`S ⊆ V`.  A **join tree** is a tree `T` on the hyperedge indices such that for
every variable `v` the set of hyperedges containing `v` induces a connected
subtree (running intersection property, RIP).  A hypergraph is
**alpha-acyclic** iff it admits a join tree, **Berge-acyclic** iff its
variable/hyperedge incidence graph is a forest, and **chordal-primal** iff its
primal graph is chordal.

For relations `R_S` on scopes `S`:

* `Global`: there exists `sigma: ∪E -> D` with `sigma|_S in R_S` for all `S`.
* `SepLocal(T)`: there exists a local family `{sigma_S in R_S}` agreeing on
  `S ∩ S'` for every tree edge `(S, S')`.
* `SepNonempty(T)`: for every tree edge the two separator projections have
  nonempty intersection.
* `RelEq(T)`: for every tree edge the two separator projections are equal and
  all `R_S` nonempty.
* `AC`: all `R_S` nonempty and every shared variable has equal single-variable
  projections in all constraints containing it.

### 4. Theorems T4–T6

* **T4 (join-tree gluing).**  If `H` has a join tree `T`, then `Global`
  implies `SepLocal(T)` by restriction, and conversely a separator-consistent
  local family is glued by `sigma(v) = sigma_S(v)` (any hyperedge `S`
  containing `v`; well-defined by RIP and separator consistency) into a
  global solution.  This is constructive witness recovery.  *Exact
  certificate:* all 6 acyclic pair hypergraphs on 3 variables and all 816
  Boolean binary relation systems: 0 failures; 1632 separator-consistent
  families glued and verified, 0 failures.
* **T5 (RIP failure and acyclicity distinctions).**  The triangle hypergraph
  `{{0,1},{0,2},{1,2}}` has no join tree (all 3 candidate trees violate RIP).
  For each candidate tree, 402 of the 4096 Boolean binary relation systems
  have a separator-consistent local family but no global solution (witness
  masks `(1,1,2)` and its images).  Execution-DAG acyclicity and
  constraint-hypergraph alpha-acyclicity are logically incomparable: the
  acyclic DAG with edges `a->b`, `b->c`, `a->c` has the triangle as constraint
  hypergraph (not alpha-acyclic), and a self-loop or 2-cycle execution graph
  has a single acyclic hyperedge.
* **T6 (hierarchies).**
  *Structural:* `Berge-acyclic ⊊ alpha-acyclic ⊊ chordal-primal ⊊ all`.
  Exact capped counts: `n=3`, at most 3 edges: 63 hypergraphs with 47 Berge,
  62 alpha, 63 chordal; `n=4`, at most 3 edges: 575 hypergraphs with 286
  Berge, 549 alpha, 575 chordal.  Strictness witnesses: `{{0,1},{0,1,2}}` is
  alpha but not Berge; the triangle pairs are chordal-primal but not alpha.
  *Consistency:* unconditionally `Global ⇒ SepLocal(T) ⇒ SepNonempty(T)` and
  `RelEq(T) ⇒ SepLocal(T)`; under RIP `Global ⇔ SepLocal(T)` (816 systems,
  0 failures) and `RelEq(T) ⇒ AC`.  All four unconditional/hypothesis
  implications are checked exhaustively over 4912 relation systems and all
  candidate trees with 0 failures.  On the nonempty acyclic pair family
  (720 systems), `RelEq = AC = 342 ⊆ Global = SepLocal = SepNonempty = 666`,
  strict in 324 systems.  Declared 4-variable witnesses: `W1` (separator
  `{1,2}`, `x1=x2` vs `x1≠x2`) has `AC` true and `RelEq/SepLocal/SepNonempty/
  Global` false; `W2` (tree path with `x1=0`, `x1=x2`, `x2=1`) satisfies RIP
  and `SepNonempty` but not `SepLocal/Global`; `W3` has `SepNonempty` true and
  `AC` false.  Hence `AC` is incomparable with `SepLocal`, `SepNonempty` and
  `Global`.

## (c) Deliverable 3 — contextual equivalence and min-plus composition

### 5. Definitions

A **type** is a representation tag `tau` of a finite logical carrier `D`
(`|D| <= 3`).  A **conversion** `tau -> sigma` is the logical identity with
declared exact cost `w(tau, sigma)`; `w*` is its min-plus (Floyd–Warshall)
closure.  An **atomic module** is `(in_type, out_type, f, c)` with logical
partial map `f: D -> D` and exact cost `c`.  A **serial program** is a chain
of atomic modules with conversions between consecutive types.  `K_F(a,b)` is
the exact minimum total cost of a serial program realizing logical behaviour
`F` with boundary types `a` and `b`; it is computed by exact Bellman–Ford
min-plus shortest paths on the finite state graph `(behaviour, wire_type)`.

A **context** `C = (ext_in, ext_out, post)` converts `ext_in -> in(M)`, applies
the hole module `M`, converts `out(M) -> ext_out`, and applies the declared
backend `post`.  Its closed behaviour is `post o behavior(M)` and its closed
cost is the exact sum of conversion and module costs.  **Behavioural
equivalence** is equality of logical behaviour; **contextual equivalence**
`=_ctx` is equality of closed behaviour and closed cost over a declared finite
context family.

### 6. Theorems T7–T9

* **T7 (contextual equivalence).**  Behavioural equivalence is a congruence
  for serial composition and backend contexts (1458 checks, 0 failures).
  Contextual equivalence over the declared context family is an equivalence
  relation (0 violations); behavioural equality together with equal interface
  type and equal scalar cost implies it.  Equal scalar cost does **not**
  determine contextual equivalence: modules `P` (`raw->raw`, identity, cost 1)
  and `Q` (`dual->dual`, identity, cost 1) have equal scalar cost and equal
  logical behaviour, yet the external `raw->raw` context costs 1 for `P` and
  `3` for `Q` (`w*(raw,dual)=1/2`, `w*(dual,raw)=3/2`).  Distinct behaviours at
  equal scalar cost are separated by a nontrivial backend context.
* **T8 (min-plus composition theorem).**  For every intermediate type `tau`,
  `K_{G2 o G1}(a,b) <= K_{G1}(a,tau) + K_{G2}(tau,b)` (exhaustive at carrier
  3: 36864 finite right-hand side terms checked out of 262144 type-checked
  terms, 0 failures); if the min-plus
  bound `M(a,b) = min_tau [K_{G1}(a,tau)+K_{G2}(tau,b)]` is finite then
  `K_{G2 o G1}(a,b) <= M(a,b)`.  `K_id(a,b) = w*(a,b)` on the declared
  libraries (0 failures).  *Exactness hypothesis:* if the declared library is
  factor-separated for `F = F2 o F1` (every optimal realization passes through
  the intermediate behaviour `F1`), then `K_F(a,b) = M(a,b)`.  On the declared
  sealed library (`F1=(0,0,1)` cost 2, `F2=(1,2,0)` cost 3, boundary
  `(raw,raw)`): `K_F = 5 = M`, and the optimal path is `M1` then `M2`, passing
  through `F1`.
* **T9 (strict gaps).**  For the same factorization (`F=(1,1,2)`, `M = 5`):
  a fused module with behaviour `F` costs 2; a bypass module `h=(1,2,2)` with
  `h o F1 = F` costs 1, so `F` is realized as `h o F1` at cost 3; a declared
  non-serial shared-state program (two instances sharing one state cell, logic
  cost 3 plus one shared cell of cost 1) costs 4.  All three are strictly
  below `M = 5`, and the shared-state macro is certified non-serial because
  `4 < 5` is below the exact serial minimum.

## (d) Deliverable 4 — Pareto resource composition

### 7. Theorems T10–T11

* **T10 (rules, fronts, bounds).**  The `serial_reuse` `(d1+d2, max(s1,s2))`,
  `parallel` `(max(d1,d2), s1+s2)` and `additive` `(d1+d2, s1+s2)` rules are
  associative and commutative with identity `(0,0)`.  Pareto fronts suffice:
  `front(rule(A,B)) = front(rule(front(A), front(B)))` for all 225 subset
  pairs of a 4-profile universe per rule (0 failures).  For the parallel rule,
  for `p in A`, `q in B`,
  `wd*max(d_p,d_q)+ws*(s_p+s_q) >= wd*d_p+ws*s_p+ws*s_q`, giving the valid
  lower bound
  `LB = max(min_A(wd d + ws s)+min_B(ws s), min_A(ws s)+min_B(wd d + ws s),
  min_A(wd d/2 + ws s)+min_B(wd d/2 + ws s))`.
  Valid on all 455625 checks (225×225 front pairs × 9 integer weight pairs,
  0 violations) and not tight: witness
  `A={(1,0)}`, `B={(0,1),(2,0)}`, weights `(1,1)`, `LB = 3/2 < 2`.
* **T11 (counterexamples, all refuted by exact witnesses).**  (i) *Masking:*
  `(3,2)` strictly dominates `(2,2)` yet both compose with `(5,0)` under the
  parallel rule to `(5,2)`.  (ii) *Unsupported point:* `(3,3)` in
  `{(0,5),(3,3),(5,0)}` is Pareto-optimal but never a weighted-sum minimiser
  for nonnegative integer weights in `[0,10]` (and for all nonnegative real
  weights by the two incompatible inequalities `3 mu <= 2 lambda` and
  `3 lambda <= 2 mu`).  (iii) *Per-module scalarisation failure:*
  `A={(1,0)}`, `B={(0,1),(1,0)}`, weights `(2,1)`: minimising each factor
  gives composite cost 3, while the true composite optimum is 2 at the
  non-minimal factor choice `(1,0)`.  (iv) *Equal scalar sum:* `(1,4)` and
  `(3,2)` both sum to 5 and are Pareto-incomparable.  (v) *Frontier sizes:*
  additive composition of `{(0,1),(1,0)}` with itself yields a 3-point front
  (larger than each factor); parallel composition of `{(1,0)}` with
  `{(0,1),(1,0)}` yields the single point `(1,0)`.

## 8. Open problems

Q1 exact characterisation of libraries satisfying the min-plus equality;
Q2 all-n coincidence of `AC`/`SepNonempty`/`SepLocal`/`RelEq`; Q3 canonicity
for restricted admissible sets `Adm`; Q4 worst-case Pareto front size under
repeated composition; Q5 exact `K_F^general` over unrestricted circuit
classes; Q6 bridge from the partial-domain compatibility/residual theory to
the `ROUND19_BRIEF.md` finite-network organization gap.

## 9. Caps, exact arithmetic and residual risks

* **Caps.**  Partial maps `|X|<=2`, `|V|<=2` (minimal witness `|X|=1`,
  `|V|=2`); composition quadruples carrier 2; colouring `n<=4`, colours `<=3`;
  hypergraphs `n<=4`, edges `<=3`; CSP pair hypergraphs `n=3`, 4096 triangle
  systems; type set 4, logical carrier 3, 256 min-plus states; Pareto
  coordinate `<=4`, front `<=3` points, weights `<=5`.
* **Arithmetic.**  Exact `int`/`Fraction` only; AST tests ban float/complex
  literals, `float`/`round` calls, and `math`/`random`/`time`/`datetime`/
  `secrets`/`numpy`/`scipy`/`statistics`/`decimal`/`cmath`, plus all sibling
  imports in lane code.
* **Residual risks.**  Every enumeration certifies a finite statement only;
  all-n claims are the symbolic theorems T1–T11 with their declared
  hypotheses.  The min-plus equality direction needs the factor-separated
  hypothesis; the shared-state gap is a declared macro, not an unrestricted
  circuit optimum.  The Pareto lower bound is valid but not tight; the
  unsupported-point statement is verified over nonnegative integer weights
  `0..10` and proved for all nonnegative real weights by the recorded
  inequalities.  No physics, quantum, hardness or completed-theory claim is
  made.
