# B6 — Which geometric properties are necessary for long-lived organization under local resource constraints?

*Round 3 Program B, worker B6. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*Read in full before this note: `AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, `notes/spontaneous_organization/round2/orientation.md`, `notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`, `notes/spontaneous_organization/round2/B2_necessary_geometry_conditions.md`, `notes/spontaneous_organization/round2/B3_supplied_realized_effective_observer_geometry.md`, `notes/spontaneous_organization/round3/orientation.md`. Artifacts: `experiments/spontaneous_organization/round3/b_geometry/`. Post-review auditor corrections applied; see §6.1.*

**Status labels.** *Established (external)* = theorem/definition from a primary source read with exact locator. *Internal prior evidence* = result already recorded in this repository. *Finite exact artifact* = exact computation in this note's prototype; valid only for the declared finite worlds/models; no priority claim. *Open* = unresolved or requires extra hypotheses. *Unclaimed physical lift* = no physical/geometric/quantum/gravity claim.

**No physical claim.** Every graph is a declared potential-adjacency specialization. "Geometry" below means only declared graph structure or realized register structure. No metric, dimension, lattice, spacetime, manifold, Lorentzian, curvature, quantum or gravitational interpretation is asserted. "Ordered" and "low-diameter" are finite graph properties (diameter, degree, connectivity, boundary/ball growth), not physical space.

---

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under local resource constraints, which geometric properties are *necessary* for organization to persist and remain generative, and which are contingent or representation-relative? Round-2 B2 answered this for a **supplied** potential graph with free adjacency; Round-2 B1/B4 (endogenous/self-maintained costed connectivity) were absent. B6 asks the same question when links are **realized** by the organization's own one-site writes at a cost, compares geometric with low-diameter worlds under matched resource budgets, and keeps the four layers (supplied / realized / effective / observer) separate.

2. **Alternative explanations and assumptions.** (a) Some geometry (low diameter, high connectivity, redundancy, boundary) might be genuinely necessary for long-lived organization. (b) Supplied adjacency may make geometry look causal when it is free; once links must be installed and refreshed, it is a live question whether only a *count* (realized registers) remains invariant or whether shape still matters for repair after damage. (c) Low diameter may be confused with redundancy, dimension or cheap maintenance; the Moore bound and exact frontiers separate these. (d) "Long-lived" hides a process measure: in a finite closed stochastic world with an accessible loss class, geometry can change the *scaling* of a finite lifetime but never prevent absorption; only a declared invariant/recurrent class or infinite family can avoid it. Assumptions declared here: finite one-site-write local-event worlds, no global clock, additive integer event costs, one binary register per supplied potential edge, writable vs blocked damage distinguished explicitly, and a declared discrete process measure for the stochastic chain (step = one constructive event slot). For the full-reset maintenance identity, resets are assumed **interleaved** one live bit at a time with at least one live enabler remaining; a simultaneous reset of all live bits leaves no live enabler, disables every constructive event and is an absorbing loss state.

3. **Advance / boundary result / failure.** Advance: exact endogenous formation and maintenance identities (geometry paid for in writes); the exact **diameter/register frontier** for realized subgraphs; exact register price of k-blocked-site fault tolerance; exact layer separations in the costed model; exact maintenance-capacity bound with finite-extinction formula. Boundary and negative results: same construction cost can differ repair after breaking a declared edge that is a bridge in one realization and on a cycle in another (geometry is not universally idle under writable damage; N-B6-1); low diameter is neither necessary nor sufficient and is either supplied free or paid in registers; bounded-degree worlds cannot realize low diameter at any register budget; observer-identical worlds can have different reachable live support, executable propagation distance and computed maintenance cost, and one may have no reachable all-live state. Failure modes avoided: asserting a topology necessity from supplied-adjacency simulations; equating supplied adjacency, realized registers, effective reachability and observer equivalence; treating a single graph scalar as "geometry"; importing a clock/metric.

4. **Avoiding count/checklist progress.** The 292 verifier checks, 18 tamper probes and 13 tests are reproducibility scaffolding only. The substantive content is (i) the exact resource accounting of realized geometry and (ii) the explicit negative results and counterexamples delimiting every unqualified necessity claim.

5. **Unresolved and redirection.** Open: infinite-site/asymptotic scaling; spatially correlated damage and rate models where geometry can bind via repair latency; competition between maintenance writes and other organizational work; observer with adaptive probing or partial register access; endogenous *diversification* (registers with different costs or lifetimes); Lean formalization of T-B6-1; the general "self-necessitation" condition of Round-2 D4. Findings redirect away from "which topology is necessary" toward "which declared cost/damage/rate interface makes which count or connectivity inequality bind".

---

## 1. Declared finite models

### 1.1 One-site-write local-event world

A **local-event world** is a finite set of sites $V$, finite alphabets, an initial state, and named events; each event reads a declared set and writes exactly one site, and is disabled (returns $\bot$) or writes a new value. Histories are finite words; legality is sequential enabledness; cost is additive with integer event costs. There is no global clock, round counter, metric or lattice; temporal order is the partial order of event occurrences.

### 1.2 Four geometry layers (same operational definitions as B3, specialized)

- **L1 Supplied potential geometry $G=(V,E)$.**
  A declared undirected potential adjacency graph; every edge $e\in E$ carries a binary **link register** site. $G$ is an explicit specialization, not an emergent object.
- **L2 Realized active geometry $H(s)=(V,R(s))$.**
  $R(s)=\{e\in E:\text{register}_e=1\text{ at }s\}$. $H(s)$ is a spanning subgraph of $G$; it can be empty (no geometry installed) or a proper subgraph (dead links, unbuilt links, broken links).
- **L3 Effective causal geometry.**
  Reachability and distance measured by the shortest sequence of constructive events that propagates liveness through *realized* registers. In the endogenous model of §1.3, propagation distance from live $u$ to $v$ equals the $H(s)$-distance; the effective diameter of the live support is its diameter in $H(s)$. In observer worlds (which may contain supplied-but-unwritable links), executable propagation distance is computed by exact 0-1 BFS over declared link-install (cost 0) and propagation (cost 1) events, respecting register gating and live-enabler rules; it is reported separately from potential-graph hop distance, which is schema metadata only.
- **L4 Observer-recoverable geometry.**
  Relative to a declared read-site list and action alphabet, with the B3 trace convention (initial observation, projection after each successful action, terminal disabled marker retaining prior observations); two world-states are equivalent iff all finite words yield identical traces, decided by exact finite product BFS.

### 1.3 Endogenous-link world $\mathcal{W}(G)$

Sites: $n$ binary signal sites $0..n-1$ plus one binary register site per supplied edge. Constructive events (cost 1, one site written):

- `install_e` ($e=\{u,v\}$): enabled iff at least one endpoint is live; writes $\text{register}_e:=1$;
- `prop_{e,v}` ($v$ an endpoint of $e$, $u$ the other): enabled iff $\text{register}_e=1$ and $u$ live; writes signal $v:=1$.

Damage events (used only to build damaged states; never in repair): `kill_v` writes signal $v:=0$; `break_e` writes $\text{register}_e:=0$; in the *blocked* variant `block_v` writes a value no constructive event can overwrite.

**Organization predicate $O$:** all $n$ signal sites live **and** the realized register graph $H(s)$ connected on all $n$ sites. Initial condition: one live seed, no installed geometry ($H=\emptyset$). The connectivity requirement is the operational meaning of "the organization's live support is one causal whole"; no shape is required.

Constructive events are monotone and require a live enabler (`install`: at least one live endpoint; `prop`: a live enabler in the other endpoint). Consequently a **simultaneous** reset of all live bits disables every constructive event and leaves an absorbing loss state (N-B6-7). The full-reset maintenance identity T-B6-1(3) is therefore stated under the explicit assumption that resets are **interleaved**: live bits are reset one at a time with at least one live enabler remaining at every step so that constructive repair stays enabled.

### 1.4 Three scoped meanings of "long-lived"

- **(LL-∃) Existence with bounded repair.** From a declared organized state, for every allowed writable damage there is a constructive repair word of bounded cost reaching $O$.
- **(LL-κ) Blocked-damage tolerance.** For every block set $B$ of size $\le k$, the non-blocked live sites remain mutually reachable in $H\setminus B$.
- **(LL-typ) Long expected lifetime.** A declared finite stochastic maintenance process is specified; in a finite closed world with accessible loss class, extinction is a.s. and expected lifetime is finite.

---

## 2. Theorems

### T-B6-1 — Endogenous formation and maintenance identities

**Theorem.** Fix $n\ge 2$ and a connected supplied graph $G$ on $n$ sites with one register per edge; let $\tau(G)$ be the number of spanning trees. In $\mathcal{W}(G)$ starting from one live seed and $H=\emptyset$:

1. *(Formation cost.)* Any constructive word reaching $O$ has length $\ge 2(n-1)$. Equality holds iff the word performs exactly $n-1$ distinct `install` events whose edges form a spanning tree and $n-1$ `prop` events each activating a distinct new site.
2. *(Optimal realization count.)* The number of $O$-states at distance exactly $2(n-1)$ from the seed equals $\tau(G)$ (each is the register set of a spanning tree with all sites live).
3. *(Maintenance identity.)* Fix an **interleaved** declared maintenance cycle: the adversary resets every live bit (all $n$ signal sites and the $e$ realized registers) at least once, one live bit at a time (or otherwise leaving at least one live enabler at every step) so that constructive repair remains enabled. Then every such repair cycle costs at least $n+e$ constructive writes. With $e\ge n-1$ this gives minimum $2n-1$ writes per cycle, attained by every spanning tree in every connected $G$. **Interleaving caveat:** if all live bits were reset simultaneously, no constructive event is enabled (`install` needs a live endpoint, `prop` needs a live enabler), so there is no repair cycle at all (absorbing loss N-B6-7); the identity is vacuous without interleaving.

**Proof.** (1) Each of the $n-1$ sites that are not the seed must be activated by some `prop` event; distinct sites require distinct events. A `prop` event requires its register installed, and one edge has only two endpoints so its register can activate at most one *new* site (the second endpoint is already the live enabler); hence at least $n-1$ distinct `install` events are needed. Total $\ge 2(n-1)$. A spanning tree grown from the seed attains this: install an edge leaving the live set, propagate across it, repeat $n-1$ times. (2) An optimal word determines the set of $n-1$ installed registers and each was used to activate a new site from a live site, so the register set is connected with $n-1$ edges on $n$ vertices, i.e. a spanning tree; conversely every spanning tree can be grown in an order from the seed. (3) Each of the $n$ live signal sites and $e$ live registers must have been written after its last reset; one-site writes make these distinct events, giving the lower bound. A spanning tree has $e=n-1$ and is restored under interleaving by reinstalling a broken register or propagating across the live tree one reset at a time; $n+(n-1)=2n-1$. Under simultaneous reset there is no live enabler and the repair question is undefined rather than solved. $\square$

**Exact finite confirmation (finite exact artifact; reproduces T-B6-1 without the general proof).** All n=5/6 worlds in `world_specs5/6` (diameters 1–5, $\kappa$ 1–4):

| world | $n$ | supplied diam | $\kappa$ | $\tau(G)$ | min formation | optimal goal states | single kill | single tree-register break | pair kill | break all tree registers | kill all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| path6 | 6 | 5 | 1 | 1 | 10 | 1 | 1 | 1 | 2 | 5 | unreachable |
| cycle6 | 6 | 3 | 2 | 6 | 10 | 6 | 1 | 1 | 2 | 5 | unreachable |
| grid2x3 | 6 | 3 | 2 | 15 | 10 | 15 | 1 | 1 | 2 | 5 | unreachable |
| star6 | 6 | 2 | 1 | 1 | 10 | 1 | 1 | 1 | 2 | 5 | unreachable |
| K3,3 | 6 | 2 | 3 | 81 | 10 | 81 | 1 | 1 | 2 | 5 | unreachable |
| path5 | 5 | 4 | 1 | 1 | 8 | 1 | 1 | 1 | 2 | 4 | unreachable |
| cycle5 | 5 | 2 | 2 | 5 | 8 | 5 | 1 | 1 | 2 | 4 | unreachable |
| star5 | 5 | 2 | 1 | 1 | 8 | 1 | 1 | 1 | 2 | 4 | unreachable |
| complete5 | 5 | 1 | 4 | 125 | 8 | 125 | 1 | 1 | 2 | 4 | unreachable |

Exact BFS over the reachable state space confirms min formation $2(n-1)$ and optimal goal-state count $=\tau(G)$ in every world (e.g. 81 for K3,3; 125 for K5; 6/15 for C6/2×3 grid). Exact repair cost from a canonical minimum-diameter spanning-tree realization (necessarily $e=n-1$, so every realized register is a bridge) is **identical in every world**: single kill 1, single tree-register break 1, kill-pair 2, break all $n-1$ tree registers $n-1$, and killing all $n$ sites is **unreachable** (no live site enables any install or propagation, so $k=0$ is an absorbing loss class). These tree-realization values are not universal over all realizations: breaking a *non-tree* (non-bridge) register leaves $O$ satisfied (repair cost 0), and extra registers beyond a spanning tree cost an extra install and maintenance write while changing single-break repair cost (N-B6-1 counterexample).

**Consequence.** Under $O$, the only necessary structural property for viability and formation is *connectivity* (equivalently: the realized graph contains a spanning tree of the live support). The interleaved full-reset maintenance cost $n+e$ is a function of the *number* of realized registers $e$, not of diameter, degree, boundary, expansion or dimension. This does not make writable-damage repair geometry-invariant: breaking a non-bridge register leaves $O$ satisfied (0 repair events), while breaking a bridge disconnects it and requires at least 1 repair event. N-B6-1 gives two reachable five-register complete5 realizations, both at exact construction cost 9 events, with repair costs 0 vs 1 after breaking the same supplied edge (3,4).

### T-B6-2 — The realized diameter/register frontier: low diameter is supplied free or paid in registers

**Definitions.** For $H\subseteq G$ connected, $e(H)=|E(H)|$ is the number of realized link registers. Since every realized register must be live, $e$ is also the register contribution to $M$ in §2.4, and by T-B6-1(3) the interleaved full-reset maintenance cost is $n+e$ writes.

**Theorem.**
1. *(Subgraph monotonicity.)* For every realization $H\subseteq G$, $\mathrm{diam}(H)\ge \mathrm{diam}(G)$: realizing a subset of supplied links cannot shorten distances below the supplied potential. Conversely every connected $H$ has $e(H)\ge n-1$, and $e(H)=n-1$ forces $H$ to be a spanning tree (vertex connectivity 1 for $n\ge3$).
2. *(Bounded-degree floor.)* If $G$ has maximum degree $\Delta\ge 3$, then any realization $H\subseteq G$ (max degree $\le\Delta$) with diameter $D$ satisfies $n \le M_{\Delta,D}=1+\Delta\sum_{i=0}^{D-1}(\Delta-1)^i$; for $\Delta=2$, $n\le 2D+1$ (Moore bound; *established external*, Miller–Širáň §3.1 eq. (1) p. 8). Hence a low-degree geometric world cannot realize small diameter at **any** register budget: $D \ge$ Moore-inverse$(n,\Delta)$. For n=8, $\Delta=2$ forces $D\ge4$ (path8, cycle8), and $\Delta=3$ worlds cannot realize $D=1$ (trivially) and are constrained by $3\cdot 2^{D}-2\ge8 \Rightarrow D\ge2$.
3. *(Exact frontier, finite exact artifact, n=8.)* For each supplied world, the exact minimum achievable effective diameter for every realized register count $e$ (exhaustive over all $2^{|E|}$ subgraphs for $|E|\le12$; complete graph handled analytically and the analytic rule verified by exhaustive enumeration of K5 and K6):

| world | supplied diam | $\kappa$ | min diam at tree budget $e=7$ | min $e$ for $\le2$ | min $e$ for $\le3$ | min $e$ for $\le4$ | min $e$ for supplied diam | full $e\mapsto$ min diam |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| path8 | 7 | 1 | 7 | — | — | — | 7 (diam 7) | 7→7 |
| cycle8 | 4 | 2 | 7 | — | — | 8 | 8 (diam 4) | 7→7, 8→4 |
| grid2x4 | 4 | 2 | 5 | — | — | 8 | 8 (diam 4) | 7→5, 8→4, 9→4, 10→4 |
| star8 | 2 | 1 | 2 | 7 | 7 | 7 | 7 (diam 2) | 7→2 |
| complete8 | 1 | 7 | 2 | 7 | 7 | 7 | 28 (diam 1) | 7..27→2, 28→1 |
| cube_Q3 | 3 | 3 | 5 | — | 9 | 8 | 9 (diam 3) | 7→5, 8→4, 9..12→3 |
| wagner_M8 | 2 | 3 | 4 | 12 | 9 | 7 | 12 (diam 2) | 7→4, 8→4, 9..11→3, 12→2 |

("—" = impossible at any register budget because $\mathrm{diam}(H)\ge\mathrm{diam}(G)$; an entry "$d$" is the exact minimum $e$ for diameter $\le d$.)

**Proof.** (1) Deleting edges from $G$ can only leave distances unchanged or make them infinite; connectedness requires a spanning tree. (2) Ball-growth counting: at most $\Delta$ vertices at distance 1 and at most $\Delta(\Delta-1)^{i-1}$ at distance $i$ from a vertex (Miller–Širáň §3.1). (3) Exhaustive enumeration; the exact sets of realizing edges and all by-count values are in `data/results.json` under `structural8.<world>.diameter_register_frontier`. $\square$

**Reading the table.**
- At **minimum maintenance budget** (tree, $e=n-1=7$, $2n-1=15$ writes/cycle) the best effective diameters are 2 (star8, complete8), 4–5 (wagner, cube, grid), 7 (path, cycle). Low diameter is *supplied free* only where the supplied graph contains a star spanning tree (star8, complete8).
- **To reach diameter 2**: wagner_M8 must realize *all 12* of its supplied links ($M=8+12=20$); bounded-degree geometric worlds (path/cycle/grid/cube) can never reach it; star/complete reach it at 7.
- **To reach diameter 3**: cube needs 9 of its 12 registers, wagner 9 of 12, complete8/star8 7; grid/cycle/path cannot (diam(G) 4, 4, 7).
- **To reach its own supplied diameter**: cycle8 8, grid2x4 8, cube 9, wagner 12, star8 7, complete8 28, path8 7. A low supplied diameter does not imply a cheap low realized diameter.
- **Monotonicity**: both directions of the frontier are monotone (more registers never force larger minimum diameter; a looser diameter requirement never forces more registers).

### T-B6-3 — Blocked damage: realized connectivity is the one genuinely necessary geometric property (and its price)

**Theorem.** Suppose damage *blocks* sites (blocked sites cannot be rewritten by constructive events), and the organization predicate is "all non-blocked live sites are mutually reachable in the realized register graph $H$". For $n\ge k+2$, every block set of size $\le k$ leaves the remaining live sites connected iff $\kappa(H)\ge k+1$. Consequently, in a world where every admissible damage of size $\le k$ must be tolerated, the realized register graph must be $(k+1)$-vertex-connected; equivalently:

1. $\kappa(H)\ge k+1$ is **necessary and sufficient** for the stated predicate (pure graph definition);
2. since $H\subseteq G$, **$G$ must permit it**: $\kappa(G)\ge k+1$; and $H$ must contain some $(k+1)$-connected spanning subgraph;
3. *(degree-sum price)* $\kappa(H)\ge k+1 \Rightarrow \delta(H)\ge k+1 \Rightarrow e(H)\ge \lceil (k+1)n/2\rceil$. Complete graphs attain this bound (Harary graphs; *established external* Harary 1962, stated with access caveat in §7); the exact per-world minimum is computed below.

**Exact register price (finite exact artifact).** Exact minimum $e(H)$ over spanning subgraphs with $\kappa(H)\ge \kappa$ (exhaustive combinations, §7 reproduction):

| world | $\kappa(G)$ | min $e$ with $\kappa(H)\ge2$ | min $e$ with $\kappa(H)\ge3$ |
|---|---:|---:|---:|
| path8 | 1 | — | — |
| cycle8 | 2 | 8 | — |
| grid2x4 | 2 | 8 | — |
| star8 | 1 | — | — |
| complete8 | 7 | 8 | 12 |
| cube_Q3 | 3 | 8 | 12 |
| wagner_M8 | 3 | 8 | 12 |
| path6 | 1 | — | — |
| cycle6 | 2 | 6 | — |
| grid2x3 | 2 | 6 | — |
| star6 | 1 | — | — |
| K3,3 | 3 | 6 | 9 |

("—" = impossible at any register budget because $\kappa(H)\le\kappa(G)$ is monotone under adding edges.) In n=8 worlds that can tolerate 1 blocked site, 2-connectivity costs exactly one extra register over the tree budget (8 vs 7); 2-blocked tolerance costs all 12 links in cube/Wagner and 12 in complete8 (degree-sum lower bound $\lceil 3\cdot 8/2\rceil=12$ is attained). In n=6: K3,3 needs its 9 links for $\kappa\ge3$; a 6-cycle (6 links) suffices for $\kappa\ge2$ in cycle6, grid2x3 and K3,3. For complete graphs the degree-sum bound is attained by constructive witness subgraphs verified in `data/results.json["complete_graph_witnesses"]` (K5: C5 5 edges / 8-edge 3-connected witness; K6: C6 6 / K3,3 9; K8: C8 8 / Wagner M8 12). Note the degenerate $n=8$ star8 has $\kappa=1$: the *low-diameter* world is maximally fragile under blocked damage.

**Exact correspondence check.** The same T-B6-1(3) maintenance accounting applies: a $\kappa\ge k+1$ realization has $M = n+e$ live bits and costs $n+e$ writes per **interleaved** full-reset cycle, so fault tolerance is paid for in extra maintenance writes as well as extra links. (Simultaneous reset of all live bits disables every constructive event, as in §1.3.)

### T-B6-4 — Four-layer separation in the costed endogenous model

**(a) Same supplied, different realized.** grid2x4: a 7-register spanning tree (diam 5) vs the 8-register perimeter cycle (diam 4) — same $G$, different realized geometry and different interleaved maintenance cost (15 vs 16 writes per interleaved full-reset cycle).

**(b) Same realized, different supplied.** A Hamiltonian path realization on all 8 sites exists in 6 of the 7 n=8 worlds (all except star8, which has no Hamiltonian path). The realized geometry is the same path $P_8$ in every case: 7 registers, effective diameter 7, 15 maintenance writes per interleaved full-reset cycle. Yet the supplied graphs have diameters 7, 4, 4, 1, 3, 2 and vertex connectivities 1, 2, 2, 7, 3, 3 (path8, cycle8, grid2x4, complete8, cube_Q3, wagner_M8; explicit paths in `data/results.json["structural8"].<world>.hamiltonian_path`). Therefore L1 (supplied) is not determined by L2/L3 and is not the right carrier of "necessary geometry".

**(c) Observer-identical, resource-different (direct vs relay).** Two endogenous local-event worlds with 1 vs 2 registers, 4 vs 5 sites, executable propagation distance 0→2 equal to 1 vs 2 (exact 0-1 BFS over link-install and propagation events, respecting register gating and live-enabler rules; potential link-graph hop distance is 1 vs 2 for direct/relay, but in the dead-supplied-link world below potential hop drops to 1 while executable propagation remains 2), and `pulse` protocol costs 3 vs 5 raw events. Propagation events require an active link register and a live enabler, and `install` events require at least one live endpoint, exactly as in §1.3; raw propagation therefore cannot occur without installation. At the declared observer interface (read sites $\{0,2\}$, protocol actions `pulse, reset1, toggle`) the worlds are **trace-equivalent for all finite words** (exact product BFS; relation size 6, no distinguishing word). Enriched reads $\{0,1,2\}$ separate them at depth 1 with witness `["pulse"]`. Resource side, computed from the raw transition system rather than hardcoded: in the direct world site 1 is never written by any event, so the four-site all-live state $(1,1,1,1)$ is **unreachable** (single reset of site 1 is unrepairable); the maximal reachable live support has 3 live bits (sites 0,2 and register 3), and `pulse` writes them in 3 events. In the relay world the five-site all-live state $(1,1,1,1,1)$ is reachable by `pulse`, has 5 live bits and requires 5 events / 2 install events. Under the declared interleaved single-site reset semantics, the computed maintenance cycle cost is 3 writes for the direct maximal reachable live support and 5 writes for the relay all-live state (every single-site reset is repairable in one event, meeting the one-write-per-reset-site lower bound). So observer equivalence (L4) does not imply equal realized geometry, reachable live support, realization cost or maintenance cost.

**(d) Supplied-but-unwritable links are unobservable.** Relay vs relay-plus-one-extra-supplied-link whose register site no event ever writes: exact trace equivalence at the same interface (relation size 6, no witness) although the supplied link sets differ ({(0,1),(1,2)} vs plus (0,2)). Supplied potential geometry is schema metadata, not behaviour.

**(e) Effective = realized closure.** In the endogenous model the effective pairwise propagation distance equals shortest-path distance in the realized graph $H$ (only installed registers enable `prop`), so L3 is the metric closure of L2; L1 constrains only which $H$ are achievable.

### T-B6-5 — Maintenance capacity: an exact resource bound where geometry enters only as a register count

**Declared finite stochastic chain.** $M$ required live bits (e.g. $n$ live signal sites plus $e$ realized registers). One step = one constructive event slot (declared process measure; no clock). Each of the $k$ live bits independently decodes with probability $p\in(0,1)$. If at least one live bit remains after decoding and a dead bit exists, one dead bit is repaired (one-site write); if all $k$ decode, no live enabler remains, so $k=0$ is absorbing (local enabling constraint); at full occupancy $k=M$ with $j=0$ there is no dead bit, so the repair slot cannot increase $k$. Exact transition law: from $k\ge1$, $j\sim\mathrm{Bin}(k,p)$ decode; $k'=0$ if $j=k$, else $k'=\min(M,k-j+1)$; from $k=0$, $k'=0$.

**Theorem (exact).**
1. *(Drift and full-occupancy boundary.)* For $1\le k<M$: $D(k)=\mathbb{E}[k'-k\mid k]=1-pk-p^k$; for $k=M$: $D(M)=1-pM-p^M-(1-p)^M$. Since $(1-p)^M\ge1-pM$ (Bernoulli), $D(M)\le -p^M<0$ for every $M\ge1$ and $p\in(0,1)$: **full occupancy is never a positive-drift state**. (Direct binomial computation; checked exactly on the full grid $M\in\{5,7,9,11,13,15\}$, $p\in\{1/4,1/6,1/10,1/20\}$.)
2. *(Capacity threshold and exact difference.)* For $1\le k\le M-2$, $D(k)-D(k+1)=p-p^k(1-p)>0$ (since $p^k\le p\Rightarrow p-p^k(1-p)\ge p^2>0$). At the boundary $k=M-1$ the full-occupancy correction appears with a sign flip on the $p^{M-1}$ factor: $D(M-1)-D(M)=p-p^{M-1}(1-p)+(1-p)^M>0$ (again $\ge p^2+(1-p)^M>0$). Hence $D(k)$ is strictly decreasing on $1\le k\le M$, and $D(M)<0$ always. Let $k_{\mathrm{cap}}(p)=\max(\{0\}\cup\{k\ge1: pk+p^k<1\})$ (the largest $k$ with interior positive drift; $0$ if $p\ge1/2$). For interior states $1\le k<M$, $D(k)>0$ iff $k\le k_{\mathrm{cap}}$ (with $D(k)=0$ only if $pk+p^k=1$). Exact values: $k_{\mathrm{cap}}=3,5,9,19$ for $p=1/4,1/6,1/10,1/20$ (and $15$ at $p=1/16$). Consequently: (i) full occupancy $k=M$ has strictly negative drift for every finite $M$; (ii) for $M\ge2$, all non-full states $1\le k\le M-1$ have positive drift iff $M\le k_{\mathrm{cap}}(p)+1$, equivalently $(M-1)p+p^{M-1}<1$; the penultimate state $k=M-1$ is the highest state that can have positive drift; (iii) if $M>k_{\mathrm{cap}}+1$, the upper interior states $k_{\mathrm{cap}}+1\le k\le M-1$ have nonpositive drift: near-full non-full liveness cannot be maintained at that $p$.
3. *(Finite extinction for every finite $M$.)* From any state $k\ge1$, all $k$ bits decode in the next step with probability $p^k\ge p^M>0$, reaching $0$. Hence absorption is a.s. and the exact expected absorption time $E_M<\infty$ for every finite $M$ and every $p>0$. (No geometry can make a finite closed world eternal.)
4. *(Geometry enters only through $M$.)* The chain has no shape/diameter input; only $M=n+e$ (live signal sites + realized registers). Two realizations with the same register count have identical lifetime distributions.
5. *(Lifetime is strictly increasing in $M$ but plateaus above capacity.)* Exact rationals (stored in `data/results.json`): for $p=1/10$, $E_5=18895.48$, $E_7=138212.19$, $E_9=420194.39$, $E_{11}=704371.29$, $E_{13}=839618.07$, $E_{15}=872208.84$, $E_{17}=876392.62$, $E_{19}=876691.62$, $E_{21}=876705.47$, $E_{36}=876713.69$: strictly increasing, but $E_{36}/E_{19}-1<3\cdot10^{-5}$. For $p=1/20$ ($k_{\mathrm{cap}}=19$): $E_{15}=7.06\times10^{11}$, $E_{16}=1.24\times10^{12}$, $E_{20}=4.93\times10^{12}$, $E_{36}=8.05\times10^{12}$; here extra required bits up to the threshold $M=k_{\mathrm{cap}}+1=20$ do buy lifetime.

**Proof.** (1) From $k<M$: $k'=k-j+1$ for $j<k$ and $k'=0$ for $j=k$, so $D(k)=\sum_{j<k}P(j)(1-j)+P(k)(-k)=1-E[j]+P(k)(k-1-k)=1-pk-p^k$. From $k=M$: $j=0$ leaves $k'=M$ (change $0$, not $+1$); $j=1$ also leaves $k'=M$; $2\le j\le M-1$ gives $k'=M-j+1$ (change $1-j$); and $j=M$ gives $0$ (change $-M$). Relative to the unrestricted baseline $1-pM=\sum_{j=0}^MP(j)(1-j)$, the $j=0$ change loses $P(0)=(1-p)^M$ and the $j=M$ change loses $P(M)=p^M$, giving $D(M)=1-pM-(1-p)^M-p^M$. Bernoulli $(1-p)^M\ge1-pM$ gives $D(M)\le-p^M<0$. (2) For $1\le k\le M-2$ subtract the interior formulas; for $k=M-1$, $D(M-1)-D(M)=(1-p(M-1)-p^{M-1})-(1-pM-p^M-(1-p)^M)=p-p^{M-1}(1-p)+(1-p)^M>0$; so $D$ strictly decreases on $1\le k\le M$, and the sign test against $pk+p^k<1$ yields the capacity region. (3) standard finite absorbing chain: from each state the absorbing communicated-with set is reachable with positive probability (direct $p^k$ path); finite state space ⇒ a.s. absorption and finite expectation; exact $E_M$ solves $(I-Q)t=\mathbf{1}$ (residual-checked exactly). (4) the transition law contains only $k,M,p$. (5) exact solves; see JSON. $\square$

**Resource reading.** A realization with $M=n+e$ live required bits has positive drift at every non-full state $1\le k\le M-1$ iff $M\le k_{\mathrm{cap}}(p)+1$, equivalently $(M-1)p+p^{M-1}<1$, i.e. $p$ below the unique root of that equation (approximately $1/(M-1)=1/(n+e-1)$, slightly below it since $p^{M-1}>0$). The full state $k=M$ is never a positive-drift state ($D(M)\le-p^M<0$): the threshold describes the non-full upper region, with the penultimate state $k=M-1$ the highest state that can have positive drift. For n=8: tree $e=7$, $M=15$ needs $14p+p^{14}<1$, i.e. $p$ below $\approx1/14$; $\kappa\ge2$ realization $e=8$, $M=16$ needs $15p+p^{15}<1$, $p$ below $\approx1/15$; wagner diameter-2 realization $e=12$, $M=20$ needs $19p+p^{19}<1$, $p$ below $\approx1/19$; complete8 diameter-1 realization $e=28$, $M=36$ needs $35p+p^{36}<1$, $p$ below $\approx1/35$. Thus buying low diameter or fault tolerance in registers **lowers** the decay probability $p$ that the non-full region can tolerate (equivalently, raises the decay rate at which the penultimate state loses positive drift) and directly competes with long life. Illustration: at $p=1/16$, $k_{\mathrm{cap}}(1/16)=15$, so for $M=15$ (tree) the penultimate state $k=14$ has $D(14)=1-14/16-16^{-14}>0$, whereas for $M=20$ (Wagner diameter-2 realization) the penultimate state $k=19$ has $D(19)=1-19/16-16^{-19}<0$. Additional registers therefore make the penultimate positive-drift condition harder to satisfy, not easier.

---

## 3. Answer: which geometric properties are necessary?

| Property | Necessary for long-lived organization under local resource constraints? | Exact scope | Boundary / counterexample |
|---|---|---|---|
| **Realized connectivity of live support** (contains spanning tree) | **Yes**, as the operational meaning of $O$; formation cost exactly $2(n-1)$ | Endogenous $\mathcal{W}(G)$ with one-site writes, constructive install/prop | Empty initial geometry can be built in $2(n-1)$; no supplied shape enters; any connected $G$ works |
| **Realized register count $e$** | **Yes, $e\ge n-1$**; interleaved maintenance cost exactly $n+e$ writes per full-reset cycle (simultaneous reset is absorbing, N-B6-7) | One binary register per supplied edge; one-site writes | Full-reset maintenance count is shape/degree/diameter idle, but single-register-break repair is not geometry-invariant: bridge break costs 1, non-bridge break leaves $O$ satisfied at cost 0; same $e$ and construction cost can differ (complete5 counterexample); extra non-tree registers cost extra install/maintenance writes |
| **Realized vertex connectivity $\kappa(H)\ge k+1$** | **Only under blocked damage** of size $\le k$ | Predicate "non-blocked live sites mutually reachable"; $\kappa(H)\le\kappa(G)$ | Writable damage: not necessary for viability (signal-kill costs geometry-invariant, but declared register-break repair depends on bridge status, 0 vs 1; kill-all unreachable). Price $\lceil (k+1)n/2\rceil$ registers; impossible if $\kappa(G)\le k$ |
| **Low diameter** | **No.** Neither necessary nor sufficient | Subgraph monotonicity + exact frontier | star8 diam 2 $\kappa=1$, tree budget 7; wagner needs all 12 registers for diam 2; path/cycle maintain $O$ at identical cost (diam 7); bounded-degree worlds cannot realize diam 2 at any budget (Moore) |
| **Small boundary / expansion / dimension** | **No** intrinsic meaning here | Finite event worlds have no metric boundary; graph boundary scalars don't order resilience (B2 §3.4) | Complete8 max $\kappa$ but boundary 4/16; star8 boundary 1 and $\kappa=1$ |
| **Supplied potential geometry** | **No** (schema metadata; not even observer-recoverable) | Same realized $P_8$ in 6 worlds of supplied diam 7..1; dead supplied link unobservable | Relay vs relay+dead supplied link relation 6 |
| **Observer-recoverable geometry** | **No** (interface-relative; can be strictly coarser than realized) | Direct vs relay trace-equivalent (relation 6) yet 1 vs 2 registers, executable propagation distance 0→2 1 vs 2 (potential hop 1 vs 2; dead-supplied potential hop 1 vs executable 2), direct all-live unreachable vs relay all-live reachable (max reachable live support 3 vs 5; computed interleaved reset cycle 3 vs 5) | Enriched reads separate at depth 1 via `pulse` |
| **Maintenance capacity** | **Yes**: $M=n+e\le k_{\mathrm{cap}}(p)+1$ for positive drift at every non-full state ($1\le k\le M-1$); full occupancy $k=M$ always has $D(M)\le -p^M<0$, so there is no positive-drift full-occupancy region | Declared chain; per-bit per-step decoding probability $p$; one repair write per slot; threshold $(M-1)p+p^{M-1}<1$ ($p$ below $\approx1/(M-1)$) | Exact drift $1-pk-p^k$ ($k<M$), $D(M)=1-pM-p^M-(1-p)^M$; difference $D(k)-D(k+1)=p-p^k(1-p)$ for $k\le M-2$ and $p-p^{M-1}(1-p)+(1-p)^M$ at $k=M-1$; $k_{\mathrm{cap}}=3,5,9,19$ at $p=1/4,1/6,1/10,1/20$ (and 15 at $p=1/16$); absorption a.s. with finite $E_M$ for all finite $M$ |

**Combined necessity statement (declared class).** In finite one-site-write endogenous-link worlds with $O=\{\text{all live, realized register graph connected}\}$:
1. Viability from one live seed requires and is achieved by *realized connectivity* (spanning tree), at exact cost $2(n-1)$ writes;
2. maintenance against **interleaved** full-reset damage requires exactly $n+e$ writes per cycle with $e\ge n-1$, and *no shape property* enters this count; simultaneous reset of all live bits is absorbing (N-B6-7);
3. writable declared-register-break repair is *not* geometry-invariant: at the same register count and the same construction cost, breaking a bridge costs 1 repair event while breaking a non-bridge leaves $O$ satisfied at cost 0 (complete5 counterexample, N-B6-1); signal-kill costs remain geometry-invariant;
4. tolerance of $k$ blocked sites requires and is achieved by *realized $(k+1)$-vertex-connectivity*, at exact register price tabulated above, possible only if the supplied graph has $\kappa(G)\ge k+1$;
5. a declared decay process with one repair slot per step imposes the *count* condition $n+e\le k_{\mathrm{cap}}(p)+1$, equivalently $(n+e-1)p+p^{n+e-1}<1$, for positive drift at every non-full state; full occupancy $k=n+e$ always has negative drift ($D(M)\le-p^M<0$), and extinction remains a.s. for every finite $M$.

Nothing in (1)–(5) requires low diameter, small boundary, high degree, expansion or any dimension. Those properties appear only (i) as consequences of the supplied potential graph, which is free but not recoverable from behaviour, and (ii) as the *price* of choosing a particular realization: extra registers, extra install events, extra maintenance writes, and extra decay exposure.

---

## 4. Explicit negative results (retained)

- **N-B6-1 (writable damage: geometry is not universally idle; same-cost break counterexample).** On a spanning-tree realization (necessarily $e=n-1$, every realized register a bridge), exact DP/BFS on 9 worlds (path/cycle/grid/star/K3,3 n=6; path/cycle/star/complete n=5) gives single kill = 1, single tree-register break = 1, kill-pair = 2, break all tree registers = $n-1$, kill-all unreachable; identical for diameters 1..5 and $\kappa$ 1..4. This tree special case does not extend to general realized graphs. On complete5, two reachable five-register goal states (e=5) are both constructed in exactly 9 events from one live seed: realization A (unique cycle) $\{(0,1),(1,2),(2,3),(3,4),(0,4)\}$ and realization B (edge34 bridge) $\{(0,1),(1,2),(2,3),(0,3),(3,4)\}$. Breaking supplied edge (3,4) leaves A connected (non-bridge; $O$ still holds, 0 repair events) but disconnects B (site 4 isolated; $O$ fails, 1 repair event, e.g. reinstall edge (3,4)). Same construction cost (9 events), same register count (5), same break edge, different repair cost (0 vs 1): geometry is not universally idle under writable damage. Signal-kill costs remain geometry-invariant. An earlier geometry-idle formulation based only on tree realizations is refuted/qualified by this counterexample.
- **N-B6-2 (low diameter neither necessary nor sufficient).** Necessary: cycle8 and path8 maintain $O$ at the same $2n-1$ writes with diameter 7. Sufficient: star8 has diameter 2 and $\kappa=1$ (fails at one blocked site); wagner_M8 has supplied diameter 2 but needs all 12 registers to realize it, and its tree-budget realization has diameter 4.
- **N-B6-3 (low diameter is supplied-free or register-paid).** Only supplied graphs containing a star spanning tree (star8, complete8) have diameter 2 at the minimum budget 7. In bounded-degree geometric worlds (path, cycle, grid, cube) diameter 2 is impossible at any budget (subgraphs cannot beat $\mathrm{diam}(G)$; Moore bound). In n=6, K3,3 needs all 9 registers for its own diameter 2 (tree budget gives 3); complete5 needs all 10 for diameter 1 (tree budget gives 2).
- **N-B6-4 (same realized geometry across different supplied geometry).** $P_8$ with 7 registers exists in 6 of 7 n=8 worlds; supplied diameters 7,4,4,1,3,2 and $\kappa$ 1,2,2,7,3,3. Supplied adjacency is not identifiable from realized organization.
- **N-B6-5 (observer equivalence does not identify reachable live support, executable propagation distance or maintenance cost).** Direct vs relay: exact trace equivalence for all finite words at reads $\{0,2\}$ with actions `pulse, reset1, toggle` (relation 6); registers 1 vs 2; pulse raw-event cost 3 vs 5; executable propagation distance 0→2 = 1 vs 2 (exact 0-1 BFS over link-install and propagation events; potential hop distance is 1 vs 2 for direct/relay, while in the dead-supplied-link world potential hop drops to 1 but executable propagation remains 2). Reachability is computed from the raw transition system: the direct all-live state is unreachable because site 1 is never written (its single reset is unrepairable), while the relay all-live state is reachable by `pulse`; maximal reachable live support is 3 vs 5 bits and the computed interleaved single-site reset cycle costs 3 vs 5 writes.
- **N-B6-6 (supplied potential links can be dead and invisible).** Relay vs relay plus an extra supplied link with no writing event: trace-equivalent (relation 6) despite different supplied link sets.
- **N-B6-7 (no spontaneous restart from zero).** In $\mathcal{W}(G)$, from a state with all signal sites dead and all registers broken, no constructive event is enabled (`install` requires a live endpoint; `prop` requires a live enabler); the empty-live state is an absorbing loss class. Any persistence notion must exclude it; no geometry can revive it. This is also why the full-reset maintenance identity T-B6-1(3) requires an explicit interleaving assumption: a simultaneous reset of all live bits lands in this absorbing class and disables every constructive event.
- **N-B6-8 (no eternal persistence from geometry in a finite stochastic world).** Every finite $M$, every $p>0$: absorption at 0 a.s. with finite exact expected time $E_M$ (accessible via $p^k\ge p^M>0$); geometry enters only via $M=n+e$, and extra required bits well above the capacity region ($M>k_{\mathrm{cap}}(p)+1$; e.g. $M=36$ vs $M=19$ at $p=1/10$) yield a lifetime plateau ($E_{36}/E_{19}-1<3\cdot10^{-5}$). External corroboration: contact process on every finite graph dies out a.s. (Mountford et al. p. 2); bounded-degree trees including paths can nevertheless have $\mathbb{E}[\tau]\ge e^{cn}$ (Theorem 1.1/1.3 p. 3) — geometry can change finite-lifetime scaling, not absorption.
- **N-B6-9 (breakdown of Moore-based low-diameter impossibility under unbounded supplied degree).** The Moore floor applies to *bounded-degree* supplied graphs; star8/complete8 have $\Delta=7$ and realize diameter 2 at the tree budget. Low diameter is not impossible in general — it is a property of supplied adjacency. (Recorded to prevent over-reading T-B6-2(2).)

---

## 5. Ordered/geometric vs low-diameter networks — synthesis under matched resources

Matched local resource budget: interleaved maintenance writes per full-reset cycle $=n+e$ (with at least one live enabler remaining; simultaneous reset is absorbing, N-B6-7); minimum connected realization $e=n-1$ (15 writes at n=8).

- **At matched maintenance budget (e=7):** low-diameter worlds that contain a star spanning tree (star8, complete8) have effective diameter 2; geometric bounded-degree worlds have 4–5 (wagner/cube/grid) or 7 (path/cycle). The advantage comes from supplied adjacency, not from any self-maintained property.
- **At matched effective diameter (d=3):** cube 9, wagner 9, complete 7, star 7; cycle/grid/path impossible (diam(G) 4,4,7). **At d=2:** wagner 12, complete 7, star 7; all bounded-degree worlds impossible. **At d=4:** cycle 8, grid 8, cube 8, wagner 7, star 7, complete 7.
- **At matched fault tolerance:** 1-blocked tolerance needs 8 registers in cycle/grid/cube/wagner/complete (impossible in path/star); 2-blocked tolerance needs 12 (all links) in cube/wagner and 12 in complete8 (impossible in cycle/grid/path/star). Low diameter alone (star8) gives zero fault tolerance.
- **Which is "better" depends entirely on the declared damage/rate interface.** For writable single-site signal kills, both classes are identical (cost = number of kills); for writable register breaks, repair depends on bridge status (0 vs 1 at identical construction cost; N-B6-1). For decay-plus-repair-rate, both are identical at matched $e$ (lifetime depends only on $M=n+e$). For blocked damage, realized connectivity dominates (geometric cycle/grid survive 1 block at +1 register; star fails; cube/wagner/complete survive 2 blocks at +5 registers). For latency-sensitive declared dynamics, realized diameter (hence supplied adjacency and register budget) would enter only through the declared rate/distance competition — a conditional, not computed here.
- **No scalar orders the classes.** star8 (diam 2, $\kappa$1, boundary 1), wagner (diam 2, $\kappa$3, needs 12 registers to realize it), cycle8 (diam 4, $\kappa$2, 8 registers), complete8 (diam 1, $\kappa$7, 7 registers for diam 2 but 28 for diam 1): diameter, connectivity, register cost and boundary are independent axes.

---

## 6. Exact prototype, validation and reproduction

Location: `experiments/spontaneous_organization/round3/b_geometry/`.

- `b6_core.py` — self-contained exact routines (standard library only): graph constructors; exact BFS diameter/connectivity; exact vertex connectivity by subset enumeration; Kirchhoff spanning-tree count (exact `Fraction` determinant); spanning-tree enumeration and min-diameter spanning tree; exhaustive realized-subgraph diameter/register frontier (complete graphs analytic, rule verified on K5/K6); kappa register minima by combinations; endogenous one-site-write `EndogenousWorld` with exact BFS and monotone descending-popcount DP repair table; complete5 same-cost break-repair counterexample (two reachable five-register goal states, exact BFS construction words 9 events, 0 vs 1 repair after breaking edge (3,4)); observation worlds with B3 trace semantics and exact product BFS, where propagation events require active link registers and install events require a live endpoint; computed raw-event reachability, max-live support, single-site interleaved reset-cycle reports and executable propagation distance (exact 0-1 BFS over link-install and propagation events) for observer worlds; exact rational maintenance chain and linear solver.
- `b6_study.py` — runs S1–S5, writes `data/results.json` (single-worker unblinded exact calibration; generator = measurement = evaluator; no independent-discovery claim). Observer resource and executable propagation fields are computed from the raw transition system, not hardcoded; the p=1/16 penultimate drift-direction example is included under `stochastic.penultimate_direction_example_p_1_16`; the writable-damage break counterexample is under `writable_damage_break_counterexample`.
- `verify_b6.py` — independent recomputation with separate code paths: own BFS/kappa, own Bareiss determinant (vs Fraction matrix-tree), own exhaustive subgraph enumeration (vs bitmask), own tuple-state endogenous BFS and per-damaged-state repair BFS (vs bitmask BFS + monotone DP), own tuple-state complete5 same-cost break-repair counterexample BFS, own product-BFS equivalence (vs core implementation), own raw-event reachability and single-reset interleaved-cycle BFS for observer worlds (vs core helpers), own 0-1 BFS executable propagation distance over link-install and propagation events, own exact Fraction Gaussian solve with exact residual assertion and exact p=1/16 drift checks. **Result: `{"ok": true, "n_checks": 292, "n_ok": 292, "n_errors": 0, "n_tamper": 18, "n_caught": 18}`.**
- `test_b6.py` — 13 pytest contract tests (invariants, frontier monotonicity/witnesses, kappa degree bound, endogenous formation identity, repair on canonical tree realization and loss boundary, layer separation, writable-break same-cost counterexample, executable propagation distance and dead supplied link, observer propagation register/install gating, direct/relay reachable support and computed maintenance, p=1/16 penultimate direction, exact stochastic chain, results/verification consistency). **13 passed.**
- `data/results.json`, `data/verification.json` — committed outputs (including `complete_graph_witnesses`: constructive subgraphs attaining the degree-sum bound for K5, K6, K8).

Reproduction (from the lane directory):
```
python3 b6_study.py
python3 verify_b6.py
python3 -m pytest -q test_b6.py
```

### 6.1 Auditor correction record (post-review)

1. **Observer-world propagation register gating.** `d_prop`, `r_copy01` and `r_copy12` previously ignored their link-register reads, so raw propagation was enabled without installation. They now return disabled unless the link register is 1; `install` events now require at least one live endpoint, matching §1.3, and the relay `pulse` order is `r_set0, r_install_a, r_copy01, r_install_b, r_copy12` so each install follows its live endpoint. The declared observer equivalence is preserved: exact relation size 6, no distinguishing word, enriched reads `{0,1,2}` separate at depth 1 with witness `["pulse"]`; dead-supplied-link equivalence remains relation 6.
2. **Computed reachable support and maintenance.** Reachability and maintenance are computed by exact raw-event BFS: the direct world never writes site 1, so its all-live state `(1,1,1,1)` is unreachable, its `maintenance_writes_per_cycle_all_live` is `null`, and the all-live cycle report records `target_reachable_from_initial: false` and an unrepairable single reset of site 1; the relay all-live state `(1,1,1,1,1)` is reachable by `pulse` with computed interleaved cycle cost 5. Maximal reachable live support is 3 vs 5 live bits and its computed interleaved single-site reset cycle costs 3 vs 5 writes.
3. **Executable propagation distance.** The previous helper computed shortest paths on the declared potential link graph (schema hop distance), not executable propagation. It is replaced by `oworld_executable_propagation_distance`: exact 0-1 BFS over declared link-install (cost 0) and propagation (cost 1) events from one live seed at `src` with no installed registers, respecting register gating and live-enabler rules. Direct executable propagation distance 0→2 is 1, relay is 2; potential hop distance is reported separately as metadata and is explicitly non-executable in the dead-supplied-link world (extra supplied link makes potential hop 2→1 while executable propagation remains 2). Verifier recomputes both independently.
4. **Writable-damage geometry-idle claim corrected to counterexample distinction.** The geometry-idle claim held only for the canonical spanning-tree realization (every register a bridge) and for signal kills. On complete5, two reachable five-register goal states, both constructed in exactly 9 events, require 0 vs 1 repair events after breaking edge (3,4) (non-bridge vs bridge). Geometry is not universally idle under writable damage; the exact counterexample is in `data/results.json["writable_damage_break_counterexample"]` and independently recomputed by `verify_b6.py`.
5. **Interleaving assumption and maintenance-direction correction.** T-B6-1(3) (and §1.3, §3, §5) now states explicitly that resets are interleaved one live bit at a time with a live enabler remaining; simultaneous reset of all live bits disables every constructive event and is the absorbing loss state N-B6-7. The maintenance-capacity reading now has the corrected direction: additional realized registers (larger $M$) **lower** the decay probability $p$ tolerable in the non-full region. At $p=1/16$, $k_{\mathrm{cap}}=15$: the penultimate state $k=14$ at $M=15$ has $D(14)>0$, while $k=19$ at $M=20$ has $D(19)<0$, computed exactly and verified.

**What the prototype does not establish.** It does not establish asymptotic/infinite-site scaling, spatially correlated damage, typicality/fair-schedule robustness, adaptive observer policies, cumulative generativity beyond formation, or any physical lift. All worlds are n ≤ 8 and the endogenous BFS is n ≤ 6; values are calibration artifacts, no priority claim. The maintenance chain is one declared process measure, not a canonical model. Geometry-idle is claimed only for the specific quantities named above (full-reset count, signal-kill repair, canonical-tree values, stochastic chain through M), not for writable-damage repair in general.

---

## 7. Literature ledger

### 7.1 External primary sources read during this task

1. **Mirka Miller, Jozef Širáň (2013), "Moore graphs and beyond: A survey of the degree/diameter problem," *Electronic Journal of Combinatorics* 20(2), Dynamic Survey #DS14v2, 92 pp.**
   - URL read: https://www.combinatorics.org/ojs/index.php/eljc/article/download/DS14/pdf/ (PDF, 92 pp.).
   - Locators: §2 Introduction p. 6 (degree/diameter problem definition); §3.1 Moore graphs p. 8, derivation of the bound and **eq. (1)**: $n_{\Delta,D}\le M_{\Delta,D}=1+\Delta((\Delta-1)^D-1)/(\Delta-2)$ for $\Delta>2$, and $2D+1$ for $\Delta=2$; Moore graph classification pp. 8–10.
   - Use: T-B6-2(2) bounded-degree diameter floor. Only the maximum-degree bound is used; no transfer to physical dimension or curvature.

2. **Thomas Mountford, Jean-Christophe Mourrat, Daniel Valesin, Qiang Yao, "Exponential extinction time of the contact process on finite graphs," *Stochastic Processes and their Applications* 126(7):1974–2013 (2016), DOI 10.1016/j.spa.2016.01.001; arXiv:1203.2972.**
   - URL read: https://www.stat.berkeley.edu/~aldous/260-FMIE/Papers/contactexp.pdf (accepted manuscript, 29 pp.).
   - Locators: p. 2 "If $G$ is a finite graph, then the contact process on $G$ dies out"; p. 3 definitions of $\Lambda(n,d)$ (trees with $n$ vertices and degree bounded by $d$) and $\mathcal{G}(n,d)$; Theorem 1.1 p. 3 ($\inf_{T\in\Lambda(n,d)}\log\mathbb{E}[\tau_T]/n\ge c$ for $\lambda>\lambda_c(\mathbb{Z})$); Theorem 1.3 p. 3 ($\inf_T \mathbb{P}[\tau_T\ge e^{cn}]\to1$); p. 7 volume bound "the size of a tree with maximal degree $d$ is at most $1+d+\dots+d^{\mathrm{diam}}$".
   - Note: this accepted-manuscript version numbers the results Theorem 1.1/1.3 (matching B2's ledger statement about an earlier arXiv version's differing numbering). Use: N-B6-8 external corroboration that finite closed worlds die a.s. while bounded-degree large-diameter trees can have exponential expected lifetime; no transfer to $\mathcal{W}(G)$ without declaring a stochastic law.

3. **David Liben-Nowell, Hari Balakrishnan, David Karger, "Observations on the Dynamic Evolution of Peer-to-Peer Networks," IPTPS 2002 (6 pp.).**
   - URL read: https://people.csail.mit.edu/dln/papers/iptps-evol/evol.pdf.
   - Locators: abstract and §1 p. 1 (for an indefinitely running system, "performance measures based on runtime are uninformative; instead, we must study the rate at which nodes consume resources to maintain the system state"); §2 "A Half Life Lower Bound" p. 2: "per-node maintenance protocol bandwidth is lower-bounded by $\Omega(\log n)$ per half life for any P2P system that wishes to remain connected with high probability"; Theorem 2.1 p. 2 and Corollary 2.2 p. 3 (if a node receives notifications about too few new nodes per half life, an adversary sequence with that half life disconnects it with probability $>1/2$). *Access caveat:* the fetched PDF's mathematical symbols are partly OCR-garbled; the quoted sentences are legible and no numerical value is taken from the garbled formulas.
   - Use: prior-art precedent for the general *form* of our question — indefinite operation should be measured by a maintenance resource rate, and connectivity maintenance obeys a resource lower bound. Differences: half-life (a time measure) and message bandwidth versus our clock-free event-count register writes and our supplied/realized/effective/observer separation; no theorem of theirs is transferred.

4. **Frank Harary (1962), "The Maximum Connectivity of a Graph," *Proceedings of the National Academy of Sciences USA* 48(7):1142–1146, DOI 10.1073/pnas.48.7.1142.**
   - Bibliographic metadata and PMC landing page read at https://pmc.ncbi.nlm.nih.gov/articles/PMC220921/. *Access caveat:* the PMC full text is page images and the PDF extraction failed; the theorem statement (the minimum number of edges of a $k$-vertex-connected graph on $n$ vertices is $\lceil kn/2\rceil$, attained by the Harary graphs $H_{k,n}$) was confirmed from secondary lecture notes (Rellis, IIT 45453 notes p. 9) and MathWorld ("Harary Graph"), and in this note only the *elementary degree-sum lower bound* is used as a proof input: $\kappa(H)\ge k+1\Rightarrow\delta(H)\ge k+1\Rightarrow e\ge\lceil(k+1)n/2\rceil$. Attainability is not assumed generally; for K5 and K6 it is verified by our own exact enumeration, and for K8 the values 8 and 12 are consistent with the bound and attained (Hamiltonian cycle; Harary graph).
   - Use: T-B6-3 degree-sum price and the complete-graph special-case consistency check.

### 7.2 Internal prior evidence used (not re-read externally)

- `notes/spontaneous_organization/round2/B2_necessary_geometry_conditions.md`: supplied-adjacency conditional necessities T1–T6, writable-vs-blocked damage distinction and its qualification under writable register breaks, exact n=8 seven-world structural table, Menger/Dieter–Diestel and HWL/Linial ledgers. B6 extends B2's writable-damage analysis to a costed realized-register world and adds the diameter/register frontier and realized-connectivity price.
- `notes/spontaneous_organization/round2/B3_supplied_realized_effective_observer_geometry.md` and `experiments/spontaneous_organization/round2/b_endogenous_geometry/`: four-layer definitions, W4 direct-vs-relay construction (relation size 4 there; B6 re-implements an analogous 6-relation witness with explicit register counts and costs), dead-supplied-link unobservability, B3 §5 scope (no endogenous formation).
- `experiments/spontaneous_organization/lean/SpontaneousOrganization.lean`: `first_writer_necessity`, `accumulation_lower_bound`, `repair_lower_bound` (one-site-write write-count lower bounds); T-B6-1 is the register-accounting specialization of the same counting principle, not a new formalization.
- `notes/spontaneous_organization/round2/dispositions.md` D-R2-03 (B1/B4 absent) and D-R2-05 (B2 scope): this note's endogenous-costed model and frontier partially address the residue of D-R2-03 for finite worlds; infinite and general claims remain open.

### 7.3 Search leads examined and corrected / not used as evidence

- **Alon–Hoory–Linial "Moore bound for irregular graphs"**: a search lead suggested an average-degree *diameter* bound; checking the primary PDF (https://web.math.princeton.edu/~nalon/PDFS/ahl1.pdf, p. 1) shows the result is a **girth** lower bound for irregular graphs, not a diameter upper bound. It is therefore **not used**; only the maximum-degree Moore bound (Miller–Širáň) enters T-B6-2(2). Recorded to prevent an average-degree misreading.
- Hassin–Tamir (1995) "On the minimum diameter spanning tree problem" (*Information Processing Letters* 53(2):109–111): located, but the fetched PDF yielded no extractable text (image-only); the minimum-diameter spanning tree values used here are computed exhaustively by this prototype, so no Hassin–Tamir statement is relied upon. Recorded as a lead only.
- Web-search snippets on network maintenance cost / self-stabilizing overlays were leads only; no claim rests on them.

### 7.4 Claims explicitly not made

- No physical spacetime, dimension, curvature, gravitational, quantum or agency claim; no identification of graph diameter with physical distance or of register count with energy.
- No claim that the declared models are canonical, or that the finite n≤8 values extrapolate asymptotically; no infinite-site/asymptotic theorem.
- No priority claim; no independent blinded discovery claim (single-worker unblinded exact calibration; verifier is a separate code path, not a blinded team).
- No claim that "low diameter is never helpful": it is helpful only relative to a declared latency/rate interface, and then it is either supplied free or paid in registers.
- No sufficiency claim for the maintenance capacity bound beyond the declared chain, and no claim that $k_{\mathrm{cap}}$ is the exact boundary in other stochastic models.
