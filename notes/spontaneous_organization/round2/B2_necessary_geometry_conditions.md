# B2 — Necessary Geometry Conditions for Long-Lived Organization under Local Resource Constraints

*Round 2 Program B, worker B2. Governing vision: [`DIRECTION.md`](../../../DIRECTION.md).*
*Read in full before this note: `AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`, `notes/spontaneous_organization/round2/orientation.md`, `notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. No audit loop was run.*

**Status labels used below.** *Established (external):* a theorem/definition from a primary source read with exact locator. *Internal prior evidence:* a result already recorded in this repository. *Finite exact artifact:* an exact computation in this note's prototype; valid only for the declared finite worlds and models, no priority claim. *Open:* unresolved or requiring extra hypotheses. *Unclaimed physical lift:* no physical/geometric/quantum/gravity claim.

**No physical curvature claim.** Every graph in this note is a declared potential-adjacency specialization. No metric, dimension, lattice, spacetime, manifold, Lorentzian, quantum or gravitational interpretation is asserted. “Ordered” and “low-diameter” refer only to finite graph properties (ball growth, diameter, isoperimetry), not to physical space.

---

## 0. Orientation record (required by `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** Under local resource constraints, which geometric properties (locality, redundancy, boundaries, horizons, transport capacity, diameter) become *necessary* for organization to persist and remain generative, and which are contingent or representation-relative? The programme question is whether sustained organization constrains the causal fabric; this worker asks only for scoped necessary conditions and boundary counterexamples.

2. **Alternative explanations and assumptions.** (a) Geometric properties might be genuine necessities: all long-lived organizations must have small diameter, boundaries, high connectivity, etc. (b) They might be artefacts of a supplied graph and a one-site-write event semantics; under writable damage any surviving seed may regenerate through a connected graph, making geometry causally idle. (c) Low diameter and small boundary may be confused with each other or with dimension; high degree may be confused with redundancy. (d) “Long-lived” may hide a probability law or an absorbing class: in finite closed worlds with positive-rate damage, eventual extinction is unavoidable, so only expected/conditional lifetime or infinite families can be long. Assumptions made here are explicit: finite local-event worlds without primitive global time, additive event costs, one-site writes, declared read sets, declared damage/repair/observation interfaces; geometry is always relative to a declared interaction graph or realized dependency graph.

3. **What counts as an advance, a boundary result, a failure.** Advance: a property-by-property map of what is necessary in which exact class, with proofs for kinematic/resource inequalities and exact counterexamples where geometry drops out. Boundary: counterexamples showing low diameter, small boundary, high degree and high nominal cut capacity are neither necessary nor sufficient; finite closed stochastic extinction. Failure: inferring a physical geometry from the declared graph, treating one scalar as “geometry,” presenting theorem/test counts as conceptual progress, or claiming a general necessity without its damage/repair/rate hypotheses.

4. **Avoiding count/checklist progress.** The verification gates, Lean/test counts and tamper probes below are reproducibility scaffolding only. The substantive content is (i) the separation between *kinematic/resource necessities* and *contingent graph properties*, and (ii) the exact demonstration that in the base writable-damage model geometry is screened out, while specific damage/rate models make redundancy/separator and renewal conditions bind.

5. **Unresolved and redirection.** Open: endogenous (self-maintained) links rather than supplied potential adjacency; typicality and fair-schedule robustness; infinite/growing families and non-absorbing recurrent classes; quantitative scaling of lifetime with geometry; observer-recoverable geometry from interventions only; Lean formalization of the load-bearing general bounds; whether the “self-necessitation” condition (TM-40) holds in any nontrivial world. Findings here redirect away from asking “which topology is necessary” toward asking “which damage/rate/repair interface makes which separator or horizon inequality bind.”

---

## 1. Operational model and exact scopes

### 1.1 Finite local-event worlds

A **local-event world** is a finite set of sites \(V\), a finite state alphabet \(\Sigma\), a finite event family \(\mathcal E\), and an initial state \(s_0\). Each event \(e\in\mathcal E\) declares a read set \(R_e\subseteq V\), a single write site \(w_e\in V\), and a partial rule \(f_e:\Sigma^{R_e}\times\Sigma\to\Sigma\cup\{\bot\}\); it is disabled when the output is \(\bot\), otherwise it writes \(f_e\) at \(w_e\) and leaves all other sites unchanged. A **history** is a finite word \(e_1\cdots e_L\); legality is sequential enabledness; **cost** is additive with \(c(e)\ge c_{\min}>0\). There is no global clock, round counter, metric, lattice or supplied time coordinate; temporal order is the partial order of event occurrences (with local-event independence as in `SpontaneousOrganization.lean` Mazurkiewicz trace equivalence), never a linearization count.

An **organization predicate** \(O\) is a declared predicate on states, and the active support \(A(s)\subseteq V\) is the set of sites carrying declared organizational values. For readability this note uses the Round-1 Lane-D base family on a declared graph \(G\): states VACANT / RAW / SCAFFOLD / ROLE; events `nucleate_i`, `grow_i`, `role_i`, `disrupt_i` read the declared neighbours of \(i\) and write \(i\); \(O\) is `scaffold ≥ 3 and role ≥ 2`; the canonical 5-event witness uses 2 RAW monomers and consumes 5 organized sites (3 SCAFFOLD + 2 ROLE). The prototype additionally defines the minimal channel model for blocked damage (Section 4).

### 1.2 Three scoped meanings of “long-lived”

