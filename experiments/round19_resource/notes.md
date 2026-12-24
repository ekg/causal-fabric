# Round-19 lane `round19_resource` (R19RES-): exact resource theory for finite deterministic spacetime networks

This lane is self-contained.  Owned paths are `experiments/round19_resource/**`
and `tests/test_round19_resource.py`; no sibling lane is imported or edited.
All evidence uses exact `int`/`Fraction`/set-partition arithmetic.  Bit costs
are exact symbolic `log2(Q)` where `Q` is an integer class-count product, with
exact floor/ceil integer data.  Bounded enumerations certify only the declared
finite caps in `CAPS` (`results.json`); all statements labelled analytic below
hold for every finite instance of the declared model.

## 1. Declared models and resource signatures

The shared BRIEF base model is refined explicitly (R19RES-01).  A finite
behavior is a finite-set map `F: X -> Y` (or tuple of outputs); `q=|im F|`.
An edge message map is identified with its kernel partition `pi_e` of `X`, with
class count `q_e=|image(m_e)|`.  An internal vertex obeys
`meet_{i in In(v)} ker(m_i) subseteq ker(m_e)` for each outgoing edge; an
output boundary obeys the analogous containment for `F_j`.  Source edges are
arbitrary functions of the global input in BASE; an optional declared
`source_legs` set restricts a source edge to a declared subset of input
coordinates (used for PRODUCT and the shared-XOR regularization certificate).

Resource signature fields (13): `depth` (longest edge path), `internal_vertices`,
`edges`, `source_edges`, `active_edges` (q_e>=2; interaction edges),
`interaction_vertices`, `max_classes` (max_e q_e), `sum_classes` (sum_e q_e),
`comm_product = prod_e q_e` (total communication bits `log2(comm_product)`),
`local_max_table` and `local_sum_table` (over internal vertices,
`prod_{i in In(v)} q_i`), `max_span` and `active_span` under a declared line
geometry.  Boundary source/output functions are uncharged in BASE; `/LOCAL_CAP`
charges internal table caps, `/LOCALITY` caps edge span, `/BROADCAST` charges a
declared group of equal-message copy edges once.  Fanout copies are free in
local computation but are distinct charged edges in BASE.

Definitions.  For a finite behavior `F` and declared universe `U` (a set of
topologies, caps and model variants), the achievable resource region is
`C_U(F) = { rho(R) : R is a realization of F in U }`.  Its lower boundary is
the set of Pareto-minimal vectors under declared coordinates; a tradeoff
relation is an exact constraint such as `prod_{e in C} q_e >= q` or
`max_classes >= ceil(q^{1/|C|})`.

## 2. Exact lower bounds: cut/interface and path monotonicity (R19RES-02)

**Theorem T1 (cut/interface class-count bound, analytic, all finite DAGs).**
Let `C` be any edge cut separating the boundary input from all output
boundaries.  If two inputs agree on every message in `C`, then by induction in
topological order downstream of `C` they agree on every downstream edge message
and every output value.  Hence the meet of the partitions on `C` refines
`ker(F)`, so with `k=|C|` and joint output class count `q`:

- `prod_{e in C} q_e >= q` (total bits across `C >= log2 q`);
- `max_{e in C} q_e >= ceil(q^{1/k})` (exact integer root);
- `sum_{e in C} q_e >= min_sum_k(q,k,1)` (exact integer minimization);
- if `q >= 2`, `C` contains at least one active edge.

For multi-output boundaries `q` is the number of joint output tuples.  All
integer bounds are computed exactly in `core.py` (`ceil_root`, `min_sum_k`,
`min_product_cap`).  Finite certificates in `results.json` verify every
enumerated vector satisfies T1 on declared source and minimum cuts.

**Theorem T2 (path monotonicity, analytic).**  At any vertex,
`q_e <= prod_{i in In(tail(e))} q_i`; along a single-edge path class counts are
non-increasing.  A chain therefore cannot refine information from its source
edge.  Consequently a chain realization of `F` has every edge class count
`>= q_F`; a serial chain cannot implement a factorized low-memory encoding.
Exact chain2/chain3 `id4` enumerations confirm unique minimum vectors
(`comm_product` 16 and 64).

## 3. BASE collapse and exact q-only achievable region (R19RES-03)

**Theorem T3 (BASE collapse/star normal form, analytic).**  In BASE every edge
message is by induction a function of the joint source-edge messages, so `F` is
a function of the joint source messages.  An uncharged output decoder can
recompute `F` directly from those source messages.  Deleting internal vertices
and edges yields a depth-1 star with the same source messages and coordinatewise
no larger `depth, internal_vertices, edges, active_edges,
interaction_vertices, max_classes, sum_classes, comm_product, local tables`;
only an edge span under declared geometry can grow.  Thus in BASE internal
vertices/depth are pure overhead, and increasing depth never compensates for a
resource.

