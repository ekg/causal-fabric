"""Deterministic sections for the Round-19 lane `round19_foundation`.

Assembles declared conventions, rigorous theorem statements, a machine-readable
foundational ledger, exact bounded partition-lattice/local-compatibility
certificates, solver verification suite, bounded topology/capacity-budget
enumerations, minimal infeasible examples, a finite organization-gap example,
primary-source provenance and check registry.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Tuple

from . import core


def _check(checks: List[dict], name: str, ok: bool, detail: str) -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# Primary-source provenance (fetched during this lane; exact URLs/IDs)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "WALSH2012",
        "authors": "J. M. Walsh",
        "title": "Network Coding on Directed Acyclic Graphs (lecture notes derived from R. W. Yeung, Information Theory and Network Coding, Springer 2008, Ch. 21)",
        "venue": "Drexel University, Multiterminal Information Theory, Spring 2012",
        "url": "https://faculty.coe.drexel.edu/jwalsh/eces690/netCodDag.pdf",
        "response_id": "my1iz8x3mwj7e3",
        "used": (
            "Primary model correspondence: Section 3, equations (1)-(3), pages 1-2: "
            "DAG G=(V,E), source variables, edge alphabets {0,...,eta_e}, "
            "internal-node encoding functions k_e: prod_{d in In(e)} alphabet -> "
            "edge alphabet (their wording for incoming edges at a node), source "
            "encodings X_s -> edge alphabet, sink decoders prod In(t) -> demanded "
            "sources, with acyclicity guaranteeing a topological evaluation order. "
            "Used only as the network-code model counterpart; we prove all "
            "partition-lattice statements self-containedly."
        ),
        "caveat": (
            "Lecture notes derived from Yeung's textbook chapter; not a peer-reviewed "
            "paper. Their In(i)/In(e) notation has a typo relative to the intended "
            "incidence; we use the intended model of Walsh Section 3."
        ),
    },
    {
        "key": "HKM2005",
        "authors": "N. J. A. Harvey, D. R. Karger, K. Murota",
        "title": "Deterministic Network Coding by Matrix Completion",
        "venue": "Proceedings of SODA 2005 (preprint PDF, University of British Columbia)",
        "url": "https://www.cs.ubc.ca/~nickhar/papers/DeterministicNetworkCoding/DeterministicNetworkCoding.pdf",
        "response_id": "my1iz96w9zjer4",
        "used": (
            "Primary model/provenance: Section 2.1 'Preliminaries' defines a network "
            "information flow problem on a directed acyclic graph G=(V,E) with "
            "sources S, sinks T; 'The edges leaving a node may transmit any function "
            "of the messages available at that node or on the edges inbound to that "
            "node.' Source, internal-node and sink equations are displayed on page 3 "
            "(Source s: y(e):=...; Internal node v: y(e):=...; Sink t: Z(t,i):=...). "
            "Theorem 2.1 (Koetter and Medard) characterizes multicast solvability by "
            "non-zero determinant of transfer matrices M_t. Used as prior-art "
            "provenance that unrestricted deterministic local edge functions on a "
            "DAG are the standard network-code model; our partition formulation is "
            "a different (zero-error finite-X) lens, not claimed to be in HKM."
        ),
        "caveat": (
            "Conference paper/preprint; the cited model statements are verified from "
            "the fetched PDF. Our lane makes no linear-code or multicast capacity claim."
        ),
    },
    {
        "key": "TORONTO2022",
        "authors": "T. Pitassi (lecture notes, University of Toronto)",
        "title": "Introduction to Communication Complexity, Lecture 2: Deterministic Communication and Combinatorial Rectangles",
        "venue": "CS 860 / Communication Complexity and Applications, Spring 2022",
        "url": "https://www.cs.toronto.edu/~toni/Courses/CommComplexity2022/Lectures/deterministic-cc.pdf",
        "response_id": "my1iz5oteyn127",
        "used": (
            "Background prior art for deterministic protocols, rectangles and "
            "partition numbers: Section 1, Proposition 1 (each protocol leaf set is "
            "a rectangle), Definition 2 (f-monochromatic), Fact 2 (a protocol induces "
            "a partition into f-monochromatic rectangles), Fact 3 (rectangle "
            "partition number lower-bounds deterministic cost by log2), Lemma 5 "
            "(converse simulation with quadratic blowup). Cited only as context for "
            "the two-message/simultaneous distinction; our model is zero-error "
            "deterministic with a single global input X and unrestricted local maps, "
            "not the interactive two-party bit model."
        ),
        "caveat": (
            "Course lecture notes; statements verified verbatim from fetched content "
            "(Fact 2, Fact 3, Lemma 5). No communication-complexity theorem is "
            "imported into our claims."
        ),
    },
    {
        "key": "LATTICE_SEARCH",
        "authors": "(prior-art search only)",
        "title": "Partition lattice / equivalence relation lattice terminology search",
        "venue": "Web search (not a primary theorem source)",
        "url": "https://liris.cnrs.fr/Documents/Liris-6427.pdf",
        "response_id": "my1izjbw93acbr",
        "used": (
            "Terminology check only: meet of equivalence relations is intersection "
            "and join is transitive closure of the union, i.e. the partition lattice "
            "Pi(X). All lattice facts used in this lane are proved or exhaustively "
            "checked self-containedly."
        ),
        "caveat": (
            "Search snippet only; no theorem from this source is cited or relied on."
        ),
    },
]


# ---------------------------------------------------------------------------
# Conventions / declared model
# ---------------------------------------------------------------------------


def build_conventions() -> Dict[str, Any]:
    return {
        "model_axioms": {
            "M1_finite_behavior": (
                "A behavior is a finite-set map F: X -> Y (or a tuple F_j: X -> Y_j) "
                "with finite nonempty X,Y; no probability, topology, quantum or "
                "physics structure. Only ker(F) matters for decodability; behaviors "
                "are normalized to the canonical quotient map X -> X/ker(F) with "
                "classes labelled 0..k-1 by first occurrence in X."
            ),
            "M2_spacetime_network": (
                "A finite deterministic spacetime network is a finite DAG of "
                "internal vertices with declared boundary input legs I_j: X -> X_j "
                "(normalized to canonical quotient maps of ker(I_j)), declared "
                "source edges (no incoming edge; available input subset S(e)), "
                "internal edges, declared fanout consumers, and boundary output "
                "legs with behaviors F_j. Each edge carries a finite alphabet A_e "
                "and deterministic message map m_e: X -> A_e."
            ),
            "M3_edge_partitions_normalized_alphabets": (
                "Every edge message is identified with pi_e = ker(m_e), an "
                "equivalence relation / set partition of X. Alphabets are "
                "normalized: A_e := image(m_e) = X/ker(m_e) with canonical class "
                "labels; |A_e| = |image(m_e)| = number of classes. The integer "
                "capacity cost is |A_e| classes; the exact bit ceiling is "
                "ceil(log2 |A_e|) = (|A_e|-1).bit_length() (0 for constant maps)."
            ),
            "M4_boundary_inputs_and_sources": (
                "A source edge e from a boundary-input vertex with available input "
                "legs S(e) must have m_e computable from (I_j)_{j in S(e)}; "
                "equivalently B_e := intersection_{j in S(e)} ker(I_j) is a subset "
                "of ker(m_e) (B_e refines pi_e). For S(e) empty the intersection "
                "is by convention the universal relation X x X, so only a constant "
                "source message is allowed."
            ),
            "M5_internal_vertices": (
                "At an internal vertex v with incoming edges In(v) and outgoing "
                "edges Out(v), unrestricted deterministic local operations mean: "
                "for every e in Out(v) there exists g_{v,e}: prod_{i in In(v)} "
                "A_i -> A_e with m_e(x) = g_{v,e}((m_i(x))_i) for all x in X. "
                "Distinct outgoing edges may carry distinct messages computed from "
                "the joint incoming tuple. In(v) is nonempty at internal vertices."
            ),
            "M6_fanout_and_copies": (
                "Fanout is free copying of an edge message: a single edge id may be "
                "consumed by any number of vertices/outputs, all reading the same "
                "normalized map m_e, at no extra communication charge. An optional "
                "copy edge with copy_of declares a forced equal-message copy "
                "(m_copy = m_root up to the canonical normalized labels) charged "
                "zero extra communication; all copies of a root share one relation "
                "variable and the minimum of their declared caps."
            ),
            "M7_output_boundary": (
                "At output boundary j with incoming edges In(j), the behavior must "
                "be decodable: F_j = d_j((m_i)_{i in In(j)}) for a deterministic "
                "d_j, equivalently intersection_{i in In(j)} ker(m_i) is a subset "
                "of ker(F_j). Output decoders and boundary input maps are not "
                "separately charged (boundary resources are declared absent)."
            ),
            "M8_capacities": (
                "Each edge e has declared cap_e in positive integers or null "
                "(null interpreted as |X|, no effective restriction); normalized "
                "realizations must satisfy |image(m_e)| = |X/ker(m_e)| <= cap_e. "
                "The effective cap of a copy group is min(n, min member caps)."
            ),
            "M9_topology_and_locality": (
                "Topology is declared by the DAG incidence (edges, sources, "
                "vertices with in/out lists, outputs with in lists, free fanout "
                "consumer multiplicities, copy edges). No geometric metric is "
                "declared in this base lane; the declared locality proxy is the "
                "maximum vertex in-degree (declared_geometry = 'none'). Geometries "
                "or interaction-range constraints are outside this lane."
            ),
            "M10_resource_signature": (
                "For fixed topology/resources the signature records topology "
                "counts (vertices, total/source/internal/copy edges, edge groups, "
                "depth = longest path in internal vertices from sources to an "
                "output, max vertex in-degree), boundary input alphabet sizes, "
                "declared caps, and for a realization the exact integer cost "
                "coordinates: total_classes_root_edges, "
                "total_communication_bit_ceiling, max_edge_classes, "
                "total_classes_all_edges, plus root/total edge counts."
            ),
            "M11_cost_coordinates": (
                "Primary scalar cost C(R) = total_classes_root_edges = sum over "
                "distinct root (non-copy) edge groups of |X/R_e|; secondary exact "
                "coordinates are total_communication_bit_ceiling = sum over root "
                "groups of ceil(log2 |X/R_e|), max_edge_classes, and "
                "total_classes_all_edges (counts copy multiplicities too). All are "
                "nonnegative integers; no floats."
            ),
            "M12_global_realization": (
                "For fixed G, boundary inputs/outputs, fanout and capacities, a "
                "realization is an assignment of finite alphabets and maps m_e "
                "satisfying source, vertex, fanout/copy, output and capacity "
                "constraints. Global realizability requires one single edge-message "
                "assignment satisfying all local constraints simultaneously; local "
                "compatibility at each vertex alone is not sufficient."
            ),
        },
        "fields": {
            "exact_arithmetic": (
                "Python int and exact finite set-partition tables; no floats, no "
                "numpy/scipy, no RNG, no clock, no third-party or sibling-lane imports"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
            "no_third_party_import": True,
        },
        "definitions": {
            "ker": "ker(m) = {(x,x') in X x X : m(x)=m(x')} (an equivalence relation).",
            "refines": "Partition a refines b (written a <= b) iff ker(a) subseteq ker(b).",
            "meet": "Meet of partitions = intersection of equivalence relations; identity is the universal one-block partition.",
            "join": "Join of partitions = transitive closure of the union of equivalence relations; identity is the discrete partition.",
            "normalized_alphabet": "A_e = image(m_e) = X/ker(m_e), classes labelled canonically by first occurrence; m_e is the canonical quotient map.",
            "local_compatibility": "At a vertex or output, outgoing/decoded map is computable from incoming maps by a deterministic function of the joint incoming tuple.",
            "realization": "A single assignment of relations R_e on all edges satisfying source, vertex, fanout/copy, output and capacity constraints; canonical messages are the quotient maps.",
            "partial_extension": "Given fixed relations on a subset of edges, a full realization agreeing with them on that subset.",
            "cost_C_classes": "C(R) = sum over distinct root (non-copy) edge groups of |X/R_e| (integer classes); bit ceiling and max classes are secondary coordinates.",
            "organization_gap": "Delta = C_realizable - C_local_bounds for a declared cost, topology, capacities, alphabets and a declared valid local relaxation/lower bound.",
        },
        "caps": {
            "exact_X_sizes_enumerated": [2, 3, 4],
            "bell_numbers": {"2": 2, "3": 5, "4": 15},
            "solver_max_n": core.MAX_SOLVER_N,
            "solver_max_groups": core.MAX_SOLVER_GROUPS,
            "max_table_entries": core.MAX_TABLE_ENTRIES,
            "capacity_budgets": {
                "n3": [1, 2, 3],
                "n4": [1, 2, 3, 4],
                "two_index_n3_source_caps": [1, 2, 3],
                "two_index_n3_output_cap": 3,
                "diamond_n3_uniform_caps": [1, 2, 3],
                "diamond_n4_uniform_caps_for_full_behavior_scan": [1, 2],
            },
            "note": (
                "All finite enumerations certify only the declared finite caps "
                "(|X|<=4, declared templates and cap lists). The local compatibility "
                "and global realization characterizations R19FND-02/03/04/05 are "
                "analytic theorems for all finite X and finite DAGs."
            ),
        },
        "web_search_startup_response_ids": ["my1iywai2lipyw", "my1izjbw93acbr"],
        "source_fetch_response_ids": [
            "my1iz5oteyn127", "my1iz8x3mwj7e3", "my1iz96w9zjer4"
        ],
        "sources": SOURCES,
    }


# ---------------------------------------------------------------------------
# Theorem records (rigorous statements and proofs)
# ---------------------------------------------------------------------------


def build_theorems() -> Dict[str, Any]:
    th: Dict[str, Any] = {}
    th["R19FND-01"] = {
        "title": "Declared finite deterministic spacetime-network model and exact cost coordinates",
        "kind": "definition",
        "status": "proved",
        "statement": (
            "The base model consists of finite X (|X| = n), finite DAG networks "
            "with declared boundary input legs I_j: X -> X_j, source availability "
            "sets S(e), vertices with In(v)/Out(v), free fanout and optional copy "
            "edges, output behaviors F_j: X -> Y_j, edge alphabets A_e and "
            "deterministic message maps m_e: X -> A_e with declared caps cap_e. "
            "Alphabets are normalized to A_e = image(m_e) = X/ker(m_e); behaviors "
            "are normalized to their kernel quotient; capacities are class-count "
            "caps; bit cost is the exact integer ceil(log2 |A_e|)."
        ),
        "hypotheses": "Finite nonempty X, finite DAG, deterministic maps only.",
        "proof": (
            "Declaration. Consistency: every finite map induces a unique kernel "
            "partition of X, and conversely every set partition is realized by its "
            "canonical quotient map, so messages and partition assignments are in "
            "canonical bijection after alphabet normalization. No probability, "
            "geometry, quantum or physics structure is assumed."
        ),
        "evidence": "conventions.model_axioms M1-M12; conventions.definitions; core.py compile_network/network_signature",
    }
    th["R19FND-02"] = {
        "title": "Local compatibility theorem (necessary and sufficient quotient condition)",
        "kind": "theorem",
        "status": "proved",
        "statement": (
            "Let X be a finite nonempty set, S a finite indexing set (possibly "
            "empty), m_i: X -> A_i for i in S and m_e: X -> A_e arbitrary finite "
            "maps. There exists a deterministic function g: prod_{i in S} A_i -> "
            "A_e with m_e(x) = g((m_i(x))_{i in S}) for all x in X iff "
            "intersection_{i in S} ker(m_i) subseteq ker(m_e). With the empty-family "
            "convention intersection = X x X, this says m_e is constant when S is "
            "empty. The condition can be checked on the meet partition in the "
            "partition lattice Pi(X); the inclusion direction is that ker(m_e) must "
            "be coarser than (contain) the meet of the incoming kernels. "
            "Normalized alphabets may be restricted to A_i = image(m_i), A_e = "
            "image(m_e); the truth table g on the reachable product is well defined "
            "and unique, and extends arbitrarily on unreachable tuples."
        ),
        "hypotheses": "Unrestricted deterministic local operations; finite X and finite alphabets; no capacity is involved.",
        "proof": (
            "(=>) Suppose g exists and (x,x') lies in every ker(m_i), i in S. Then "
            "(m_i(x))_{i in S} = (m_i(x'))_{i in S}, hence m_e(x) = g(tuple) = "
            "m_e(x'), so (x,x') in ker(m_e). Thus the intersection is contained in "
            "ker(m_e). "
            "(<=) Let R = intersection_{i in S} ker(m_i) and suppose R subseteq "
            "ker(m_e). Define the set P = image of x |-> (m_i(x))_{i in S}. For "
            "y in P choose x_y with tuple y and set g(y) := m_e(x_y). If x, x' have "
            "the same tuple y, then (x,x') in ker(m_i) for every i, so (x,x') in R, "
            "hence m_e(x) = m_e(x'); therefore g(y) is independent of the "
            "representative (well-defined quotient map). For y not in P set g(y) "
            "arbitrarily to any element of A_e (A_e is nonempty since X is nonempty). "
            "Then for every x, g(tuple(x)) = m_e(x). "
            "Empty S: P is the singleton {()} and x,x' always have equal empty "
            "tuple, so R = X x X subseteq ker(m_e) iff m_e is constant, and a "
            "constant g exists iff m_e is constant. "
            "Normalization: replacing A_i by image(m_i) (resp. A_e by image(m_e)) "
            "removes unused values without changing the condition or the reachable "
            "part of g; first-occurrence class labels give the canonical RGS map."
        ),
        "evidence": "core.local_compatibility_predicted / local_table_exists; finite exhaustive certificates partition_lattice_certificates for |X|=2,3,4",
        "direction_warning": "ker(m_e) is the LARGER (coarser) relation: the condition is intersection of incoming kernels SUBSETEQ ker(m_e), never the reverse.",
    }
    th["R19FND-03"] = {
        "title": "Global fixed-network realization theorem via simultaneous edge relations",
        "kind": "theorem",
        "status": "proved",
        "statement": (
            "Fix finite nonempty X and a finite deterministic DAG spacetime network "
            "N with normalized boundary inputs I_j: X -> X_j, source availability "
            "sets S(e), internal vertices, free fanout/copy structure, output "
            "behaviors F_k: X -> Y_k and declared caps cap_e. Then N realizes "
            "(X,{F_k}) — i.e. there exist edge maps m_e, source functions h_e, "
            "local functions g_{v,e}, output decoders d_k satisfying source, vertex, "
            "fanout/copy, output and capacity constraints — iff there exists a "
            "single assignment of equivalence relations / partitions R_e on X "
            "(e in E) satisfying simultaneously: "
            "(S) for every source edge e: B_e := intersection_{j in S(e)} ker(I_j) "
            "subseteq R_e (empty S gives B_e = X x X); "
            "(V) for every internal vertex v and e in Out(v): "
            "intersection_{i in In(v)} R_i subseteq R_e; "
            "(F) fanout/copy: each edge e has one relation R_e shared by all its "
            "consumers, and every copy edge e' with copy_of e satisfies R_{e'}=R_e; "
            "(O) for every output k: intersection_{i in In(k)} R_i subseteq ker(F_k); "
            "(C) for every edge e: |X/R_e| <= cap_e. "
            "Moreover the passage is canonical: a realization gives R_e = ker(m_e); "
            "a relation assignment gives normalized alphabets A_e = X/R_e, "
            "canonical quotient maps m_e(x) = class of x in R_e, and well-defined "
            "truth tables h_e, g_{v,e}, d_k by R19FND-02."
        ),
        "hypotheses": "Unrestricted deterministic local operations; finite DAG with single global input X; declared source/fanout/output/capacity semantics.",
        "proof": (
            "(Realization => relations) Set R_e := ker(m_e). Source: if x,x' agree "
            "on all available boundary inputs, then (x,x') in B_e; because m_e is a "
            "function of those boundary inputs, m_e(x)=m_e(x'), so B_e subseteq R_e. "
            "Vertex: if (x,x') lies in every R_i, i in In(v), the incoming tuples "
            "agree, so m_e(x)=g_{v,e}(tuple)=m_e(x'), hence R_i intersection "
            "subseteq R_e. Fanout: consumers of e read the same m_e; copies have "
            "m_{e'}=m_e so equal kernels. Output: if x,x' agree on all incoming "
            "messages, d_k gives F_k(x)=F_k(x'), so intersection subseteq ker(F_k). "
            "Capacity: |X/R_e| = |image(m_e)| <= cap_e. "
            "(Relations => realization) Conversely suppose (S),(V),(F),(O),(C) hold. "
            "Normalize A_e := X/R_e and m_e := the canonical quotient map; then "
            "|A_e| = |X/R_e| <= cap_e. Source function h_e exists by R19FND-02 "
            "applied to the incoming boundary maps (I_j)_{j in S(e)} and m_e, since "
            "the intersection of their kernels is B_e subseteq R_e = ker(m_e). "
            "Vertex function g_{v,e} exists by R19FND-02 since intersection of "
            "incoming kernels R_i subseteq R_e. Output decoder d_k exists by "
            "R19FND-02 since intersection of incoming kernels subseteq ker(F_k). "
            "Fanout is free copying of the single map m_e; copy edges carry the "
            "same canonical map as their root relation. Thus one assignment yields "
            "a full realization; the construction depends only on R. In particular "
            "global realizability is a simultaneous constraint satisfaction problem "
            "on the finite product Pi(X)^E, not a per-vertex property."
        ),
        "evidence": "conventions.model_axioms M1-M12; core.compile_network/solve_network; finite verification suite and enumerations",
    }
    th["R19FND-04"] = {
        "title": "Capacity-free global characterization and partial-extension theorem (forced closure)",
        "kind": "theorem",
        "status": "proved",
        "statement": (
            "(a) With no capacity restrictions (cap_e >= |X| for all e), define the "
            "forced/least assignment R^min by topological forward propagation: for "
            "a source group R^min_g = B_g; for an internal vertex group "
            "R^min_e = intersection_{i in In(v)} R^min_i; copies share the root "
            "relation. Then every realization R (capacity-free) satisfies "
            "R^min_e subseteq R_e (R^min is the unique finest capacity-free "
            "realization), and N realizes the outputs iff for every output k, "
            "intersection_{i in In(k)} R^min_i subseteq ker(F_k). If this holds, "
            "R^min itself is a realization; the set of capacity-free realizations "
            "is closed under intersection and has R^min as least element. "
            "(b) More generally, given fixed relations P on a subset E_P of edges, "
            "P extends to a capacity-free realization iff: (i) fixed relations on "
            "copies of one root agree, (ii) in the forced closure where each fixed "
            "group is held exactly at P_g and satisfies its lower bound, every "
            "fixed group contains its propagated source/vertex lower bound, and "
            "(iii) all output decoding conditions hold for the closed assignment. "
            "The forced closure is the least capacity-free realization agreeing "
            "with P."
        ),
        "hypotheses": "No capacity caps; unrestricted deterministic local operations; finite DAG; partial assignment P of equivalence relations on declared edges.",
        "proof": (
            "(a) Induction in topological order. Source: any realization has "
            "B_g subseteq R_g (S). Vertex: if R^min_i subseteq R_i for all "
            "predecessors then intersection R^min_i subseteq intersection R_i "
            "subseteq R_e (V), so R^min_e subseteq R_e. Copies are shared. Hence "
            "R^min_e subseteq R_e for every realization R. Output (O) for R^min is "
            "therefore necessary: for any realization R, intersection R_i contains "
            "intersection R^min_i and must be contained in ker(F_k); if "
            "intersection R^min_i is not contained in ker(F_k), neither is the "
            "larger intersection. Conversely if all outputs hold for R^min, then "
            "R^min satisfies (S),(V),(F),(O),(C) with C trivial, so by R19FND-03 it "
            "is a realization. Closure under intersection: if R and R' satisfy "
            "(S),(V),(F),(O) with no caps, define S_e := R_e intersection R'_e; "
            "source B_e subseteq S_e; vertex intersection S_i = "
            "(intersection R_i) intersection (intersection R'_i) subseteq "
            "R_e intersection R'_e = S_e; outputs intersection S_i subseteq "
            "ker(F_k); copies agree. Since Pi(X)^E is finite, intersection of all "
            "realizations is feasible and is the least element R^min. "
            "(b) Define R^P by forward induction: for non-fixed groups use B_g or "
            "intersection of predecessor R^P; for fixed groups set R^P_g = P_g and "
            "require the propagated lower bound to be contained in P_g (otherwise "
            "no realization agreeing with P can exist, by the same induction as "
            "(a): every realization matching P contains every lower bound). Copies "
            "of one root must have one common fixed value. Any realization "
            "matching P dominates R^P on non-fixed groups by induction and equals "
            "P on fixed groups, so the output conditions on R^P are necessary. "
            "Conversely if the consistency, lower-bound and output checks pass, "
            "R^P satisfies (S),(V),(F),(O) and agrees with P, hence is a "
            "capacity-free realization by R19FND-03. Uniqueness/leastness follows "
            "from domination."
        ),
        "evidence": "core.forced_closure; tests compare forced_closure with exhaustive solver decision on capacity-free instances",
    }
    th["R19FND-05"] = {
        "title": "Capacity monotonicity, minimum-cost existence and finite lattice-CSP reduction of partial extension",
        "kind": "theorem",
        "status": "proved",
        "statement": (
            "(a) Capacity monotonicity: if N has a realization under caps cap_e, "
            "then it has a realization under any caps cap'_e >= cap_e, with the "
            "same message assignment and the same scalar cost C(R) (coarsening is "
            "never forced by larger caps). "
            "(b) If a realization exists, the minimum of the integer cost C(R) = "
            "sum over root edge groups of |X/R_e| is attained and is a positive "
            "integer; every realizable network has finitely many relation "
            "assignments in prod_e Pi(X). "
            "(c) Capacitated partial extension: a partial relation assignment P on "
            "E_P extends to a realization satisfying caps cap_e iff the finite "
            "set { R in prod_e Pi(X) : R agrees with P on E_P, |X/R_e| <= cap_e, "
            "and (S),(V),(F),(O) hold } is nonempty. In particular, partial "
            "extension with capacities is exactly the same finite lattice CSP as "
            "global realizability with the domains of fixed edge groups restricted "
            "to the singleton {P_g}; the cap-free case is decided by the forced "
            "closure of R19FND-04."
        ),
        "hypotheses": "Finite X and finite DAG; deterministic local operations; integer class-count caps and costs.",
        "proof": (
            "(a) The constraints (S),(V),(F),(O) on relations do not depend on "
            "caps, and (C) is monotone: |X/R_e| <= cap_e implies <= cap'_e for "
            "cap'_e >= cap_e. "
            "(b) prod_e Pi(X) is a finite nonempty set (Pi(X) has Bell(|X|) "
            "elements); feasible assignments form a subset, so if nonempty the "
            "integer function C attains a minimum (finite well-ordering), and the "
            "minimum is >= 1 per root edge group. "
            "(c) By R19FND-03 a realization with caps exists iff a relation "
            "assignment R in prod_e Pi(X) satisfies (S),(V),(F),(O) and (C). "
            "Fixing P on E_P restricts the finite product of domains to singleton "
            "domains for the fixed edge groups (with consistency on copies); the "
            "solvability statement is then exactly nonemptiness of the displayed "
            "finite set. When all caps are at least |X|, condition (C) is vacuous "
            "and nonemptiness is equivalent to the forced-closure conditions of "
            "R19FND-04(b). Note: with capacities, the feasible set need not be "
            "closed under intersection (intersection can strictly increase the "
            "number of classes and violate a cap), so no lattice least-element "
            "claim is made under caps; exhaustive search is used instead."
        ),
        "evidence": "core.solve_network fixed_relations; finite enumeration counts; tests for cap monotonicity and intersection counterexample",
    }
    th["R19FND-06"] = {
        "title": "Exact small-instance solver: soundness, completeness and certificate checking",
        "kind": "theorem",
        "status": "proved",
        "statement": (
            "For declared caps |X| <= 4 and at most 6 edge groups, solve_network "
            "performs exact backtracking over D_g = {R in Pi(X) : |X/R| <= cap_g} "
            "(restricted by B_g subseteq R for source groups, and singleton P_g "
            "for fixed groups in partial extension) in a deterministic topological "
            "order of edge groups. It returns a least-cost relation assignment "
            "(lexicographic tie-break on the assignment tuple), the exact number "
            "of feasible assignments, and a realization certificate (normalized "
            "edge maps, source tables, vertex local truth tables, output decoders). "
            "Soundness: every feasible assignment maps to a certificate satisfying "
            "all constraints, verified by exhaustive evaluation over all x in X and "
            "all reachable local tuples; verify_realization checks edge-map "
            "canonicality, capacities, copy equality, source/vertex/output table "
            "values and normalized behavior values for every x in X. Completeness: "
            "if solve_network reports infeasible, every assignment in the product "
            "of declared source/capacity domains was examined (or its subtree "
            "pruned by a violated vertex/output constraint that is itself exact), "
            "so no realization exists within the declared caps; if it reports "
            "minimum cost, all feasible assignments were enumerated and compared."
        ),
        "hypotheses": "Declared caps |X| <= 4, edge groups <= 6, caps finite positive integers; exact integer arithmetic only.",
        "proof": (
            "Invariant: at search level i the prefix assignment lies in the "
            "declared domains and satisfies every vertex constraint whose produced "
            "group is assigned and every output constraint whose last incoming "
            "group is assigned. Domain membership is necessary for any realization "
            "by (S) and (C); vertex and output checks test exactly (V) and (O) "
            "using the partition tables. At a complete leaf all groups are "
            "assigned and all outputs have been checked at their last position; "
            "hence the assignment satisfies (S),(V),(F),(O),(C), and conversely "
            "every realization in the domains survives every check, so it reaches "
            "a complete leaf and is counted. Therefore solution_count is exact, "
            "best_key minimizes C over all feasible assignments, and an empty leaf "
            "set proves infeasibility by exhaustive case analysis over the finite "
            "domain product. Certificate soundness follows because build_realization "
            "constructs each table from the assigned relations and verify_realization "
            "re-evaluates every constraint for every x in X; a well-definedness "
            "failure would raise an error, and the returned verification record "
            "reports the exact number of checks."
        ),
        "evidence": "core.solve_network / build_realization / verify_realization / brute_force_feasible; solver_verification_suite zero mismatches",
    }
    th["R19FND-07"] = {
        "title": "Bounded exact partition-lattice and local-compatibility certificates (|X| in {2,3,4})",
        "kind": "finite_result",
        "status": "proved",
        "statement": (
            "Exhaustive finite checks on Pi(X) for |X| = 2,3,4 (Bell numbers 2,5,15) "
            "verify: (i) meet = equivalence-relation intersection and join = "
            "transitive closure satisfy the lattice least-upper/greatest-lower "
            "bound universal properties for every triple (counts 8, 125, 3375); "
            "(ii) the single-input local compatibility prediction refines(ker_in, "
            "ker_out) agrees with explicit truth-table construction on every pair "
            "(4, 25, 225 pairs); (iii) the joint two-input prediction "
            "refines(meet(ker_1,ker_2), ker_out) agrees with explicit joint "
            "truth-table construction on every triple (8, 125, 3375 triples); "
            "(iv) the empty-input prediction matches exactly the one constant "
            "partition on each n (1/1, 1/5, 1/15). Zero mismatches. Also the "
            "partition lattice is non-distributive for n=3 and n=4 (an exact "
            "counterexample is recorded), so no distributivity argument is used."
        ),
        "hypotheses": "Finite caps |X| <= 4; exhaustive enumeration of all partitions and pairs/triples; exact integer tables.",
        "proof": (
            "Finite exhaustive enumeration with explicit counts and zero failures; "
            "these are bounded certificates only, while R19FND-02 is proved for "
            "all finite X analytically."
        ),
        "evidence": "partition_lattice_certificates in data/results.json; core.local_table_exists",
    }
    th["R19FND-08"] = {
        "title": "Solver verification suite: certified realizations and exhaustive infeasibility (bounded exact)",
        "kind": "finite_result",
        "status": "independently reproduced",
        "statement": (
            "Across the declared representative instances (n<=4, <=4 groups) the "
            "solver's feasible outputs were independently re-evaluated on all X by "
            "verify_realization with zero failures, and its feasibility/solution "
            "counts were cross-checked against an independent plain product "
            "enumeration brute_force_feasible on a declared set of instances with "
            "zero mismatches. All infeasible cases carry an exhaustive-domain "
            "certificate recording group domains, product bound, complete leaves "
            "and pruned branches."
        ),
        "hypotheses": "Declared small networks and caps; brute-force cross-check on declared subset; no asymptotic claim.",
        "proof": "Finite exhaustive verification counts recorded in data/results.json; zero failures/mismatches.",
        "evidence": "solver_verification_suite and solver_cross_checks in data/results.json",
    }
    th["R19FND-09"] = {
        "title": "Bounded exact enumeration of small behaviors, topologies and capacity budgets",
        "kind": "finite_result",
        "status": "proved",
        "statement": (
            "For n in {3,4} and all normalized target behaviors (partitions of X, "
            "5 and 15), all declared capacity budgets for direct, chain2, "
            "two_source, broadcast, fanout_separate and declared two_index and "
            "diamond families, exact solver enumeration gives the recorded feasible "
            "and infeasible counts. For direct, chain2, broadcast, fanout_separate "
            "and two_source the counts agree with independent closed-form/decoupled "
            "predictions (recorded mismatches 0): direct feasible iff |X/K| <= cap; "
            "chain2 feasible iff |X/K| <= min(c0,c1); broadcast feasible iff "
            "|X/(K1 meet K2)| <= cap; fanout_separate feasible iff |X/K1|<=c1 and "
            "|X/K2|<=c2; two_source feasible iff c3 >= |X/K| and there exist R1,R2 "
            "with class counts <= c1,c2 and (R1 meet R2) refines K. In particular "
            "two source edges with caps (2,2) jointly distinguish 4 elements on "
            "n=4 (six feasible 2x2 grid assignments for the injective kernel), "
            "while each edge alone carries only 2 classes."
        ),
        "hypotheses": "Finite caps n in {3,4}, declared template families and cap lists; normalized behaviors up to output relabeling.",
        "proof": "Exact exhaustive solver enumeration with independent predictor agreement; finite statements only.",
        "evidence": "enumeration in data/results.json; core templates",
    }
    th["R19FND-10"] = {
        "title": "Minimal infeasible / no-realization examples with exact certificates",
        "kind": "finite_result",
        "status": "proved",
        "statement": (
            "Recorded minimal infeasible examples: (1) n=2, direct edge cap=1, "
            "injective behavior (3? no: n=2) — infeasible; n=2 minimal because "
            "any nonconstant behavior on 2 points needs 2 classes and 1-class "
            "messages cannot decode it; (2) n=3, single source edge fanning out to "
            "two outputs with distinct 2-class behaviors K1,K2 (so K1 meet K2 = "
            "discrete, 3 classes): each output individually decodable with 2 "
            "classes but the shared edge with cap=2 is infeasible (minimum cap 3); "
            "n=3 is minimal since on 2 points two 2-class kernels coincide; "
            "(3) n=3, two-index network with boundary kernels B1,B2 whose meet is "
            "discrete and injective output: feasible with source caps (2,2,3), "
            "infeasible when one source cap is lowered to 1 (cap-induced "
            "infeasibility while uncapped feasible); (4) n=3, two-index network "
            "with constant boundary inputs and injective output: infeasible under "
            "unlimited caps (cap-free obstruction certified by forced closure, "
            "output meet universal does not refine discrete); (5) n=4, two_source "
            "injective with caps (1,1,4) infeasible vs (2,2,4) feasible. All are "
            "verified by solver exhaustion and plain brute-force enumeration."
        ),
        "hypotheses": "Finite caps and declared small networks; minimality claims are relative to the declared n/template/cap coordinates.",
        "proof": "Solver infeasibility certificates + brute-force agreement + forced-closure checks recorded in data/results.json.",
        "evidence": "minimal_infeasible_examples in data/results.json",
    }
    th["R19FND-11"] = {
        "title": "Finite exact organization-gap example for a declared broadcast cost and local relaxation",
        "kind": "finite_result",
        "status": "proved",
        "statement": (
            "Declared instance: X={0,1,2}, single source edge e0 out of boundary "
            "input id_X, cap_e0=3, fanout to two outputs with behaviors F1 "
            "(kernel K1: {0}|{1,2}, 2 classes) and F2 (kernel K2: {0,1}|{2}, 2 "
            "classes). Cost C(R) = |X/R_{e0}| (class count of the single edge). "
            "Global minimum C_realizable = 3 (R must satisfy R subseteq K1 "
            "intersection K2 = discrete, hence |R| >= 3, attained by R=discrete). "
            "Declared local relaxation/lower bound: decouple the two outputs; for "
            "each output j allow its own partition Q_j subseteq K_j with class "
            "cost |Q_j| and take C_local_bounds = max_j min_{Q_j subseteq K_j} "
            "|Q_j| = max(2,2) = 2. Every global realization R is feasible for the "
            "relaxed object (set Q_1=Q_2=R) and |R| >= |K_j| for each j, so this "
            "is a valid lower bound. Exact organization gap Delta = 3 - 2 = 1 "
            "class. With cap_e0=2 the instance is globally infeasible while the "
            "local bound is still 2 (recorded as an infeasibility obstruction, "
            "not a numeric gap); separate source edges with caps (2,2) realize "
            "both outputs (fanout_separate feasible), showing the gap is due to "
            "the shared broadcast edge and declared cost, not the behaviors alone."
        ),
        "hypotheses": "Declared finite instance, cost C(R)=|X/R_e0| and declared max-of-local-minima relaxation; no asymptotic claim.",
        "proof": "Exact solver minima and independent formula |K1 meet K2|=3; valid lower bound proof in statement.",
        "evidence": "organization_gap_examples in data/results.json",
    }
    th["R19FND-12"] = {
        "title": "Honest scope, negative findings and open questions",
        "kind": "scope",
        "status": "proved",
        "statement": (
            "Negative/scoping findings: (N1) Without capacity caps and with "
            "unrestricted deterministic local operations, global realizability is "
            "exactly the boundary-to-output meet propagation R^min of R19FND-04; "
            "added topology (redundant paths, recomputation, free fanout) cannot "
            "create distinctions absent from the boundary meets. (N2) The n=3 "
            "diamond template with injective behavior has minimum total classes 10, "
            "larger than the chain2 minimum 6 for the same behavior (redundancy "
            "costs more, no feasibility gain). (N3) With caps, feasible sets are "
            "not closed under intersection and we provide only finite exhaustive "
            "decisions for declared small caps, not a polynomial or closed-form "
            "characterization. (N4) All enumerations cap |X|<=4 and declared "
            "templates/caps; no all-n, asymptotic, P-vs-NP, quantum, SR, physics, "
            "biological/agency or completed-theory claim is made. (N5) The local "
            "compatibility characterization R19FND-02 is elementary quotient-map "
            "algebra (related to standard partition-lattice/communication-complexity "
            "models); novelty beyond the self-contained derivation is not claimed "
            "and independent novelty/audit review is pending. (N6) The model uses "
            "one global finite input X; independent-variable distributed function "
            "computation (inputs as product domains with local observations) and "
            "geometric locality constraints are not covered by the proved theorems."
        ),
        "hypotheses": "Declared model, finite caps and exact arithmetic.",
        "proof": "Declared scope; companion results and open questions recorded in foundational_ledger.",
        "evidence": "obstruction_register, foundational_ledger.open_questions, enumeration counts, organization_gap_examples",
    }
    return th


# ---------------------------------------------------------------------------
# Exact partition-lattice and local-compatibility certificates
# ---------------------------------------------------------------------------


def partition_lattice_certificates() -> Dict[str, Any]:
    rows = []
    for n in (2, 3, 4):
        tables = core.partition_tables(n)
        parts = tables["partitions"]
        B = len(parts)
        ref = tables["refines"]
        me = tables["meet"]
        jo = tables["join"]

        # Lattice universal-property checks on all triples.
        triple_checks = 0
        lattice_failures = 0
        for a in range(B):
            for b in range(B):
                m = me[a][b]
                j = jo[a][b]
                for c in range(B):
                    triple_checks += 1
                    ok = True
                    ok = ok and ref[m][a] and ref[m][b]
                    if ref[c][a] and ref[c][b]:
                        ok = ok and ref[c][m]
                    ok = ok and ref[a][j] and ref[b][j]
                    if ref[a][c] and ref[b][c]:
                        ok = ok and ref[j][c]
                    if not ok:
                        lattice_failures += 1

        # Non-distributivity counterexample (first lexicographic triple).
        dist_counterexample = None
        for a in range(B):
            for b in range(B):
                for c in range(B):
                    lhs = me[a][jo[b][c]]
                    rhs = jo[me[a][b]][me[a][c]]
                    if lhs != rhs:
                        dist_counterexample = {
                            "a": list(parts[a]),
                            "b": list(parts[b]),
                            "c": list(parts[c]),
                            "a_meet_b_join_c": list(parts[lhs]),
                            "a_meet_b_join_a_meet_c": list(parts[rhs]),
                        }
                        break
                if dist_counterexample:
                    break
            if dist_counterexample:
                break

        # Single-input local compatibility: every pair.
        single_total = 0
        single_pred = 0
        single_actual = 0
        single_mismatches = 0
        for a in range(B):
            pa = parts[a]
            for b in range(B):
                pb = parts[b]
                single_total += 1
                pred = ref[a][b]
                act = core.local_table_exists([pa], pb)
                single_pred += 1 if pred else 0
                single_actual += 1 if act else 0
                if pred != act:
                    single_mismatches += 1

        # Joint two-input local compatibility: every triple.
        joint_total = 0
        joint_pred = 0
        joint_actual = 0
        joint_mismatches = 0
        for a in range(B):
            pa = parts[a]
            for b in range(B):
                pb = parts[b]
                mab = me[a][b]
                for c in range(B):
                    pc = parts[c]
                    joint_total += 1
                    pred = ref[mab][c]
                    act = core.local_table_exists([pa, pb], pc)
                    joint_pred += 1 if pred else 0
                    joint_actual += 1 if act else 0
                    if pred != act:
                        joint_mismatches += 1

        # Empty-input local compatibility: only the universal (constant) partition.
        empty_total = B
        empty_pred = sum(1 for c in range(B) if ref[tables["universal"]][c])
        empty_actual = sum(1 for c in range(B)
                           if core.local_table_exists([], parts[c]))

        rows.append({
            "n": n,
            "bell_number": B,
            "lattice_triple_checks": triple_checks,
            "lattice_failures": lattice_failures,
            "distributivity_counterexample": dist_counterexample,
            "single_input": {
                "pairs_total": single_total,
                "predicted_compatible": single_pred,
                "actual_compatible": single_actual,
                "mismatches": single_mismatches,
            },
            "joint_two_input": {
                "triples_total": joint_total,
                "predicted_compatible": joint_pred,
                "actual_compatible": joint_actual,
                "mismatches": joint_mismatches,
            },
            "empty_input": {
                "candidates_total": empty_total,
                "predicted_compatible": empty_pred,
                "actual_compatible": empty_actual,
            },
            "ok": (lattice_failures == 0 and single_mismatches == 0
                   and joint_mismatches == 0 and empty_pred == empty_actual
                   and ((dist_counterexample is not None) == (n >= 3))),
        })
    return {
        "rows": rows,
        "all_ok": all(r["ok"] for r in rows),
        "total_pairs_checked": sum(r["single_input"]["pairs_total"] + r["joint_two_input"]["triples_total"] for r in rows),
    }


# ---------------------------------------------------------------------------
# Solver verification suite and representative instances
# ---------------------------------------------------------------------------


def _summary(result: Dict[str, Any], include_realization: bool = True) -> Dict[str, Any]:
    out = {
        "feasible": result["feasible"],
        "solution_count": result["solution_count"],
        "search": result["search"],
        "min_cost": result["min_cost"],
        "best_relations": result["best_relations"],
        "infeasibility_certificate": result["infeasibility_certificate"],
    }
    if include_realization and result["realization"] is not None:
        out["realization"] = result["realization"]
    return out


def _named_instances() -> List[Tuple[str, Dict[str, Any], str]]:
    I1 = [0, 1, 1]
    I2 = [0, 0, 1]
    cases: List[Tuple[str, Dict[str, Any], str]] = [
        ("direct_n2_injective_cap1_infeasible",
         core.template_direct(2, [0, 1], 1),
         "minimal 1-edge infeasible example: 1 class cannot decode 2-class behavior"),
        ("direct_n3_injective_cap2_infeasible",
         core.template_direct(3, [0, 1, 2], 2),
         "2 classes cannot decode injective 3-class behavior"),
        ("direct_n3_injective_cap3_feasible",
         core.template_direct(3, [0, 1, 2], 3),
         "direct transmission of injective behavior needs 3 classes"),
        ("chain_n3_two_class_c1_1_infeasible",
         core.template_chain2(3, [0, 0, 1], 1, 2),
         "first edge cap 1 forces a constant message with no downstream repair"),
        ("chain_n3_two_class_c_2_2_feasible",
         core.template_chain2(3, [0, 0, 1], 2, 2),
         "chain can relay the 2-class kernel at cost 4 total classes"),
        ("two_source_n4_injective_c_2_2_4_feasible",
         core.template_two_source(4, [0, 1, 2, 3], 2, 2, 4),
         "two 2-class source messages meet to the discrete 4-class partition (6 assignments, min total classes 8)"),
        ("two_source_n4_injective_c_1_1_4_infeasible",
         core.template_two_source(4, [0, 1, 2, 3], 1, 1, 4),
         "two constant messages cannot decode injective 4-class behavior"),
        ("broadcast_n3_cap2_infeasible",
         core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2),
         "shared broadcast edge cap 2 cannot jointly decode two distinct 2-class behaviors (meet needs 3 classes)"),
        ("broadcast_n3_cap3_feasible",
         core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 3),
         "shared edge cap 3 attains global minimum 3 classes"),
        ("fanout_separate_n3_c_2_2_feasible",
         core.template_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2),
         "separate edges of cap 2 each realize their own output (no broadcast bottleneck)"),
        ("two_index_n3_cap1_infeasible",
         core.template_two_index(3, [0, 1, 2], I1, I2, 1, 2, 3),
         "cap-induced infeasibility: lowering one source cap to 1 destroys the joint meet"),
        ("two_index_n3_uncapped_feasible",
         core.template_two_index(3, [0, 1, 2], I1, I2, 2, 2, 3),
         "B1 meet B2 is discrete so uncapped/cap-2 realization decodes injective output"),
        ("two_index_n3_constant_inputs_infeasible",
         core.template_two_index(3, [0, 1, 2], [0, 0, 0], [0, 0, 0], 3, 3, 3),
         "cap-free obstruction: constant boundary inputs have universal meet, cannot decode injective output"),
        ("fanout_copy_n3_cap2_feasible",
         core.template_fanout_copy(3, [0, 1, 1], 2),
         "copy edge is free: root charged 2 classes, total across all edges 4"),
        ("diamond_n3_injective_unrestricted_feasible",
         core.template_diamond(3, [0, 1, 2], [3, 3, 3, 3]),
         "diamond minimises total classes 10 by coarsening intermediates to 2 classes whose meet is discrete"),
    ]
    return cases


def solver_verification_suite() -> Dict[str, Any]:
    cases = _named_instances()
    records: Dict[str, Any] = {}
    feasible_count = 0
    infeasible_count = 0
    cert_verified = 0
    verification_failures = 0
    brute_agreements = 0
    brute_mismatches = 0
    forced_closure_agreements = 0
    forced_closure_mismatches = 0
    for name, net, note in cases:
        res = core.solve_network(net)
        bf = core.brute_force_feasible(net)
        fc = core.forced_closure(net)
        agree_bf = (res["feasible"] == bf["feasible"])
        if res["feasible"]:
            feasible_count += 1
            if res["realization"]["verification"]["passed"]:
                cert_verified += 1
            else:
                verification_failures += 1
        else:
            infeasible_count += 1
        if agree_bf:
            brute_agreements += 1
        else:
            brute_mismatches += 1
        # For capacity-free instances (all caps >= n) the forced closure must agree.
        comp = core.compile_network(net)
        cap_free = all(comp["edges"][eid]["cap"] >= comp["n"] for eid in comp["edges"])
        fc_agree = None
        if cap_free:
            fc_agree = (fc["extendable"] == res["feasible"])
            if fc_agree:
                forced_closure_agreements += 1
            else:
                forced_closure_mismatches += 1
        records[name] = {
            "note": note,
            "cap_free": cap_free,
            "solver": _summary(res),
            "brute_force": bf,
            "brute_force_agrees": agree_bf,
            "forced_closure": fc,
            "forced_closure_agrees": fc_agree,
            "signature": core.network_signature(net, res["realization"]),
        }

    # Declared cross-check set: all n=3 normalized behaviors on several cap
    # budgets and a declared subset of n=4 instances.  Compares solver
    # feasibility AND exact feasible-assignment count with brute force.
    cross_total = 0
    cross_agree = 0
    cross_mismatch_records: List[Dict[str, Any]] = []
    for n in (2, 3):
        parts = core.all_partitions(n)
        for K in parts:
            for c in range(1, n + 1):
                net = core.template_direct(n, list(K), c)
                res = core.solve_network(net)
                bf = core.brute_force_feasible(net)
                cross_total += 1
                if (res["feasible"] == bf["feasible"]
                        and res["solution_count"] == bf["feasible_assignments"]):
                    cross_agree += 1
                else:
                    cross_mismatch_records.append({"kind": "direct", "n": n, "K": list(K), "cap": c})
            for c0, c1 in ((1, 1), (1, 2), (2, 2), (2, 3), (3, 3)):
                if c0 > n or c1 > n:
                    continue
                net = core.template_chain2(n, list(K), c0, c1)
                res = core.solve_network(net)
                bf = core.brute_force_feasible(net)
                cross_total += 1
                if (res["feasible"] == bf["feasible"]
                        and res["solution_count"] == bf["feasible_assignments"]):
                    cross_agree += 1
                else:
                    cross_mismatch_records.append({"kind": "chain2", "n": n, "K": list(K), "caps": [c0, c1]})
    # n=4 declared subset (bounded exact cross-check)
    for K in core.all_partitions(4):
        for caps in ((2, 2, 4), (1, 2, 4), (2, 2, 2)):
            net = core.template_two_source(4, list(K), caps[0], caps[1], caps[2])
            res = core.solve_network(net)
            bf = core.brute_force_feasible(net)
            cross_total += 1
            if (res["feasible"] == bf["feasible"]
                    and res["solution_count"] == bf["feasible_assignments"]):
                cross_agree += 1
            else:
                cross_mismatch_records.append({"kind": "two_source", "n": 4, "K": list(K), "caps": list(caps)})

    return {
        "representative_instances": records,
        "representative_count": len(cases),
        "feasible_instances": feasible_count,
        "infeasible_instances": infeasible_count,
        "certificates_verified": cert_verified,
        "verification_failures": verification_failures,
        "brute_force_agreements": brute_agreements,
        "brute_force_mismatches": brute_mismatches,
        "forced_closure_cap_free_agreements": forced_closure_agreements,
        "forced_closure_cap_free_mismatches": forced_closure_mismatches,
        "solver_cross_check": {
            "instances_total": cross_total,
            "agreements": cross_agree,
            "mismatches": cross_agree != cross_total,
            "mismatch_records": cross_mismatch_records,
        },
        "all_ok": (
            verification_failures == 0 and brute_mismatches == 0
            and forced_closure_mismatches == 0 and cross_agree == cross_total
        ),
    }


# ---------------------------------------------------------------------------
# Bounded enumeration of behaviors / topologies / capacity budgets
# ---------------------------------------------------------------------------


def _normalized_behaviors(n: int) -> List[Tuple[int, ...]]:
    return core.all_partitions(n)


def _two_source_independent(n: int, Kidx: int, c1: int, c2: int, c3: int) -> bool:
    """Independent enumeration check for the two_source template condition."""
    tables = core.partition_tables(n)
    parts = tables["partitions"]
    counts = tables["class_counts"]
    ref = tables["refines"]
    me = tables["meet"]
    if counts[Kidx] > c3:
        return False
    d1 = [i for i in range(len(parts)) if counts[i] <= c1]
    d2 = [i for i in range(len(parts)) if counts[i] <= c2]
    for r1 in d1:
        for r2 in d2:
            if ref[me[r1][r2]][Kidx]:
                return True
    return False


def behavior_enumeration() -> Dict[str, Any]:
    rows = []
    for n in (2, 3, 4):
        parts = core.all_partitions(n)
        total_binary = 2 ** n
        binary_by_kernel: Dict[str, int] = {}
        for bits in product((0, 1), repeat=n):
            rgs = tuple(core.rgs_from_values(list(bits)))
            key = str(list(rgs))
            binary_by_kernel[key] = binary_by_kernel.get(key, 0) + 1
        # Exact formula: each kernel with <=2 blocks has 2 labelings onto {0,1};
        # kernels with >2 blocks have 0 binary maps (explicit zero entries).
        predicted = {}
        for p in parts:
            k = core.class_count(p)
            predicted[str(list(p))] = 2 if k <= 2 else 0
        binary_full = {key: binary_by_kernel.get(key, 0) for key in predicted}
        matches = predicted == binary_full
        rows.append({
            "n": n,
            "binary_functions_total": total_binary,
            "binary_by_kernel": binary_full,
            "binary_predicted_by_kernel": predicted,
            "binary_kernel_count_matches": matches,
            "normalized_partition_behaviors": len(parts),
            "normalized_behaviors_one_per_kernel": True,
        })
    return {
        "rows": rows,
        "all_ok": all(r["binary_kernel_count_matches"] for r in rows),
    }


def topology_capacity_enumerations() -> Dict[str, Any]:
    rows: Dict[str, Any] = {}
    total_solver_calls = 0
    mismatch_records: List[Dict[str, Any]] = []

    for n in (3, 4):
        behaviors = _normalized_behaviors(n)
        caps_vals = list(range(1, n + 1))
        tables = core.partition_tables(n)
        counts = tables["class_counts"]
        me = tables["meet"]
        ref = tables["refines"]

        # --- direct -------------------------------------------------------
        direct_rows = []
        for c in caps_vals:
            total = 0
            feasible = 0
            pred_mismatches = 0
            for K in behaviors:
                Kidx = tables["index"][K]
                net = core.template_direct(n, list(K), c)
                res = core.solve_network(net)
                total_solver_calls += 1
                total += 1
                feasible += 1 if res["feasible"] else 0
                if res["feasible"] != (counts[Kidx] <= c):
                    pred_mismatches += 1
                    mismatch_records.append({"kind": "direct", "n": n, "K": list(K), "cap": c})
            direct_rows.append({"cap": c, "behaviors": total, "feasible": feasible,
                                "infeasible": total - feasible,
                                "predictor_mismatches": pred_mismatches})
        rows[f"direct_n{n}"] = {
            "rows": direct_rows,
            "total_pairs": sum(r["behaviors"] for r in direct_rows),
            "feasible_pairs": sum(r["feasible"] for r in direct_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in direct_rows),
            "predictor": "feasible iff |X/K| <= cap",
            "predictor_mismatches": sum(r["predictor_mismatches"] for r in direct_rows),
        }

        # --- chain2 -------------------------------------------------------
        chain_rows = []
        for c0 in caps_vals:
            for c1 in caps_vals:
                total = 0
                feasible = 0
                pred_mismatches = 0
                for K in behaviors:
                    Kidx = tables["index"][K]
                    net = core.template_chain2(n, list(K), c0, c1)
                    res = core.solve_network(net)
                    total_solver_calls += 1
                    total += 1
                    feasible += 1 if res["feasible"] else 0
                    if res["feasible"] != (counts[Kidx] <= min(c0, c1)):
                        pred_mismatches += 1
                        mismatch_records.append({"kind": "chain2", "n": n, "K": list(K),
                                                 "caps": [c0, c1]})
                chain_rows.append({"caps": [c0, c1], "behaviors": total,
                                   "feasible": feasible, "infeasible": total - feasible,
                                   "predictor_mismatches": pred_mismatches})
        rows[f"chain2_n{n}"] = {
            "rows": chain_rows,
            "total_pairs": sum(r["behaviors"] for r in chain_rows),
            "feasible_pairs": sum(r["feasible"] for r in chain_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in chain_rows),
            "predictor": "feasible iff |X/K| <= min(c0,c1)",
            "predictor_mismatches": sum(r["predictor_mismatches"] for r in chain_rows),
        }

        # --- two_source ---------------------------------------------------
        ts_rows = []
        for c1 in caps_vals:
            for c2 in caps_vals:
                for c3 in caps_vals:
                    total = 0
                    feasible = 0
                    pred_mismatches = 0
                    for K in behaviors:
                        Kidx = tables["index"][K]
                        net = core.template_two_source(n, list(K), c1, c2, c3)
                        res = core.solve_network(net)
                        total_solver_calls += 1
                        pred = _two_source_independent(n, Kidx, c1, c2, c3)
                        total += 1
                        feasible += 1 if res["feasible"] else 0
                        if res["feasible"] != pred:
                            pred_mismatches += 1
                            mismatch_records.append({"kind": "two_source", "n": n,
                                                     "K": list(K), "caps": [c1, c2, c3]})
                    ts_rows.append({"caps": [c1, c2, c3], "behaviors": total,
                                    "feasible": feasible, "infeasible": total - feasible,
                                    "predictor_mismatches": pred_mismatches})
        rows[f"two_source_n{n}"] = {
            "rows": ts_rows,
            "total_pairs": sum(r["behaviors"] for r in ts_rows),
            "feasible_pairs": sum(r["feasible"] for r in ts_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in ts_rows),
            "predictor": "feasible iff c3 >= |X/K| and exists R1,R2 with |Ri|<=ci and (R1 meet R2) refines K",
            "predictor_mismatches": sum(r["predictor_mismatches"] for r in ts_rows),
            "grid_note": (
                "For n=4, K=discrete, caps (2,2,4): six feasible assignments and "
                "min total classes 8; the 2-class partitions are the row and column "
                "partitions of a 2x2 grid."
            ),
        }

        # --- broadcast ----------------------------------------------------
        bc_rows = []
        for c in caps_vals:
            total = 0
            feasible = 0
            pred_mismatches = 0
            for K1 in behaviors:
                for K2 in behaviors:
                    K1i = tables["index"][K1]
                    K2i = tables["index"][K2]
                    net = core.template_broadcast(n, list(K1), list(K2), c)
                    res = core.solve_network(net)
                    total_solver_calls += 1
                    pred = counts[me[K1i][K2i]] <= c
                    total += 1
                    feasible += 1 if res["feasible"] else 0
                    if res["feasible"] != pred:
                        pred_mismatches += 1
                        mismatch_records.append({"kind": "broadcast", "n": n,
                                                 "K1": list(K1), "K2": list(K2), "cap": c})
            bc_rows.append({"cap": c, "behavior_pairs": total, "feasible": feasible,
                            "infeasible": total - feasible,
                            "predictor_mismatches": pred_mismatches})
        rows[f"broadcast_n{n}"] = {
            "rows": bc_rows,
            "total_pairs": sum(r["behavior_pairs"] for r in bc_rows),
            "feasible_pairs": sum(r["feasible"] for r in bc_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in bc_rows),
            "predictor": "feasible iff |X/(K1 meet K2)| <= cap (meet = intersection of kernels)",
            "predictor_mismatches": sum(r["predictor_mismatches"] for r in bc_rows),
        }

        # --- fanout_separate ---------------------------------------------
        fs_rows = []
        for c1 in caps_vals:
            for c2 in caps_vals:
                total = 0
                feasible = 0
                pred_mismatches = 0
                for K1 in behaviors:
                    for K2 in behaviors:
                        K1i = tables["index"][K1]
                        K2i = tables["index"][K2]
                        net = core.template_fanout_separate(n, list(K1), list(K2), c1, c2)
                        res = core.solve_network(net)
                        total_solver_calls += 1
                        pred = counts[K1i] <= c1 and counts[K2i] <= c2
                        total += 1
                        feasible += 1 if res["feasible"] else 0
                        if res["feasible"] != pred:
                            pred_mismatches += 1
                            mismatch_records.append({"kind": "fanout_separate", "n": n,
                                                     "K1": list(K1), "K2": list(K2),
                                                     "caps": [c1, c2]})
                fs_rows.append({"caps": [c1, c2], "behavior_pairs": total,
                                "feasible": feasible, "infeasible": total - feasible,
                                "predictor_mismatches": pred_mismatches})
        rows[f"fanout_separate_n{n}"] = {
            "rows": fs_rows,
            "total_pairs": sum(r["behavior_pairs"] for r in fs_rows),
            "feasible_pairs": sum(r["feasible"] for r in fs_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in fs_rows),
            "predictor": "feasible iff |X/K1|<=c1 and |X/K2|<=c2",
            "predictor_mismatches": sum(r["predictor_mismatches"] for r in fs_rows),
        }

        # --- diamond (declared restricted caps) --------------------------
        diamond_rows = []
        dcaps = caps_vals if n == 3 else [1, 2]
        for c in dcaps:
            total = 0
            feasible = 0
            for K in behaviors:
                net = core.template_diamond(n, list(K), [c, c, c, c])
                res = core.solve_network(net)
                total_solver_calls += 1
                total += 1
                feasible += 1 if res["feasible"] else 0
            diamond_rows.append({"uniform_caps": [c, c, c, c], "behaviors": total,
                                 "feasible": feasible, "infeasible": total - feasible})
        rows[f"diamond_n{n}"] = {
            "rows": diamond_rows,
            "total_pairs": sum(r["behaviors"] for r in diamond_rows),
            "feasible_pairs": sum(r["feasible"] for r in diamond_rows),
            "infeasible_pairs": sum(r["infeasible"] for r in diamond_rows),
            "note": "declared restricted uniform-cap scan; redundant paths add cost without enlarging the capacity-free realizable set",
        }

    # --- two_index n=3 (declared full pair enumeration) -------------------
    n = 3
    behaviors = _normalized_behaviors(n)
    tables = core.partition_tables(n)
    parts = tables["partitions"]
    counts = tables["class_counts"]
    ref = tables["refines"]
    me = tables["meet"]
    ti_rows = []
    for b1 in range(len(parts)):
        I1 = list(parts[b1])
        for b2 in range(len(parts)):
            I2 = list(parts[b2])
            for c1 in (1, 2, 3):
                for c2 in (1, 2, 3):
                    total = 0
                    feasible = 0
                    pred_mismatches = 0
                    for K in behaviors:
                        Kidx = tables["index"][K]
                        net = core.template_two_index(n, list(K), I1, I2, c1, c2, 3)
                        res = core.solve_network(net)
                        total_solver_calls += 1
                        # Independent prediction: exists R1 containing B1, R2
                        # containing B2 with class caps and (R1 meet R2) refines K.
                        pred = False
                        if counts[Kidx] <= 3:
                            d1 = [i for i in range(len(parts))
                                  if counts[i] <= c1 and ref[b1][i]]
                            d2 = [i for i in range(len(parts))
                                  if counts[i] <= c2 and ref[b2][i]]
                            for r1 in d1:
                                for r2 in d2:
                                    if ref[me[r1][r2]][Kidx]:
                                        pred = True
                                        break
                                if pred:
                                    break
                        total += 1
                        feasible += 1 if res["feasible"] else 0
                        if res["feasible"] != pred:
                            pred_mismatches += 1
                            mismatch_records.append({"kind": "two_index", "n": n,
                                                     "B1": I1, "B2": I2,
                                                     "K": list(K), "caps": [c1, c2, 3]})
                    ti_rows.append({"boundary_kernels": [I1, I2], "source_caps": [c1, c2],
                                    "behaviors": total, "feasible": feasible,
                                    "infeasible": total - feasible,
                                    "predictor_mismatches": pred_mismatches})
    rows["two_index_n3"] = {
        "rows": ti_rows,
        "total_pairs": sum(r["behaviors"] for r in ti_rows),
        "feasible_pairs": sum(r["feasible"] for r in ti_rows),
        "infeasible_pairs": sum(r["infeasible"] for r in ti_rows),
        "predictor": "feasible iff exists R1 contains B1, R2 contains B2 with caps c1,c2 and (R1 meet R2) refines K, output cap 3 >= |X/K|",
        "predictor_mismatches": sum(r["predictor_mismatches"] for r in ti_rows),
    }

    return {
        "families": rows,
        "total_solver_calls": total_solver_calls,
        "predictor_mismatches_total": len(mismatch_records),
        "mismatch_records": mismatch_records,
        "all_predictors_agree": len(mismatch_records) == 0,
    }


# ---------------------------------------------------------------------------
# Minimal infeasible examples (explicit certificates)
# ---------------------------------------------------------------------------


def minimal_infeasible_examples() -> Dict[str, Any]:
    I1 = [0, 1, 1]
    I2 = [0, 0, 1]
    examples = [
        ("min_direct_n2_cap1",
         core.template_direct(2, [0, 1], 1),
         "smallest n and single edge: cap 1 forces constant message, injective behavior needs 2 classes"),
        ("min_broadcast_n3_cap2",
         core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2),
         "smallest broadcast bottleneck: each output individually decodable with 2 classes, shared edge needs 3"),
        ("cap_induced_two_index_n3",
         core.template_two_index(3, [0, 1, 2], I1, I2, 1, 2, 3),
         "uncapped feasible (source caps (2,2,3)) but lowering cap 1 to 1 destroys joint meet"),
        ("cap_free_obstruction_two_index_n3",
         core.template_two_index(3, [0, 1, 2], [0, 0, 0], [0, 0, 0], 3, 3, 3),
         "cap-free infeasibility: constant boundary inputs have universal meet and cannot decode injective output"),
        ("two_source_n4_1_1_4",
         core.template_two_source(4, [0, 1, 2, 3], 1, 1, 4),
         "two constant source messages cannot decode injective 4-class behavior (contrast cap (2,2,4) feasible)"),
    ]
    out = {}
    all_ok = True
    for name, net, note in examples:
        res = core.solve_network(net)
        bf = core.brute_force_feasible(net)
        fc = core.forced_closure(net)
        ok = (not res["feasible"]) and (not bf["feasible"])
        all_ok = all_ok and ok
        out[name] = {
            "note": note,
            "feasible": res["feasible"],
            "solution_count": res["solution_count"],
            "infeasibility_certificate": res["infeasibility_certificate"],
            "brute_force": bf,
            "forced_closure": fc,
            "signature": core.network_signature(net),
            "ok": ok,
        }
    # Contrast witnesses showing the boundary/cap thresholds are tight.
    contrast = {
        "direct_n2_cap2_feasible": core.solve_network(core.template_direct(2, [0, 1], 2))["feasible"],
        "broadcast_n3_cap3_feasible": core.solve_network(core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 3))["feasible"],
        "two_index_n3_2_2_3_feasible": core.solve_network(core.template_two_index(3, [0, 1, 2], I1, I2, 2, 2, 3))["feasible"],
        "two_source_n4_2_2_4_feasible": core.solve_network(core.template_two_source(4, [0, 1, 2, 3], 2, 2, 4))["feasible"],
        "fanout_separate_n3_2_2_feasible": core.solve_network(core.template_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2))["feasible"],
    }
    all_ok = all_ok and all(contrast.values())
    return {"examples": out, "contrast_witnesses": contrast, "all_ok": all_ok}


# ---------------------------------------------------------------------------
# Finite organization-gap example
# ---------------------------------------------------------------------------


def organization_gap_examples() -> Dict[str, Any]:
    n = 3
    F1 = [0, 1, 1]  # K1: {0}|{1,2}, 2 classes
    F2 = [0, 0, 1]  # K2: {0,1}|{2}, 2 classes
    cap = 3
    net = core.template_broadcast(n, F1, F2, cap)
    res = core.solve_network(net)
    bf = core.brute_force_feasible(net)
    tables = core.partition_tables(n)
    K1 = tables["index"][core.kernel_rgs(F1)]
    K2 = tables["index"][core.kernel_rgs(F2)]
    meetK = tables["meet"][K1][K2]
    C_real = res["min_cost"]["total_classes_root_edges"]
    local1 = tables["class_counts"][K1]
    local2 = tables["class_counts"][K2]
    C_local = max(local1, local2)
    gap = C_real - C_local
    # Cap-2 obstruction: locally feasible, globally infeasible.
    net2 = core.template_broadcast(n, F1, F2, 2)
    res2 = core.solve_network(net2)
    bf2 = core.brute_force_feasible(net2)
    # Separate edges witness at cap 2 each.
    sep = core.template_fanout_separate(n, F1, F2, 2, 2)
    res_sep = core.solve_network(sep)
    return {
        "instance": {
            "n": n,
            "topology": "broadcast: one source edge e0 out of boundary input id_X, fanout to two outputs",
            "cap_e0": cap,
            "F1": F1,
            "F2": F2,
            "K1_class_count": local1,
            "K2_class_count": local2,
            "K1_meet_K2_class_count": tables["class_counts"][meetK],
            "K1_meet_K2_rgs": list(tables["partitions"][meetK]),
            "cost_declared": "C(R) = |X/R_e0| (class count of the single root edge)",
            "relaxation_declared": (
                "decouple the two outputs: each output j may choose its own "
                "partition Q_j subseteq K_j; local bound = max_j min_{Q_j subseteq K_j} |Q_j|"
            ),
            "C_realizable_classes": C_real,
            "C_local_bounds_classes": C_local,
            "organization_gap_classes": gap,
            "solver_feasible": res["feasible"],
            "solver_solution_count": res["solution_count"],
            "brute_force_agrees": res["feasible"] == bf["feasible"],
            "realization_verification": res["realization"]["verification"],
            "certificate_realization": res["realization"],
        },
        "cap2_obstruction": {
            "cap_e0": 2,
            "locally_feasible_each_output": True,
            "globally_feasible": res2["feasible"],
            "brute_force_agrees": res2["feasible"] == bf2["feasible"],
            "infeasibility_certificate": res2["infeasibility_certificate"],
        },
        "separate_edges_witness_cap2_each": {
            "feasible": res_sep["feasible"],
            "min_cost": res_sep["min_cost"],
            "note": "separate source edges each of cap 2 realize both outputs; bottleneck is the shared edge",
        },
        "all_ok": (
            res["feasible"] and gap >= 0 and gap == 1
            and res["feasible"] == bf["feasible"]
            and (not res2["feasible"]) and res_sep["feasible"]
        ),
    }


# ---------------------------------------------------------------------------
# Foundational ledger and obstruction register
# ---------------------------------------------------------------------------


def foundational_ledger() -> Dict[str, Any]:
    return {
        "definitions": [
            {"id": "R19FND-D1", "claim_id": "R19FND-01", "statement": "Finite behavior F: X -> Y and normalized kernel quotient."},
            {"id": "R19FND-D2", "claim_id": "R19FND-01", "statement": "Finite deterministic DAG spacetime network with boundary inputs, sources, vertices, fanout/copies, outputs, edge alphabets/maps, caps."},
            {"id": "R19FND-D3", "claim_id": "R19FND-01", "statement": "Edge partition pi_e = ker(m_e), normalized alphabet A_e = X/pi_e, class-count capacity and bit ceiling."},
            {"id": "R19FND-D4", "claim_id": "R19FND-01", "statement": "Boundary source semantics B_e = intersection of available boundary kernels subseteq R_e; empty family = universal relation."},
            {"id": "R19FND-D5", "claim_id": "R19FND-01", "statement": "Unrestricted deterministic local vertex operation (joint incoming tuple to each outgoing edge)."},
            {"id": "R19FND-D6", "claim_id": "R19FND-01", "statement": "Free fanout copying and optional zero-cost forced copy edges."},
            {"id": "R19FND-D7", "claim_id": "R19FND-01", "statement": "Output decodability intersection incoming kernels subseteq ker(F_j)."},
            {"id": "R19FND-D8", "claim_id": "R19FND-01", "statement": "Global realization and fixed resource signature / exact integer cost coordinates."},
            {"id": "R19FND-D9", "claim_id": "R19FND-04", "statement": "Partial equivalence-relation extension and forced closure."},
            {"id": "R19FND-D10", "claim_id": "R19FND-11", "statement": "Declared scalar cost C(R) = sum root edge class counts and declared local relaxation / organization gap."},
        ],
        "theorems": [
            {"id": "R19FND-T1", "claim_id": "R19FND-02", "statement": "Local compatibility iff meet of incoming kernels refines ker(m_e); well-defined quotient truth table."},
            {"id": "R19FND-T2", "claim_id": "R19FND-03", "statement": "Global fixed-network realizability iff a single simultaneous edge-relation assignment satisfies source, vertex, fanout/copy, output and capacity constraints."},
            {"id": "R19FND-T3", "claim_id": "R19FND-04", "statement": "Capacity-free forced closure R^min, output criterion and partial-extension characterization."},
            {"id": "R19FND-T4", "claim_id": "R19FND-05", "statement": "Capacity monotonicity, attained minimum cost, finite lattice-CSP reduction of capacitated partial extension."},
            {"id": "R19FND-T5", "claim_id": "R19FND-06", "statement": "Exact solver soundness/completeness and certificate verification over all X."},
        ],
        "finite_results": [
            {"id": "R19FND-F1", "claim_id": "R19FND-07", "statement": "Exhaustive partition-lattice and local-compatibility certificates for |X| in {2,3,4}."},
            {"id": "R19FND-F2", "claim_id": "R19FND-08", "statement": "Solver verification suite and brute-force cross-checks with zero failures."},
            {"id": "R19FND-F3", "claim_id": "R19FND-09", "statement": "Exact feasible/infeasible counts for declared small behaviors/topologies/capacity budgets."},
            {"id": "R19FND-F4", "claim_id": "R19FND-10", "statement": "Minimal infeasible/no-realization examples with exhaustive certificates."},
            {"id": "R19FND-F5", "claim_id": "R19FND-11", "statement": "Finite organization gap Delta=1 class for declared broadcast instance and relaxation."},
        ],
        "open_questions": [
            {"id": "R19FND-O1", "statement": "Characterize capacity-constrained realizability and minimum cost in closed form or complexity class for general finite DAGs and general caps (beyond |X|<=4 exhaustive search)."},
            {"id": "R19FND-O2", "statement": "Prove analytic all-n/scalable families and compare finite-X zero-error costs with network-coding/min-cut bounds; no asymptotic statement is made here."},
            {"id": "R19FND-O3", "statement": "Extend the model to independent distributed inputs (product domains with local observations) where the single global X meet formulation no longer applies directly."},
            {"id": "R19FND-O4", "statement": "Study geometric locality/range declarations and restricted local operations (e.g. linear or bounded fan-in) where the meet characterization is necessary but not sufficient."},
            {"id": "R19FND-O5", "statement": "Investigate entropic/scalar relaxation hierarchies and their exact organization gaps versus the finite partition-lattice cost."},
            {"id": "R19FND-O6", "statement": "Independent adversarial source/novelty and proof audits are pending before any promotion of Round-19 claims."},
        ],
    }


def obstruction_register() -> List[Dict[str, Any]]:
    return [
        {"id": "O1", "kind": "negative", "statement": "Without capacity caps and with unrestricted deterministic local operations, added DAG topology cannot enlarge the realizable set beyond boundary-to-output meet propagation R^min."},
        {"id": "O2", "kind": "negative", "statement": "Redundant diamond paths increase cost on the checked n=3 injective instance (10 classes vs chain2 6 classes) with no feasibility gain."},
        {"id": "O3", "kind": "negative", "statement": "With caps, feasible relation assignments are not closed under intersection; no lattice least-element claim under caps. Counterexample recorded in tests (X=2? see results)."},
        {"id": "O4", "kind": "obstruction", "statement": "Broadcast bottleneck: local per-output minima (2 classes each) understate global shared-edge minimum (3 classes) on n=3; organization gap 1 class."},
        {"id": "O5", "kind": "obstruction", "statement": "Cap-induced infeasibility: given boundary partitions can jointly decode an injective output when each source carries enough classes, but lowering a source cap destroys the needed joint meet."},
        {"id": "O6", "kind": "obstruction", "statement": "Source availability obstruction: constant boundary inputs have universal meet and cannot decode any nonconstant behavior regardless of edge capacities."},
        {"id": "O7", "kind": "scope", "statement": "All finite enumerations are capped at |X|<=4 and declared templates/cap budgets; only R19FND-02/03/04/05 are analytic all-finite-X/all-DAG theorems."},
        {"id": "O8", "kind": "scope", "statement": "No claim of novelty for the elementary local quotient lemma; no asymptotic, geometric, quantum, SR, physics, P-vs-NP, agency or completed-theory claim."},
    ]


# ---------------------------------------------------------------------------
# Assemble everything + check registry
# ---------------------------------------------------------------------------


def build_all() -> Dict[str, Any]:
    checks: List[dict] = []
    conventions = build_conventions()
    theorems = build_theorems()
    lattice_certs = partition_lattice_certificates()
    _check(checks, "partition_lattice_and_local_compat_certificates",
           lattice_certs["all_ok"],
           f"rows={len(lattice_certs['rows'])}, total_pairs_checked={lattice_certs['total_pairs_checked']}")

    solver_suite = solver_verification_suite()
    _check(checks, "solver_verification_suite_all_ok", solver_suite["all_ok"],
           f"representative={solver_suite['representative_count']}, "
           f"certificates_verified={solver_suite['certificates_verified']}, "
           f"cross_instances={solver_suite['solver_cross_check']['instances_total']}")

    behaviors = behavior_enumeration()
    _check(checks, "behavior_enumeration_all_ok", behaviors["all_ok"],
           f"rows={len(behaviors['rows'])}")

    enum = topology_capacity_enumerations()
    _check(checks, "topology_capacity_enumerations_all_predictors_agree",
           enum["all_predictors_agree"],
           f"solver_calls={enum['total_solver_calls']}, "
           f"mismatches={enum['predictor_mismatches_total']}")

    min_inf = minimal_infeasible_examples()
    _check(checks, "minimal_infeasible_examples_all_ok", min_inf["all_ok"],
           f"examples={len(min_inf['examples'])}")

    gap = organization_gap_examples()
    _check(checks, "organization_gap_example_all_ok", gap["all_ok"],
           f"gap={gap['instance']['organization_gap_classes']}")

    # Capacity monotonicity exact checks on representative instances.
    cap_mono_cases = [
        (core.template_direct(3, [0, 1, 2], 1), core.template_direct(3, [0, 1, 2], 3)),
        (core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2),
         core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)),
        (core.template_two_source(4, [0, 1, 2, 3], 1, 1, 4),
         core.template_two_source(4, [0, 1, 2, 3], 2, 2, 4)),
    ]
    cap_mono_ok = True
    cap_mono_rows = []
    for low, high in cap_mono_cases:
        rl = core.solve_network(low)
        rh = core.solve_network(high)
        if rl["feasible"] and not rh["feasible"]:
            cap_mono_ok = False
        if rl["feasible"] and rh["feasible"]:
            if rl["min_cost"]["total_classes_root_edges"] < rh["min_cost"]["total_classes_root_edges"]:
                cap_mono_ok = False
        cap_mono_rows.append({
            "low_feasible": rl["feasible"], "high_feasible": rh["feasible"],
            "low_min_classes": rl["min_cost"]["total_classes_root_edges"] if rl["min_cost"] else None,
            "high_min_classes": rh["min_cost"]["total_classes_root_edges"] if rh["min_cost"] else None,
        })
    _check(checks, "capacity_monotonicity_exact_checks", cap_mono_ok, f"cases={len(cap_mono_rows)}")

    # Explicit cap-constrained partial extension checks via solver vs forced closure.
    ext_ok = True
    ext_rows = []
    net = core.template_chain2(3, [0, 0, 1], 3, 3)
    fixed_feasible = {"e1": (0, 0, 1)}
    fixed_infeasible_lower = {"e1": (0, 1, 1)}
    r_f = core.solve_network(net, fixed_relations=fixed_feasible)
    r_i = core.solve_network(net, fixed_relations=fixed_infeasible_lower)
    fc_f = core.forced_closure(net, fixed_feasible)
    fc_i = core.forced_closure(net, fixed_infeasible_lower)
    ext_ok = (r_f["feasible"] and fc_f["extendable"]
              and (not r_i["feasible"]) and (not fc_i["extendable"]))
    ext_rows.append({
        "fixed_feasible": fixed_feasible,
        "solver_feasible": r_f["feasible"], "forced_extendable": fc_f["extendable"],
        "fixed_infeasible": fixed_infeasible_lower,
        "solver_feasible_infeasible_fixed": r_i["feasible"],
        "forced_extendable_infeasible_fixed": fc_i["extendable"],
    })
    # Fixed relation violating cap: cap-free extendable but cap-limited solver infeasible.
    net_cap = core.template_direct(3, [0, 1, 2], 2)
    r_fixed_cap = core.solve_network(net_cap, fixed_relations={"e0": (0, 1, 2)})
    fc_fixed_cap = core.forced_closure(net_cap, fixed_relations={"e0": (0, 1, 2)})
    ext_ok = ext_ok and fc_fixed_cap["extendable"] and (not r_fixed_cap["feasible"])
    ext_rows.append({
        "case": "direct cap2 with fixed discrete relation",
        "cap_free_extendable": fc_fixed_cap["extendable"],
        "capped_solver_feasible": r_fixed_cap["feasible"],
    })
    _check(checks, "partial_extension_solver_vs_forced_closure", ext_ok,
           f"cases={len(ext_rows)}")

    # Non-closure under intersection with caps: exhibit two feasible relation
    # assignments whose intersection violates the cap.
    tables = core.partition_tables(3)
    d = tables["discrete"]
    # Two 2-class partitions on X={0,1,2}; meet is discrete (3 classes).
    p_a = (0, 1, 1)
    p_b = (0, 0, 1)
    ia = tables["index"][p_a]
    ib = tables["index"][p_b]
    imeet = tables["meet"][ia][ib]
    nonclosure = {
        "n": 3,
        "R1": list(p_a), "R2": list(p_b),
        "R1_class_count": tables["class_counts"][ia],
        "R2_class_count": tables["class_counts"][ib],
        "meet_R1_R2": list(tables["partitions"][imeet]),
        "meet_class_count": tables["class_counts"][imeet],
        "cap": 2,
        "both_within_cap": tables["class_counts"][ia] <= 2 and tables["class_counts"][ib] <= 2,
        "meet_violates_cap": tables["class_counts"][imeet] > 2,
    }
    nonclosure_ok = nonclosure["both_within_cap"] and nonclosure["meet_violates_cap"]
    _check(checks, "capacitated_nonclosure_under_intersection_witness", nonclosure_ok,
           "two 2-class partitions meet to the 3-class discrete partition")

    passed = sum(1 for c in checks if c["ok"])
    return {
        "conventions": conventions,
        "theorems": theorems,
        "partition_lattice_certificates": lattice_certs,
        "solver_specification": {
            "entrypoint": "experiments.round19_foundation.core.solve_network",
            "declared_caps": {"max_n": core.MAX_SOLVER_N,
                              "max_groups": core.MAX_SOLVER_GROUPS,
                              "max_table_entries": core.MAX_TABLE_ENTRIES},
            "inputs": (
                "network dict with n, boundary_inputs, edges (id, cap, copy_of), "
                "sources (edge, available), vertices (id, in, out), outputs "
                "(id, in, F); optional fixed_relations dict for partial extension"
            ),
            "outputs": (
                "feasible, search certificate, solution_count, min_cost, "
                "best_relations, realization (relations, edge_maps, "
                "edge_alphabet_sizes, source_tables, vertex_tables, "
                "output_decoders, cost, verification) or infeasibility_certificate"
            ),
            "cost_coordinates": [
                "total_classes_root_edges", "total_communication_bit_ceiling",
                "max_edge_classes", "total_classes_all_edges",
                "root_edge_count", "total_edge_count",
            ],
            "verification": "core.verify_realization (exhaustive over all x in X); cross-check core.brute_force_feasible",
            "other_apis": [
                "core.forced_closure", "core.partition_tables", "core.all_partitions",
                "core.refines", "core.meet_rgs", "core.join_rgs",
                "core.local_table_exists", "core.local_compatibility_predicted",
                "core.build_realization", "core.network_signature",
            ],
        },
        "solver_verification_suite": solver_suite,
        "behavior_enumeration": behaviors,
        "enumeration": enum,
        "minimal_infeasible_examples": min_inf,
        "organization_gap_examples": gap,
        "capacity_monotonicity": {"rows": cap_mono_rows, "all_ok": cap_mono_ok},
        "partial_extension_checks": {"rows": ext_rows, "all_ok": ext_ok},
        "capacitated_nonclosure_witness": nonclosure,
        "foundational_ledger": foundational_ledger(),
        "obstruction_register": obstruction_register(),
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
            "checks": checks,
        },
    }