- **(LL-∃) Bounded-repair viability.** There is an accessible organized class \(C\subseteq O\) such that for every organized state \(s\in C\) and every allowed damage set \(D\) (of size at most \(k\), applied by local events), there is a constructive local repair word of cost at most \(B_k\) ending in \(O\), using only declared events and no supplied external structure. This is existential reachability-with-budget; it is not typicality or fair-schedule robustness.
- **(LL-gen) Cumulative/self-enabling viability.** From repaired states there is a further word of cost at most \(B_g\) reaching \(O'\supset O\) in the declared organization profile while remaining repairable. The general resource/causal-cone bounds below apply to the engineering/repair part; cumulative claims are not tested here beyond noting the base goal.
- **(LL-typ) Long expected/conditional lifetime.** A declared stochastic local process is specified. In a finite closed world where an absorbing loss class is accessible from every reachable state with positive probability, extinction is almost sure and expected extinction time is finite; geometry can change the scaling of that finite lifetime (external example in §3.6), not make it infinite. Infinite families or closed recurrent organized classes require additional hypotheses and are outside this note.

### 1.3 Local resource constraints used in the theorems

- **(R1) One-site write:** every event writes exactly one site; a state change affects at most one site.
- **(R2) Read radius \(r\):** a declared potential graph \(G=(V,E_G)\) is given and \(R_e\subseteq B_G(w_e,r)\) for every \(e\). With \(r\) unbounded, the radius/horizon part of Theorem 1 fails (but the cardinality part survives).
- **(R3) Damage model:** a disturbance sets selected sites to an **inactive value**. Two distinct submodels matter:
  - **writable damage:** damaged sites may be overwritten by constructive events later;
  - **blocked damage / blocked enablers:** damaged sites cannot be overwritten (or an enabler cut is permanently unavailable during the repair window).
  This distinction is load-bearing.
- **(R4) Budget/cost:** repair has event budget \(B\) or additive cost \(C\) with \(c(e)\ge c_{\min}\); if a per-site or per-channel rate cap is declared, a fifth parameter (channel capacity) enters.
- **(R5) Observation/interface:** if boundary or transport observables are discussed, a declared interaction interface or cut partition is specified. Without it, “boundary” is not intrinsic.

### 1.4 Supplied, realized, effective, observer-recoverable

Following `DIRECTION.md` and Lane D:
- **Supplied potential graph \(G\):** explicitly declared specialization (all finite prototypes here).
- **Realized dependency graph \(D(s)\):** directed edge \(i\to j\) when some event writing \(j\) actually reads \(i\) and its output depends on \(i\)'s value at the relevant state. It can be much smaller than \(G\) (single raw is inert in Lane D despite connected \(G\)).
- **Effective causal geometry:** the structure recovered from interventions/repair costs on \(D(s)\), not from \(G\).
- **Observer-recoverable geometry:** only what the declared observation interface distinguishes. Lane D's \(Q_4\cong C_4\square C_4\) equivalence shows external dimensional labels are not recoverable; a restricted signal interface that excludes a shortcut action is bisimilar to baseline (Lane D §6). No intrinsic geometry is inferred here.

---

## 2. Answer in one table

| Property | Necessary for long-lived organization? | Exact scope | Boundary/counterexample |
|---|---|---|---|
| **Locality (read radius \(r\))** | Not emergent, but necessary as a *hypothesis* for propagation/cost bounds | T1 under (R1)+(R2) | Global reads violate T1's radius bound; one-site write cardinality still holds; multi-write violates cardinality |
| **Horizons (causal cones)** | Yes, in the operational sense that repair dependencies must lie within the causative horizon of live sources before the budget expires | T2; depends on declared dependency relation \(D\) and budget \(B\); finite per history under locality | With global read, target can be written in one event; horizon condition is vacuous; with a huge budget, any finite graph is covered |
| **Redundancy (enabling/separator redundancy)** | Necessary for LL-∃ under **blocked** damage/no-external-seed and tight one-step repair; not necessary under writable damage | Prop. 3.1 (enabling redundancy/construction closure); Prop. 3.2 (separator; Menger/Diestel Thm 3.3.1 p. 71) on the *realized* support dependency graph | Base writable-damage probe: all recoverable damage in 1 event/site, min unrecoverable size 3 and topology-invariant; one surviving scaffold regrows everything |
| **Boundaries** | Not intrinsic; interface-relative only. Conditional renewal inequality if damage couples to a declared interface and budget is limited | T4; depends on declared interface and damage process; no intrinsic spatial boundary in finite event worlds | Star8 min balanced vertex boundary 1 but \(\kappa=1\); complete8 boundary 4/16 but \(\kappa=7\); path8 boundary 1 but diameter 7; boundary alone neither sufficient nor necessary |
| **Transport capacity** | In sequential one-event semantics the only universal capacity is 1 site-write/event; graph cut capacity is not a necessary geometric invariant. Conditional cut inequality only under declared concurrency/per-channel rates | T5; Ford–Fulkerson max-flow/min-cut when rates declared; Goemans Thm 4.3 p. 5 | Path and complete graph both have sequential throughput 1 write/event; complete high nominal cut capacity cannot repair >1 site/event sequentially |
| **Diameter** | Not necessary; no monotone advantage. Conditional latency role: smaller diameter reduces worst-case distance lower bound under locality; with bounded degree low diameter forces exponential ball growth | T6; Moore bound (Miller–Širáň Eq. (1) p. 5); Lane D invariant base minima; Mountford et al. bounded-degree trees (including paths) have exponential expected lifetime | Star8 diam 2 \(\kappa=1\) vs Wagner M8 diam 2 \(\kappa=3\); cube Q3 and Wagner M8 both 3-regular \(\kappa=3\) but diam 3 vs 2; base writable model outcome identical across diam 1..7 |

---

## 3. Theorems, proofs and counterexamples

### 3.1 T1 — Local causal cone and one-site-write bounds

**Theorem 1 (finite local-event kinematics).** Let \(W\) be a finite local-event world and \(w=e_1\cdots e_L\) a legal history from \(s\) to \(t\).

1. *(Cardinality / write bound.)* For every predicate \(A\), \(|A(t)\setminus A(s)|\le L\). More generally \(|\{v:t(v)\ne s(v)\}|\le L\).
2. *(Cone bound.)* Assume (R2) with read radius \(r\) and declared graph \(G\). For every site \(u\), the value \(t(u)\) depends only on initial values in \(B_G(u,rL)\). Equivalently, if two initial states agree on \(B_G(u,rL)\) and the same word is legal in both, they give the same final value at \(u\).
3. *(Latency corollary.)* Suppose a site \(v\) is not active in \(s\) and is active in \(t\), and every initially active site lies at \(G\)-distance at least \(D\) from \(v\). Then \(L\ge\lceil D/r\rceil\). If \(k\) sites that are inactive in \(s\) are active in \(t\), then \(L\ge k\). Hence \(L\ge\max(k,\lceil D/r\rceil)\). With additive costs bounded below by \(c_{\min}\), the cost is at least \(c_{\min}\max(k,\lceil D/r\rceil)\); a per-site weighted cost gives the sum over newly active sites.

**Proof.** (1) Each event changes at most one site; a site's final value different from initial must have been written at least once. (2) Induction on the prefix length: at step \(j\), the value written at \(w_{e_j}\) is a function of values at \(R_{e_j}\) and \(w_{e_j}\) just before step \(j\); by induction each of those depends on initial values within radius \(r(j-1)\) of that read site, hence within \(rj\) of \(w_{e_j}\); unwritten sites retain their previous dependence. (3) Specialize (1) to the \(k\) newly active sites and (2) to the site \(v\) at distance \(\ge D\) from all initially active sites. ∎

**Correspondence.** The cardinality statement is the general form of `first_writer_necessity` (line 185), `accumulation_lower_bound` (line 202) and `repair_lower_bound` (line 234) in `experiments/spontaneous_organization/lean/SpontaneousOrganization.lean`; those Lean theorems are for one-site-write worlds and have no clock. The cone statement is an asynchronous event-history analogue of the standard locality observation that \(t\) rounds of a distributed algorithm can see only the radius-\(t\) neighbourhood (Linial 1992, p. 194; Theorems 2.1/2.2 pp. 195–196; Proposition 2.3 p. 197). It does not import Linial's synchronous round model.

**Boundaries / counterexamples.** (i) *Global read defeats the radius bound:* if an event may read every site, a target at distance \(D\) can be written in one event; (b) the one-site-write cardinality bound still holds. (ii) *Multi-write defeats the cardinality bound:* a single broadcast event can activate \(k\) sites (recorded as the nonlocal broadcast boundary in `manuscript_necessary_fabric.md` §4.2). (iii) If \(G\) is disconnected, distance is infinite and no local event creates an edge across components; this is a statement about the declared graph, not a physical barrier. (iv) The bound is an *existential lower bound* on word length, not a typical cost; it says nothing about stochastic lifetimes.

**Consequence for “horizons.”** Under (R1)+(R2), every finite history has a finite causal cone of radius \(rL\); a site outside the cone cannot be influenced within \(L\) events. This is the only sense in which a finite horizon is forced by locality. It does not force a global horizon, a common light cone, or a global time.

### 3.2 T2 — Repair horizon coverage

Define the **realized dependency relation** \(D\) at a state/class: \(i\to j\) if some event writing site \(j\) reads \(i\) and \(j\)'s written value can depend on \(i\)'s value (treating disabled as an output; Lane D's behavioral influence). For a word \(w\), the **causal dependency subgraph** contains the directed edges from read sites to the written site for each event occurrence in \(w\). Let \(S_{\text{live}}\) be the sites that carry active enabling values after damage \(D_{\text{dam}}\), and let \(J\) be a set of sites that must be active in the repaired organization (e.g., at least enough scaffold/role sites to satisfy \(O\)).

**Proposition 2 (horizon coverage necessary condition).** If a repair word of length \(L\) restores \(O\) from the damaged state, then (i) every \(j\in J\) must be reachable in the realized dependency relation from \(S_{\text{live}}\) by a directed path of length at most \(L\), and more sharply (ii) the occurrences of events in the word contain a directed connecting subgraph (an out-arborescence/Steiner union) from \(S_{\text{live}}\) to \(J\) with at most \(L\) event occurrences. In particular \(L\ge\max_{j\in J} d_D(S_{\text{live}},j)\), and the causal horizon of radius \(B\) from the live set must contain every required target for a \(B\)-event repair.

**Proof.** Every site whose value changes from inactive to active in the word must be written by some event occurrence (T1(1)). Trace the read dependencies of that occurrence recursively backward through earlier occurrences in the word; because the word is finite, this yields a finite directed dependency subgraph rooted in values already active at the damaged state (or supplied by enabled events) of depth at most the number of events and reaching the active target. If no such path exists in \(D\), no event can create the required active value; if the shortest path has length \(>L\), more than \(L\) event occurrences are needed. ∎

**Exact finite check.** In the prototype's grow-only support model (start with one active SCAFFOLD seed at \(s\); `grow_i` writes SCAFFOLD at a vacant neighbour of an active SCAFFOLD; no other events) we computed exact BFS over \(2^n\) states for all 49 ordered pairs in each of the seven n=8 worlds. In every world, for every pair, the minimum number of events to make \(t\) active equals the graph distance \(d_G(s,t)\); the maximum over pairs equals the diameter. All pairs matched (74-check verifier; one check per world plus a full all-pairs equality flag). This confirms both the lower bound and its attainability by path growth for this model.

**Boundaries.** The bound is conditional on “repair must use active enabling values propagated by the declared events.” A globally readable oracle, a multi-write broadcast, or a pre-supplied remote backup breaks it. If damage is not repaired but merely tolerated (e.g., organization predicate still holds after a damaged site because redundant support remains active), none of the damaged sites need be in \(J\), so the target set \(J\) must be the *essential* sites for \(O\), not all damaged sites. Also, a history may reuse events along shared paths; the lower bound is the minimum connecting subgraph cost, not the sum of pairwise distances in general.

### 3.3 T3 — Redundancy, hitting sets and separator necessity

This is the property most often claimed informally (“the network must be redundant”). The exact answer splits by damage model.

**Proposition 3.1 (enabling redundancy: one-step and sequential).** Fix a state \(s\in O\) with active support \(A\), and for each \(j\in A\) a declared family \(\mathcal E_j\) of enabling subsets: every event that writes an active value at \(j\) requires at least one active site from some \(E\in\mathcal E_j\) (the event is disabled if all sites in that read subset are inactive). Let \(D\subseteq A\) be a damage set with all sites in \(D\) set inactive.

1. *(One-event restoration.)* A single repair event restoring \(j\) from the damaged state requires some \(E\in\mathcal E_j\) with \(E\setminus D\ne\emptyset\); otherwise every enabling alternative is entirely inactive and the event is disabled. In a declared one-step-per-damaged-site repair window, where all \(k\) damaged essential sites must each be written by an event enabled from pre-window surviving active sites (no repaired site may serve as an enabler in the same window), this condition is necessary for every damaged essential \(j\). For a single enabling set per site, uniform recovery for all damage sets of size \(\le k\) then requires \(|E_j|\ge k\): if \(|E_j|<k\), the adversary damages \(j\) and all (at most \(k-1\)) enablers, leaving no surviving enabler.
2. *(Sequential multi-step repair.)* If repaired sites may serve as enablers in later events, the correct necessity is a *construction ordering* from the live set \(S_{\text{live}}\subseteq A\setminus D\): define the monotone closure \(\mathrm{cl}(S_{\text{live}})\) by repeatedly adding any site \(j\) for which some \(E\in\mathcal E_j\) intersects the current active set. Ignoring distance/budget, every essential target must lie in \(\mathrm{cl}(S_{\text{live}})\); otherwise no finite repair word exists. A sequential repair can therefore repair an enabler first and then use it for \(j\), so \(E_j\setminus D\ne\emptyset\) is not necessary for multi-step repair; the iterative closure condition and the T2 budget/horizon lower bound replace it. The exact budget is at least the size of a minimum dependency connecting subgraph from \(S_{\text{live}}\) to the essential targets (T2).

**Proof.** (1) The first event restoring \(j\) reads an enabling subset \(E\in\mathcal E_j\); if \(E\subseteq D\), every site in \(E\) is inactive, so the rule's enabling condition fails. Counting: to leave at least one element of \(E_j\) outside any damage set of size \(\le k\) that contains \(j\), one needs \(|E_j|\ge k\). (2) Any finite successful repair word induces a finite construction ordering; each new active site's first activating event must have read an enabling subset intersecting the already active sites (initially \(S_{\text{live}}\)), so induction places every repaired essential target in \(\mathrm{cl}(S_{\text{live}})\). ∎

**Proposition 3.2 (separator redundancy in a blocked-enabler model).** Suppose damage set \(D\) blocks its sites (they cannot become active during the repair window), and all other sites may be activated by the declared dependency events from the surviving active sites. If a required target \(j\in D\) is separated from the surviving active set \(S_{\text{live}}\) by \(D\) in the realized directed dependency graph, then \(j\) cannot be reactivated. For two nonadjacent terminals \(s,t\) in an undirected adjacency-based dependency graph, the minimum number of internal vertices separating \(s\) from \(t\) equals the maximum number of internally vertex-disjoint \(s\)-to-\(t\) paths (Menger 1927; Diestel, *Graph Theory*, 5th ed., Theorem 3.3.1, p. 71; Corollary 3.3.5(i), p. 75; global connectivity version Theorem 3.3.6, p. 76). Hence \(k\)-fault tolerance to arbitrary blocked non-terminal sites requires minimum internal separator \(>k\), equivalently at least \(k+1\) internally vertex-disjoint realized dependency paths between every source–target pair; a necessary (weaker) precondition is minimum degree at least \(k+1\) among internal support sites (for a graph with more than \(k+1\) vertices; otherwise deleting a low-degree vertex's neighbours separates it with \(\le k\) vertices). This is a property of the *realized support dependency graph at the organization state*, not of the supplied potential graph.

**Proof.** Deleting all sites of a minimum separator removes every dependency path from live sources to the target, so no constructive event can generate the target value in the blocked-damage model. Menger's theorem gives equality of separator size and disjoint-path count; if some separator has size \(s\le k\), the adversary blocks those \(s\) sites. For the degree precondition: if an internal vertex has degree \(\le k\), deleting its neighbours separates it using at most \(k\) vertices (Diestel Theorem 3.3.6, p. 76). ∎

**What the exact prototype shows (finite exact artifact).** In the Lane-D base family on 7 n=8 worlds of diameters 1–7 (path8, cycle8, grid2x4, star8, complete8, cube_Q3, Wagner M8), with a 5-site goal state (3 SCAFFOLD + 2 ROLE) and **writable** damage:

- In every world, every damage set of size 1 or 2 is recoverable, with exact minimum repair cost equal to \(|D|\).
- For size 3, exactly 1 of 10 damage sets is unrecoverable: the set of all three SCAFFOLD sites; the other 9 recover with cost 3.
- For size 4, 3 of 5 recover with cost 4; the 2 unrecoverable sets are precisely those containing all three SCAFFOLD sites. Size 5 (all organized sites) is unrecoverable.
- Thus **minimum unrecoverable damage size = 3 in every world**, exactly the sets containing all three SCAFFOLD sites; every recoverable set has min repair cost equal to its size. These values are identical for path (diameter 7, \(\kappa=1\), boundary 1/1), star (diameter 2, \(\kappa=1\), boundary 1/4), complete (diameter 1, \(\kappa=7\), boundary 4/16), and the 3-regular cube/Wagner worlds.

So under writable damage, **the production redundancy of having 3 independent SCAFFOLD production sites is what matters; graph diameter, vertex connectivity, boundary and degree are causally idle** for these finite minima. One surviving SCAFFOLD can regrow across any connected graph, and the exact minimum repair cost is the one-site-write count \(|D|\). Redundancy becomes a nontrivial *geometric* constraint only when damage blocks sites/gates or when a tight budget forbids regrouping from a single seed.

**Exact Menger/redundancy probe (finite exact artifact).** For all nonadjacent terminal pairs in the 7 n=8 worlds, minimum internal vertex separator equals maximum internally vertex-disjoint paths (all nonadjacent pairs matched the identity; prototype verification). Minimum separators over nonadjacent pairs: path8 1 (21 pairs), cycle8 2 (20), grid2x4 2 (18), star8 1 (21), cube_Q3 3 (16), Wagner M8 3 (16); complete8 has no nonadjacent pair and conventional \(\kappa(K_8)=7\). This gives exact finite witnesses for the pairwise redundancy theorem and shows why diameter alone is not the invariant: star8 and Wagner M8 both have diameter 2 but separators 1 vs 3; cube_Q3 and Wagner M8 are both 3-regular with \(\kappa=3\) but diameters 3 vs 2. The prototype's independent verifier rechecks all these identities and catches 9/9 tamper probes.

**Counterexamples.**
- *Star8:* diameter 2, hub degree 7, min balanced vertex boundary 1, but \(\kappa=1\) and min nonadjacent separator 1 (the hub). Low diameter and high hub degree do not provide redundancy.
- *Complete8:* diameter 1, \(\kappa=7\), but balanced boundary 4/16 (no protected interior) and sequential write throughput 1/event; maximal vertex redundancy does not yield spatial isolation.
- *Path8:* diameter 7, \(\kappa=1\), balanced boundary 1/1; large diameter does not prevent local repair in the writable-damage model (one seed regrows any connected set).
- *Cycle8 vs grid2x4:* same diameter 4 and vertex connectivity 2 but different degree sequence; diameter and \(\kappa\) do not determine each other.
- *Base writable model:* geometry-invariance recorded above; this is the sharpest counterexample to any unqualified claim that graph geometry is necessary for minimal repair.

**Necessary vs sufficient warning.** Vertex connectivity of \(G\) is not sufficient: enabledness and constructiveness depend on the realized dependency graph and state. Lane D showed single raw is inert even in complete graphs; rule-degree thresholds (path6 \(\tau=3\) fails, grid/star/complete with three raw neighbours reach the goal) further decouple topology from formation. Also, in the base family the number of SCAFFOLD sites needed for the predicate (3) sets the extinction threshold; this is an organization-specific production count, not a geometric invariant.

### 3.4 T4 — Boundary/interface exposure and renewal capacity

**Boundary is not intrinsic here.** In a finite local-event world with no metric/embedding, there is no sphere or spatial surface. Two operational surrogates appear:
1. **Graph boundary of a support set \(A\)** relative to a declared potential graph \(G\): external vertex boundary \(\partial_G A=\{v\notin A:\exists a\in A,\{v,a\}\in E_G\}\), and edge boundary \(\partial_E A\); isoperimetric constants \(c(G),\iota(G)\) and edge expansion \(h(G)\) are defined relative to \(G\) (Alon–Benjamini–Stacey 2004, pp. 3–4; Hoory–Linial–Wigderson 2006, Definition 2.1 p. 452).
2. **Interaction/interface boundary** relative to a declared observer or environment event family: sites in \(A\) that are read or written by external events, or external sites they read/write. This is model/observer-relative.

**Proposition 4 (renewal inequality).** Fix a declared maintenance window and disturbance family \(\mathcal D\) with a declared maximum number of damage events per window (or expected count \(\mu\)). Let \(r(D)\) be the minimum constructive repair cost to restore \(O\) from damage \(D\), and let \(B\) be the maximum constructive events available per window, with event costs at least \(c_{\min}\). Then LL-∃ requires \(r(D)\le B\) for every \(D\in\mathcal D\). If \(D\) is a size-\(k\) burst of blocked sites at an interface, then \(r(D)\ge k\) (T1) and, if repair relays across distance \(d\) from live sources to interface sites, \(r(D)\) is at least the corresponding dependency connecting-subgraph size (T2). In a sequential one-write-event model, if every active site can be independently damaged at expected rate \(\delta\) per event and repair throughput is at most one site write per event, then the renewal/drift necessary condition is \(\delta\,|A|\le 1\); if the world is finite and the loss class is accessible, extinction is almost sure regardless (finite Markov chain; contact-process instantiation in Mountford et al. 2016 accepted ms. p. 2).

**Boundary size consequence.** Boundary size enters only through the disturbance family: if damage is uniform over all sites, boundary size plays no role; if damage is localized to a declared interface, small interface exposure reduces the number/rate of allowed damage sets. It is neither necessary nor sufficient by itself:
- star8 has min balanced vertex boundary 1 (hub) but \(\kappa=1\);
- complete8 has min balanced vertex boundary 4 and edge boundary 16 but \(\kappa=7\);
- path8 has min balanced vertex boundary 1 and edge boundary 1 but diameter 7 and \(\kappa=1\);
- cycle8 has boundary 2/2 and \(\kappa=2\); grid2x4 boundary 2/2 and \(\kappa=2\).
A boundary scalar therefore does not order resilience or lifetime.

**Conceptual contrast (do not over-transfer).** Varela–Maturana–Uribe define autopoietic organization as a network of component productions that recursively realizes itself as a unity and state: “The necessary feature is the presence of a boundary which is produced by a dynamics such that the boundary creates the conditions required for this dynamics” (BioSystems 5(4), pp. 191–192, PDF pp. 5–6). That is a claim about their specific biological/autopoietic organization and a two-dimensional model; it is not a theorem of finite local-event worlds and does not establish that a spatial boundary is necessary here. In our model, only a declared interaction interface can make boundary exposure operational, and even then the necessary inequality is the renewal/budget inequality above, not “small boundary.”

### 3.5 T5 — Transport capacity and cuts

**Sequential semantics.** With one-site writes and events occurring one at a time, every event changes at most one site; the global write throughput is exactly one site per event. There is no separate graph “bandwidth” invariant: a path, a grid, a complete graph and an expander all have the same sequential throughput. The graph can affect *latency* (distance lower bound T1/T2) and *redundancy* (separators T3), not sequential capacity. Per-site weighted costs \(c(e)\) can make certain sites or channels expensive (Stage-1 weighted study), but that is a declared cost specialization, not a topology theorem.

**Conditional rate/concurrency model.** If the world declares concurrent events with channel capacities \(u_e\) or per-site/per-window write rates \(\beta_i\), then the standard cut-set/max-flow inequality applies: for any cut separating sources from required targets, the feasible repair flux is at most the sum of capacities across the cut; max-flow equals min-cut (Ford–Fulkerson 1956, *Canad. J. Math.* 8:399–404, DOI 10.4153/CJM-1956-045-5; standard statement verified in Goemans 2015 lecture notes Theorem 4.3 p. 5 and arc-disjoint/Menger Theorem 4.4 p. 7). Only in such a declared model does graph cut capacity become a necessary constraint on long-lived maintenance. The cut capacity then competes with the damage rate in a renewal inequality like Proposition 4.

**Counterexamples to unqualified “transport capacity” necessity.**
- Sequential path8 vs complete8: both repair one site per event; complete's higher edge connectivity cannot improve sequential throughput.
- Star8 hub: all leaf-to-leaf traffic passes through one site with \(\kappa=1\); high degree at the hub does not create parallel *site-disjoint* channels in the sequential one-site-write model. A single hub disruption blocks the cut.
- Bounded-degree expanders: Alon–Benjamini–Stacey Theorem 2.1 (p. 4) shows uniqueness of large components under independent random *edge* retention for vertex \(b\)-expanders with max degree \(\le\Delta\); this is a random-edge-loss robustness theorem, not a theorem about our sequential event transport or about deterministic site-block damage. We record it as an external conditional result only.

### 3.6 T6 — Diameter, ball growth and ordered vs low-diameter networks

**Diameter is not necessary for long-lived organization.**
1. *Internal prior exact evidence (Lane D).* Across 13 finite n=6/8 worlds (path, cycle, grid, star, complete, K3,3, cube Q3, Wagner M8), matched-budget base-rule formation/single-repair/double-repair/environment-ablated-repair minima are topology-invariant: formation 5, single repair 1, double repair 2, triple-scaffold damage unrecoverable. Goal-state multiplicity ranges 3→560 and producer redundancy 6→14, but minimal self-maintenance does not infer geometry (`experiments/spontaneous_organization/lanes/d_geometry/FINDINGS.md` §2; theorem_map TM-26/27; unblinded/provisional finite evidence).
2. *This probe.* Across 7 worlds with diameters 7, 4, 4, 2, 1, 3, 2, writable-damage minimal repair costs and extinction size are identical (Section 3.3, exact).
3. *Stochastic local dynamics counterpoint.* Mountford–Mourrat–Valesin–Yao (2016, *Stochastic Processes and their Applications* 126(7):1974–2013; accepted manuscript PDF) state that the contact process on every finite graph dies out (p. 2), yet for any \(d\ge2\), \(\lambda>\lambda_c(\mathbb Z)\) there is \(c>0\) with \(\liminf_{n\to\infty}\inf_{T\in\Lambda(n,d)}\mathbb P[\tau_T\ge e^{cn}]=1\) and \(\liminf \inf \log \mathbb E[\tau_T]/n\ge c\) (Theorem 1.1, p. 3), where \(\Lambda(n,d)\) is the set of connected trees on \(n\) vertices of degree at most \(d\) (p. 3). \(\Lambda(n,d)\) contains paths of diameter \(n-1\). Thus large-diameter bounded-degree ordered structures can have expected extinction time exponential in \(n\) in a declared local stochastic model; low diameter is not necessary for long expected lifetime. Conversely, finite graphs still die out a.s., so geometry cannot buy eternal persistence in a finite closed stochastic world.

**Conditional diameter lower bound under bounded degree.** Suppose (R2) with max degree \(\Delta\) and organization support contains \(m\) sites within a graph of diameter \(D\). Then the Moore bound gives \(m\le M_{\Delta,D}=1+\Delta\sum_{i=0}^{D-1}(\Delta-1)^i\) (for \(\Delta\ge3\); \(2D+1\) for \(\Delta=2\)) (Miller–Širáň, “Moore graphs and beyond,” *Electronic Journal of Combinatorics* DS14, 2005, Eq. (1), p. 5). Equivalently, low diameter with bounded degree forces exponential ball growth in \(D\). This is verified exactly for all seven prototype worlds (e.g., path8: \(n=8\le15\) for \(\Delta=2,D=7\); cycle8: \(8\le9\); cube Q3: \(8\le22\); Wagner M8: \(8\le10\); complete8: \(8\le8\)). It shows that a bounded-degree low-diameter world cannot also have low-dimensional polynomial ball growth; it does **not** say low diameter is required.

**Expansion and ball growth.** Hoory–Linial–Wigderson define edge expansion \(h(G)=\min_{|S|\le n/2}|\partial S|/|S|\) (Def. 2.1, p. 452), give the discrete Cheeger inequalities (Thm 2.4, p. 454), and state that an expander \((n,d,\alpha)\)-graph has diameter \(O(\log n)\) via ball growth (pp. 454–455). The heuristic behind that statement is exactly \(|B(x,r+1)|\ge(1+\varepsilon)|B(x,r)|\) while \(|B(x,r)|\le n/2\). Expansion is a graph-theoretic isoperimetric property, not physical curvature or dimension.

**Exact prototype ordered-vs-low-diameter comparison (finite exact artifact).**

| world | \(n\) | max deg | diam | \(\kappa\) | bal. vert/edge bdry | min nonadj. sep. | Moore \(M_{\Delta,D}\) | mean ball sizes \(r=0,1,2,\dots\) |
|---|---:|---:|---:|---:|---|---:|---:|---|
| path8 | 8 | 2 | 7 | 1 | 1 / 1 | 1 | 15 | 1, 2.75, 4.25, 5.5, 6.5, 7.25, 7.75, 8 |
| cycle8 | 8 | 2 | 4 | 2 | 2 / 2 | 2 | 9 | 1, 3, 5, 7, 8 |
| grid2x4 | 8 | 3 | 4 | 2 | 2 / 2 | 2 | 46 | 1, 3.5, 6, 7.5, 8 |
| star8 | 8 | 7 | 2 | 1 | 1 / 4 | 1 | 50 | 1, 2.75, 8 |
| complete8 | 8 | 7 | 1 | 7 | 4 / 16 | none (all adjacent) | 8 | 1, 8 |
| cube_Q3 | 8 | 3 | 3 | 3 | 3 / 4 | 3 | 22 | 1, 4, 7, 8 |
| wagner_M8 | 8 | 3 | 2 | 3 | 3 / 4 | 3 | 10 | 1, 4, 8 |

- **Ordered/low-degree** (path, cycle, grid): max degree 2–3; polynomial ball growth; small balanced boundaries; \(\kappa\le2\); larger diameter; local damage can be repaired locally if a neighbouring enabler survives, but long-range formation/repair latency is higher.
- **Low-diameter** (star, complete, cube, Wagner, expanders): diameter 1–3; fast formation/coordination latency in T1; but star has \(\kappa=1\) and a single cut vertex, complete has no protected interior and boundary 4/16, cube/Wagner have 3 disjoint paths and boundary 3/4, and bounded-degree expanders have linear edge expansion and \(O(\log n)\) diameter asymptotically (HWL pp. 452–455). Low diameter is not equivalent to redundancy, boundary, or dimension.
- **Matched pairs.** Star8 vs Wagner M8: same diameter 2, \(\kappa\) 1 vs 3. Cube Q3 vs Wagner M8: same 3-regular degree sequence and \(\kappa=3\), diameters 3 vs 2 and ball profiles 1,4,7,8 vs 1,4,8. Cycle8 vs grid2x4: same diameter 4 and \(\kappa=2\), different degree sequences. Complete8 vs path8: diameter 1 vs 7 but identical writable-damage extinction/repair minima.
- **Finite-size warning from Lane D.** At n=16 the 3-regular expander's minimum m=8 edge boundary is 6, which exceeds grid4x4's 4 but is below torus4x4/Q4's 8 (`FINDINGS.md` §3.1; n=20 supplement expander 6 vs grid 5, torus 10). This finite reversal is recorded as a boundary; asymptotic linear expansion is not inferred from n≤64.

**No dimension/curvature claim.** Ball growth and isoperimetric profiles are representation-relative graph observables; the same graph can be labelled as a 2D torus or a 4D cube (\(C_4\square C_4\cong Q_4\), Lane D), and scalar log-log slopes over radii k=1..3 return 1.45 for grid8x8, 1.76 for cube Q6, 1.71 for expander64 (`FINDINGS.md` §3.2). No intrinsic dimension, metric, manifold-like structure, physical curvature or gravitational interpretation is claimed. A physical lift would require additional explicit axioms; compare the Bombelli–Henson–Sorkin finite-valency obstruction for Lorentz-invariant discrete structures (arXiv:gr-qc/0605006, Theorem 1 p. 4, corollary p. 5) as a boundary on one particular lift, not as evidence for a geometry here.

### 3.7 Combined necessary-condition statement (LL-∃ scope)

**Corollary 3.7.** Fix a finite local-event world with one-site writes (R1), read radius \(r\) on a declared graph \(G\) (R2), declared organization predicate \(O\), allowed disturbance family \(\mathcal D_k\) (writable or blocked), and repair budget \(B_k\). If \(O\) is LL-\exists, then for every accessible organized state \(s\) and every \(D\in\mathcal D_k\):

1. *(write capacity)* the number of essential sites that must be made active again is at most \(B_k\) (T1);
2. *(horizon coverage)* every essential target \(j\) lies within directed dependency distance \(\le B_k\) of the surviving live set, and the minimum dependency connecting-subgraph cost from the live set to the essential targets is at most \(B_k\) (T2);
3. *(one-step enabling redundancy)* in a declared one-step-per-damaged-site repair window, every essential damaged \(j\) has an enabling alternative not contained in \(D\); for single-enabling-set rules this requires \(|E_j|\ge k\) for uniform recovery over \(|D|\le k\) (Prop. 3.1(1));
4. *(blocked-damage separator redundancy)* in a blocked-enabler model with adjacency dependency and protected non-terminal targets, the realized dependency graph has no separator of size \(\le k\) between live sources and every essential target, equivalently at least \(k+1\) internally vertex-disjoint dependency paths for every pair (Prop. 3.2, Menger);
5. *(renewal)* if the declared process produces expected damage count \(\mu\) per maintenance window and repair throughput is at most \(\beta_{\max}\) writes per window, then \(\mu\le\beta_{\max}\); with sequential one-site writes \(\beta_{\max}=1\), and in a finite closed stochastic world with an accessible absorbing loss class extinction is a.s. regardless (Prop. 4);
6. *(bounded-degree volume)* if \(G\) has max degree \(\Delta\) and the organization support has \(m\) sites, its diameter \(D\) satisfies \(m\le M_{\Delta,D}\) (Moore); small diameter with bounded degree forces exponential ball growth, not low-dimensional order.

**Nothing in this corollary requires low diameter, small boundary, high cut capacity or any particular dimension.** Those properties enter only through the declared read radius, damage/blocking model, concurrency/rate model, and interface coupling; Section 5 lists exact counterexamples where each unqualified claim fails. Conversely, no claim is made that these conditions are sufficient: LL-\exists also requires actual reachability/enabledness of the declared constructive events, non-vacuous organization predicate, and no hidden supplied structure.

---

## 4. Exact prototype

**Role separation.** Single-worker unblinded exact calibration (generator =
measurement = evaluator); no independent-discovery claim. In the Round-2
protocol vocabulary this is `single_worker_unblinded`; the verifier is a separate
code path (not a separate blinded team), so the finite outputs are provisional
exact calibration artifacts, not discovery results.

Location: `experiments/spontaneous_organization/round2/b_endogenous_geometry/`

Files:
- `b2_core.py` — self-contained exact finite local-event and graph routines:
  - graph constructors for 7 n=8 worlds;
  - exact BFS diameter; exact vertex connectivity by subset enumeration; exact balanced vertex/edge boundaries; exact Moore bound;
  - exact minimum internal vertex separator and unit-vertex-capacity max-flow, checked against each other (Menger);
  - exact horizon BFS over \(2^n\) scaffold subsets (min grow events = distance);
  - Lane-D base nucleus world with canonical raw-pair/goal witness, writable-damage enumeration over all subsets of the 5 organized sites and exact minimum repair cost via monotone constructive BFS;
  - definitions of the channel/blocked-damage model in the module docstring.
- `b2_study.py` — runs the exact study and writes `b2_results.json`; prints the compact table.
- `verify_b2.py` — independently recomputes structural metrics, Menger identities, horizon equality and the full nucleus writable-damage table from saved edges/goal states; runs 9 tamper probes; writes `b2_verification.json`.
- `test_b2.py` — 6 pytest checks.
- `b2_results.json`, `b2_verification.json` — committed outputs.

**Exact results summary** (all values reproduced in the JSON):
- 7 worlds, 74 verifier checks, 0 failed; 9/9 tamper probes caught; pytest 6 passed.
- Menger identity holds for every nonadjacent pair in every world.
- Horizon BFS equals shortest-path distance for every ordered pair in every world; max = diameter.
- Moore bound holds in every world.
- Nucleus writable damage: in every world, for all 32 damage subsets of the 5 organized sites, unrecoverable sets are exactly those containing all 3 SCAFFOLD sites; min unrecoverable size 3; every recoverable set has min repair cost exactly its size. Thus `every_recoverable_cost_equals_damage_size` and `unrecoverable_exactly_scaffold_supersets` are true in all 7 worlds.

**What the prototype does not establish.** It does not establish stochastic persistence, typicality, fair-schedule robustness, cumulative growth, endogenous link formation/maintenance, or behavior at other sizes or rule families. It uses supplied potential adjacency, labelled as such. The exact values are calibration artifacts; no priority claim.

**Reproduction commands (from the prototype directory):**
```
python3 b2_study.py
python3 verify_b2.py
python3 -m pytest -q test_b2.py
```

---

## 5. Counterexample and boundary register

1. **Global read (C1).** If reads are not radius-bounded in \(G\), T1(2) fails: a target at any distance can be written in one event. T1(1) (one-site write cardinality) remains true.
2. **Multi-write broadcast (C2).** If one event writes \(k>1\) sites, T1(1) fails; Stage-1 nonlocal broadcast boundary. Locality and one-site write are independent assumptions.
3. **Low diameter ≠ redundancy (C3).** Star8 vs Wagner M8: both diameter 2; \(\kappa=1\) vs 3, min nonadjacent separator 1 vs 3. Hub degree 7 but min degree 1.
4. **Redundancy ≠ diameter (C4).** Cube Q3 vs Wagner M8: both 3-regular, \(\kappa=3\), but diameters 3 vs 2; ball profiles differ.
5. **Boundary ≠ resilience (C5).** Star8 min balanced vertex boundary 1 with \(\kappa=1\); complete8 boundary 4/16 with \(\kappa=7\); path8 boundary 1 with diameter 7; boundary scalar cannot order them.
6. **Geometry is idle in writable-damage base minima (C6).** Across path/cycle/grid/star/complete/cube/Wagner (diam 1..7, \(\kappa\) 1..7), min unrecoverable damage size is 3 (the three SCAFFOLD sites) and every recoverable set repairs in exactly \(|D|\) events.
7. **Large diameter ≠ short lifetime in a local stochastic model (C7).** Mountford et al. Theorem 1.1 (p. 3): bounded-degree trees including paths have \(\inf_T \mathbb P[\tau_T\ge e^{cn}]\to1\) for \(\lambda>\lambda_c(\mathbb Z)\); yet finite graphs die out a.s. (p. 2). Low diameter is not necessary for exponential expected lifetime.
8. **Finite closed worlds die eventually (C8).** Same p. 2 statement; more generally any finite absorbing Markov chain with accessible absorbing class has finite expected extinction. Eternal persistence in a finite world requires a non-absorbing closed recurrent class or ongoing drive; geometry alone cannot evade absorption.
9. **Sequential throughput invariant (C9).** Path8, complete8, star8 all have global write throughput 1 site/event; high nominal cut capacity does not increase sequential repair flux. Cut capacity binds only under declared concurrency/rate models (Ford–Fulkerson/Goemans).
10. **Boundary necessity is interface-relative (C10).** Closed finite event world with uniform site damage has no distinguished boundary; only a declared interface or graph partition makes boundary exposure operational. Autopoiesis's boundary-production claim (Varela et al. pp. 191–192) belongs to a different model and does not transfer.
11. **Representation equivalence (C11, internal prior).** \(C_4\square C_4\cong Q_4\) via Gray map; all operational profiles coincide; external “2D torus” vs “4D cube” labels are not recoverable (Lane D).
12. **Finite expander boundary reversal (C12, internal prior).** At n=16 the 3-regular expander's m=8 min edge boundary 6 exceeds grid's 4 but is below torus/Q4's 8; no asymptotic expansion claim from finite data.
13. **Rule–topology interaction (C13, internal prior).** path6 \(\tau=3\) fails while grid/star/complete with three raw neighbours reach the goal in 5; geometry alone does not ensure nucleation.
14. **Repeated/delayed damage caveat (C14).** The writable-damage result is existential single-burst recovery. Repeated damage faster than repair throughput can drive extinction even when every single-burst damage is repairable; the renewal inequality (Prop. 4) captures this.

---

## 6. Ordered vs low-diameter networks — synthesis

**No scalar orders them.** A bounded-degree ordered graph (path, cycle, grid) has small per-site degree, polynomial ball growth, small balanced boundaries, long diameter and small vertex connectivity (1 for path, 2 for cycle/grid). A low-diameter graph family can have:
- high vulnerability (star: diam 2, \(\kappa=1\), boundary 1/4, hub cut);
- maximal redundancy but no protected interior (complete: diam 1, \(\kappa=n-1\), boundary 4/16 at n=8);
- moderate bounded-degree redundancy (cube Q3/Wagner M8: diam 2–3, \(\kappa=3\), boundary 3/4);
- asymptotically high expansion and \(O(\log n)\) diameter under a degree bound (bounded-degree expanders; HWL pp. 452–455; percolation-edge uniqueness Alon et al. Thm 2.1 p. 4), but linear vertex boundary rather than small boundary, and finite-size reversal at n=16.

**Which is “better” is regime-dependent.**
- If repair budget is tight and damage is **causal-spatial clusters** (contiguous sites in a supplied graph), low diameter and high vertex connectivity reduce the worst-case dependency distance from surviving sources to damaged sites; ordered networks must relay along long paths or rely on a surviving local scaffold.
- If damage is **blocking and adversarial**, low connectivity/separators dominate: path and star fail at 1 site, cycle/grid at 2, cube/Wagner at 3, complete at n−1. Low diameter alone is irrelevant (star vs Wagner).
- If damage is **writable**, a single surviving production seed can regenerate through any connected graph; then the relevant redundancy is the number of production sites (3 SCAFFOLD sites here), not graph geometry. Geometry contributes only the connectivity precondition (victim graph must remain connected in the relevant space) and creation latency under tighter budgets.
- If organization requires **fast global coordination or long-range formation**, bounded-degree low diameter gives latency \(O(\log n)\) (expansion) versus \(\Theta(n^{1/d})\) for grids; but the same bounded-degree low-diameter network must pay exponential ball growth (Moore bound) and large interface boundary.
- Under **sequential one-site-write semantics**, transport capacity is 1 write/event in all graphs; low diameter buys latency, not bandwidth. Under declared concurrent/rate models, cut capacity adds a separate necessary bound.

**No physical claim.** None of these graph families is asserted to be physical space. “Ordered” is shorthand for finite bounded-degree mesh-like graphs with polynomial ball growth; “low-diameter” is graph diameter/expansion. No dimension, manifold, Lorentzian, curvature, quantum or gravity claim is made.

---

## 7. What remains unresolved / redirect

1. **Endogenous links.** All prototypes use supplied potential adjacency. The programme question asks what active geometry organization itself builds and maintains. A successor should make active links/registers cost events and decay, then ask whether any writable/blocked/interface distinction survives when potential adjacency is not free. Round-2 B1/B3 scope; this B2 note provides only the conditional conditions.
2. **Stochastic and fair-schedule long-lived senses.** Only existential bounded-repair and cited external stochastic examples are analyzed. A declared process law, quasi-stationary behavior, and fair-schedule robustness are open; finite worlds cannot avoid eventual extinction without a recurrent class/drive.
3. **Infinite/asymptotic families.** The Moore/expansion statements are asymptotic, while prototype values are n=8 exact. Exact scaling of repair cost/lifetime and the finite-size expander reversal require asymptotic families; no extrapolation is claimed.
4. **Observer-recoverable geometry.** The interface-relative nature of boundary/transport and the \(Q_4\)/torus equivalence show geometry claims need explicit observations and interventions. A theory of which of T1–T4 are observer-recoverable from behavior alone is open.
5. **Lean formalization.** The general kinematic/resource bound T1 is already partly formalized (`first_writer_necessity`, `accumulation_lower_bound`, `repair_lower_bound`). Formalizing T2 horizon coverage, Prop. 3.1/3.2 (hitting sets/separators) and the renewal inequality in Lean is a concrete next step; none is claimed here.
6. **Self-necessitation.** TM-40 remains open: the current finite models show presence/restorability/sufficiency, not that organization is necessary for its own continuation across all declared continuations. The geometry conditions above do not settle it.

---

## 8. Literature ledger (primary sources read)

All sources were retrieved during this task via `web_search` and `fetch_content`; search snippets were leads only. Exact locators below refer to the fetched text; where a source is cited only through a secondary statement, that is stated explicitly.

### 8.1 External primary sources

1. **Nathan Linial (1992), “Locality in Distributed Graph Algorithms,” *SIAM Journal on Computing* 21(1):193–201, DOI 10.1137/0221015.**
   - URL read: https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf (9 pp.).
   - Locators: p. 194: processors collect data at distance at most \(t\) in \(t\) time units; after \(O(\mathrm{diam}(G))\) time every processor knows the full graph; “at time \(t\) each processor knows the labeling of all nodes at distance \(t\) or less away.” Theorem 2.1 (MIS/cycle lower bound) p. 195; Theorem 2.2 (2-coloring cycle) p. 196; Proposition 2.3 (neighbourhood graphs, \(\chi(N_t(G))\) nonincreasing; equals \(\chi(G)\) for \(t\ge\mathrm{diam}(G)\)) p. 197; Theorem 3.1 p. 198.
   - Use: locality/horizon precedent; the note's T1 is an asynchronous event-history analogue, not a direct transfer of Linial's round-based lower bounds.

2. **Shlomo Hoory, Nathan Linial, Avi Wigderson (2006), “Expander Graphs and Their Applications,” *Bulletin of the AMS* 43(4):439–561, DOI 10.1090/S0273-0979-06-01126-8.**
   - URL read: https://www.cs.huji.ac.il/~nati/PAPERS/expander_survey.pdf.
   - Locators: Definitions 2.1 (edge boundary \(\partial S\), edge expansion \(h(G)=\min_{|S|\le n/2}|\partial S|/|S|\)) and 2.2, §2.1 p. 452; Theorem 2.4 (discrete Cheeger inequalities) p. 454; diameter \(O(\log n)\) consequence via ball growth \(|B(x,r+1)|\ge(1+\varepsilon)|B(x,r)|\) while \(|B(x,r)|\le n/2\), end of §2.4/§2.5 pp. 454–455; geometric view §4 p. 469.
   - Use: expansion/diameter/isoperimetry definitions; no physical dimension claim.

3. **Noga Alon, Itai Benjamini, Alan Stacey (2004), “Percolation on Finite Graphs and Isoperimetric Inequalities,” *Annals of Probability* 32(3):1727–1745, DOI 10.1214/009117904000000414.**
   - URL read: https://arxiv.org/pdf/math/0207112 (20 pp.; arXiv v2 2005).
   - Locators: edge-isoperimetric number \(c(G)\) p. 3; vertex isoperimetric constant \(\iota(G)\) and external boundary \(\partial A\) p. 4; Theorem 2.1 (“vertex \(b\)-expanders of max degree \(\le\Delta\): for every \(p_n\), probability of more than one component of order \(\ge c|V_n|\) tends to 0”) p. 4; remark on expander fault-tolerance p. 5; Lemma 2.2 p. 5; Theorem 2.8 (component order \(\ge|V_n|^\omega\), \(\omega<1\)) p. 11; Conjecture 1.1 p. 2 (transitive bounded-degree graphs with diameter \(o(n/\log n)\)).
   - Use: isoperimetric constants and conditional random-edge robustness of expanders; not transferred to deterministic event-model site damage.

4. **Reinhard Diestel, *Graph Theory*, 5th edition (Springer GTM 173, 2017); Chapter 3 preview read at** https://www.math.uni-hamburg.de/home/diestel/books/graph.theory/preview/Ch3.pdf.
   - Locators: §1.4/§3.3 Menger's theorem, Theorem 3.3.1: minimum number of vertices separating \(A\) from \(B\) equals maximum number of disjoint \(A\)-\(B\) paths (p. 71); global version Theorem 3.3.6: \(k\)-connected iff \(k\) independent paths between any two vertices (p. 76); Corollary 3.3.5 p. 75.
   - Use: exact redundancy/separator duality (Prop. 3.2) and the degree precondition; graph-theoretic only.

5. **Mirka Miller, Jozef Širáň (2005), “Moore Graphs and Beyond: A Survey of the Degree/Diameter Problem,” *Electronic Journal of Combinatorics* DS14, 61 pp.**
   - URL read: https://www.combinatorics.org/files/Surveys/ds14/ds14v1-2005.pdf.
   - Locators: §1 p. 3; Moore bound derivation and Eq. (1) p. 5: \(n_{\Delta,D}\le M_{\Delta,D}=1+\Delta\sum_{i=0}^{D-1}(\Delta-1)^i\) (\(\Delta\ge3\), \(2D+1\) for \(\Delta=2\)); Moore graphs discussion pp. 5–6.
   - Use: T6 bounded-degree/diameter volume tradeoff; verified exactly on the 7 prototype worlds.

6. **Thomas Mountford, Jean-Christophe Mourrat, Daniel Valesin, Qiang Yao (2016), “Exponential Extinction Time of the Contact Process on Finite Graphs,” *Stochastic Processes and their Applications* 126(7):1974–2013, DOI 10.1016/j.spa.2016.01.001; arXiv:1203.2972.**
   - URL read: https://perso.ens-lyon.fr/jean-christophe.mourrat/contactexp.pdf (accepted manuscript, 35 pp.); earlier arXiv v1 also read at https://arxiv.org/pdf/1203.2972.
   - Locators from the SPA accepted manuscript: p. 2 “If \(G\) is a finite graph, then the contact process on \(G\) dies out”; \(\Lambda(n,d)\) defined as connected trees on \(n\) vertices with degree bounded by \(d\), p. 3; Theorem 1.1 p. 3 (\(\liminf_{n\to\infty}\inf_{T\in\Lambda(n,d)}\mathbb P[\tau_T\ge e^{cn}]=1\) and \(\liminf \inf \log\mathbb E[\tau_T]/n\ge c\)); Theorem 1.2 (exponential ratio distribution) p. 3; Theorem 1.3 (power-law graph) p. 4. *Version note:* the earlier arXiv v1 numbers these results differently (Theorem 1.1 log expectation, Theorem 1.3 tail); we cite the accepted SPA manuscript version read here.
   - Use: finite closed worlds die a.s.; large-diameter bounded-degree trees (including paths) can have exponentially large expected lifetime; geometry affects scaling but not absorption. No transfer to the nucleus model without declaring a stochastic law.

7. **Francisco G. Varela, Humberto R. Maturana, Ricardo Uribe (1974), “Autopoiesis: The Organization of Living Systems, Its Characterization and a Model,” *BioSystems* 5(4):187–196, DOI 10.1016/0303-2647(74)90031-8.**
   - URL read: https://homepages.math.uic.edu/~kauffman/MUV.pdf (10 pp. scanned/OCR).
   - Locators: autopoietic organization definition §3 p. 188 (PDF p. 2); boundary quote and six-point key pp. 191–193 (PDF pp. 5–7); “The necessary feature is the presence of a boundary which is produced by a dynamics such that the boundary creates the conditions required for this dynamics” (pp. 191–192, PDF pp. 5–6).
   - Use: conceptual contrast only; not transferred as a theorem to finite local-event worlds.

8. **L. R. Ford Jr., D. R. Fulkerson (1956), “Maximal Flow Through a Network,” *Canadian Journal of Mathematics* 8:399–404, DOI 10.4153/CJM-1956-045-5.**
   - Bibliographic metadata read from Cambridge Core page https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/maximal-flow-through-a-network/5D6E55D3B06C4F7B1043BC1D82D40764 (abstract and pagination; full primary PDF not retrieved).
   - Theorem statement checked in **Michel X. Goemans, “4. Lecture notes on flows and cuts” (MIT 18.433, 2015)**, https://math.mit.edu/~goemans/18433S15/flowscuts.pdf: Theorem 4.3 (max \(s\)-\(t\) flow = min \(s\)-\(t\) cut) p. 5; arc-disjoint/Menger interpretation Theorem 4.4 p. 7.
   - Use: only the conditional rate/concurrency cut bound (T5); explicitly flagged that the primary paper's full text was not read.

9. **Luca Bombelli, Joe Henson, Rafael D. Sorkin (2006), “Discreteness without Symmetry Breaking: A Theorem,” arXiv:gr-qc/0605006v1 (1 May 2006), 7 pp.**
   - URL read: https://arxiv.org/pdf/gr-qc/0605006 (7 pp.).
   - Locators: abstract p. 1 (no equivariant measurable map from sprinklings to directions; no finite-valency graph consistently with Lorentz invariance); Theorem 1 p. 4 (no measurable equivariant map \(D:\Omega\to H\) in dimensions \(n>1\)); corollaries pp. 4–5 (no preferred direction/frame/location; finite set of directions impossible); finite-valency graph conclusion pp. 5–6; scope caveat p. 6 (full Minkowski space only; finite regions may permit preferred directions from boundaries).
   - Use: a boundary on one particular physical lift (Lorentz-invariant discrete finite-valency graph), not evidence for any geometry in this note; no physical claim.

### 8.2 Internal prior evidence used

- `experiments/spontaneous_organization/lean/SpontaneousOrganization.lean`: `first_writer_necessity` line 185, `accumulation_lower_bound` line 202, `repair_lower_bound` line 234 (one-site-write, no-clock finite lower bounds).
- `experiments/spontaneous_organization/lanes/d_geometry/FINDINGS.md` and `sources.md`: exact n=6/8/16/64 structural and matched-budget self-maintenance data; \(Q_4\cong\) torus4x4; scalar log-log slopes not dimension; finite expander reversal; sources ledger for HWL/Surya/Krakauer/Rupe–Crutchfield/Varela/Linial/Yamashita–Kameda/Krebs–Verbitsky/Maslov–Sneppen.
- `notes/spontaneous_organization/theorem_map.tsv`: TM-26 (self-maintenance topology-invariance, largely one-site-write lower bound), TM-27 (diameter is not dimension), TM-36 (Lean finite core), TM-40 (self-necessitation open).
- `manuscript_necessary_fabric.md` §4.2: nonlocal broadcast boundary; §7 scope/no physical lift.

### 8.3 Search leads not used as evidence

- Search-result snippets on vertex-fault tolerance, self-stabilizing overlays, and dynamic graph maintenance were used only to locate terminology; no claim rests on them.
- The Cambridge Core metadata page for Ford–Fulkerson supplied bibliography only; theorem content was read in the Goemans notes, as flagged.

---

## 9. Claims not made / explicit prohibitions

- No claim that any of these graph properties is a physical spacetime property, dimension, curvature, or gravitational effect.
- No claim that “low diameter is necessary,” “small boundary is necessary,” “high connectivity is necessary,” or “transport capacity is necessary” without the exact damage/rate/concurrency hypotheses stated above.
- No claim that the writable-damage nucleus family is the only or canonical model; it is a declared finite calibration world.
- No claim that finite n=8 results scale asymptotically; no novelty/priority claim.
- No claim that the prototype is typical, fair, stochastic, cumulative, or endogenous-link; those remain open and are named in §7.
- No claim that external literature theorems (Menger, Moore, Linial, HWL, Alon et al., Mountford et al.) apply directly to the event semantics without the declared correspondences above.