**Theorem T4 (BASE exact region, analytic).**  For fixed `F` with `q` classes
and `n=|X|`, a star with source-edge capacities `c_i` realizes `F` iff there
are integers `1 <= a_i <= min(c_i,n)` with `prod_i a_i >= q`.  Hence the BASE
region and all optima depend only on `(q,n)`, not on finer structure of `F`.
Exact integer corollaries: minimum max class count with `k` edges is
`ceil(q^{1/k})`; minimum active edges under memory cap `M` is `ceil_log_M(q)`;
minimum communication product under `M` is `min_product_cap(q,M)`; minimum
class-count sum is `min_sum_cap(q,M)`.

Tradeoff example (`q=6`): `M=6` needs `k=1, Q=6`; `M=3` needs `k=2,
Q=2*3=6, sum=5`; `M=2` needs `k=3, Q=2*2*2=8`, extra bit cost
`log2(8/6)=log2(4/3)`, sum=6.  Increasing the edge count or `M` compensates
for the other at these exact thresholds; increasing depth never helps.  More
`q` tables (`2,3,4,5,6,8,9,12`) are in `results.json` and cross-checked against
star enumerations (finite caps).

## 4. Serial composition (R19RES-04)

**Theorem T5 (boundary-gluing calculus, analytic).**  If `R1` realizes
`F1:X->Z` and `R2` realizes `F2:Z->Y`, replace each source message of `R2` by
the same deterministic function of the decoded output of `R1`.  All source,
vertex and output kernel containments persist because they hold for every
`z in im(F1)`.  The composed vector is exactly `combine_serial(v1,v2)`:
additive coordinates add, `source_edges` equals the first component's source
edges, max coordinates take max, `comm_product` multiplies.

Optimal cost is **not** additive: two `q=2` identity steps compose to
`depth=2, edges=2, comm_product=4` (2 bits), while the direct `id2` realization
is `depth=1, edges=1, comm_product=2` (1 bit).  The naive equality
`cost(F2 o F1)=cost(F1)+cost(F2)` is refuted.  T2 separately refutes serial
refinement of information.

## 5. Parallel product and direct sum (R19RES-05)

**Theorem T6 (PRODUCT exact region, analytic).**  In the declared PRODUCT
universe (disjoint union with coordinate-respecting source edges), realizations
of `F1 x F2` biject with pairs of component realizations; the resource vector is
`combine_parallel(v1,v2)` (depth max, additive coordinates sum, maxima max,
`comm_product` multiplies).  For `k` independent copies, `q_{F^{x k}}=q_F^k`.
Finite certificate: `id2 x id2` on 4 product inputs has a unique vector equal
to `combine_parallel` of two `id2` vectors.

**Theorem T7 (direct-sum non-additivity, analytic).**  For tagged disjoint
union `F1 |_| F2: (i,x)->(i,F_i(x))`, joint output classes are `q1+q2`, while
parallel product has `q1 q2`.  In BASE the exact region depends only on `q`
(T4), so bit cost is `log2(q1+q2)` rather than `log2 q1 + log2 q2`.  For
`q1=q2=3`, `log2 6 < log2 9 = 2 log2 3`.  Untagged disjoint union has
`q=max(q_i)` and also is not additive.  Naive direct-sum additivity is refuted.

## 6. Repeated execution, amortization, regularization (R19RES-06)

**Theorem T8 (independent amortization, analytic).**  For `F^{x k}` in
PRODUCT with `q_F^k` joint classes, the source cut gives total communication
`>= k log2(q_F)`; `k` copies attain it.  Additive coordinates scale exactly by
`k`; per-edge `max_classes` and batch parallel `depth` do not scale, while
concurrent physical memory is `k` times per-copy memory.  Per-instance bit cost
is exactly `log2(q_F)`: independent inputs give no amortization gain in BASE.
Exact Fraction/integer tables are recorded for `k=1..6`, `q=2,3,6`.

**Theorem T9 (shared-prefix/broadcast regularization, analytic).**  For one
shared internal vertex with table `T0` and `k` identical branches with table
`T1`, `local_sum_table(k)=T0+k T1`, amortized `T1+T0/k`, regularized infimum
`T1` (not attained for `T0>0`).  In BROADCAST, a shared message `q_h` broadcast
once plus `k` private messages `q_b` gives total bits
`log2(q_h)+k log2(q_b)`, amortized `log2(q_b)+log2(q_h)/k -> log2(q_b)`.
The XOR certificate (`q_h=q_b=2`) gives `k+1` total bits, amortized `1+1/k`,
and exact source-leg/output checks for `k<=4`.  In edge-charged BASE the same
copies cost `(q_h q_b)^k = 2^{2k}` bits, per-instance 2, no gain.  Thus
regularization gain is model-dependent; the naive claim that amortization
always reduces communication is refuted in edge-charged BASE.

## 7. Locality and local-computation constraints (R19RES-07)

**Chain/locality bound (analytic).**  Place input at 0 and output at `L` on the
integer line, edges span `<= R`.  Any path needs `>= ceil(L/R)` edges, so
`depth >= ceil(L/R)`.  On a single chain, T2 plus the final output cut gives
every edge `q_e >= q_F`; hence `comm_product >= q_F^h` with `h=ceil(L/R)` and
attained by relaying `q_F` classes, with `edges=h`, `vertices=h-1`,
`max_classes=q_F`, `local_sum_table=(h-1)q_F`.  For general branching DAGs,
`floor(L/R)` edge-disjoint cuts spaced `R` apart give
`comm_product >= q_F^{floor(L/R)}` (weaker than the chain bound when `R` does
not divide `L`).  Finite tables `L<=4`, `R=1..L`, `q=4` are in results.

**Memory-under-locality tradeoff (q=6, h=2).**  With `k` parallel edges per hop
and per-edge memory cap `M`, each hop needs a factorization of `q=6` into `k`
factors `<= M`: `(6)` has `M=6, Q_hop=6, local_table=6`, edges 2; `(2,3)` has
`M=3, Q_hop=6, sum=5, local_table=6`, edges 4; `(2,2,2)` has `M=2,
Q_hop=8`, extra bits `log2((8/6)^2)=log2(16/9)`, local table 8, edges 6.  The
cap `(k=2,M=2)` is infeasible (`ceil_root(6,2)=3>2`).  Thus lowering max memory
compensates by increasing parallel edges and can increase both total
communication and local table size.

**Local computation cap (analytic + finite).**  For a topology with a single
internal combiner feeding the sole output edge, the output cut requires
`q_final >= q_F`, the vertex condition gives `q_final <= prod_{incoming} q_i`,
hence the internal table `prod_{incoming} q_i >= q_F`.  For `combine2` `id4`
with final cap 4, `local_cap=2` has exactly 0 realizations; `local_cap=4` has 1
minimum vector with table 4.  Increasing the cap is necessary; depth cannot
repair the bound.

## 8. Machine ledger, refuted naive claims and open register (R19RES-08)

Proved: T1-T9, locality/chain and local-cap bounds (10 items).
Recovered as exact special cases of the lane's own theorems: direct
`k=1` encoding; the deterministic streaming state-to-one-way-communication
reduction as the source-cut specialization; ordinary time-space pebbling is
recovered only as *different* model context (not a pebble theorem); literature
amortized/direct-sum communication results are randomized interactive and
differ in scope.  Refuted naive claims: (F1) serial chain refines info; (F2)
internal vertices reduce cost in BASE; (F3) serial composition additive optimum;
(F4) direct-sum additive cost; (F5) regularization always reduces edge-charged
communication.  Open: arbitrary combined range+local+broadcast+boundary-charge
DAG regions (cut bound may not be tight), all-n 2D/3D optimal surfaces, exact
sufficiency characterization of class-count cut bounds, and all
randomized/quantum/pebble models (out of scope).  No finite check is promoted
to an asymptotic theorem; analytic claims name their model and finite inputs.
No quantum/SR/physics, biological/agency, P-vs-NP/omega or completed-theory
claim is made.

## 9. Provenance and reproducibility (R19RES-09)

Startup search response ids `my1iyc6avcqv3h`, `my1iysb4bn7qjk`,
`my1iz4w99458o6`; fetch ids `my1iygnuqs21e0`, `my1iyvym9ocmyr`,
`my1iz68raymudt`.  Primary/context records with URLs/DOIs/theorem scope and
caveats are in `sources` in `results.json`: Braverman-Rao arXiv:1106.3595v1
(randomized interactive information=amortized communication; not imported),
Feder-Kushilevitz-Naor-Nisan SIAM J Comput 24(4) 1995 (context only),
Lengauer-Tarjan JACM 29(4) 1982 via Nordström survey (secondary; Pebble game is
a different model, not imported), Alon-Matias-Szegedy JCSS 58(1) 1999
(randomized approximation; context only), Yao STOC 1979 (model citation).  No
third-party or sibling imports; AST scan confirms zero float literals and zero
forbidden imports.  Runner `python3 -m experiments.round19_resource.run_all`
and lane pytest are deterministic.  Exact source/result hashes are in
`manifest.json`.


**Accounting notes (applied-audit D3–D5).** In serial gluing the interface
splice is treated as an uncharged boundary (boundary decoders are uncharged);
the canonical composed vector therefore records `internal_vertices=0` for the
two-step identity example, while the strict depth/edge/communication
comparisons are unchanged. `k_min_active_edges`, `min_comm_product` and
`min_sum_classes` in the memory/tradeoff table are separate optima over
possibly different edge counts; at `M=6` the minimum class sum `5` is attained
by the two-edge `(2,3)` star. `BASE` is a single-shot acyclic message-network
variant with a declared line coordinate, not a layered time semantics.
