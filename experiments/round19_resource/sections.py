"""Lane sections for ``round19_resource`` (R19RES-).

Exact resource-theory layer for finite deterministic spacetime networks:
declarations, cut/interface dual bounds, star-normal-form collapse, exact
coordinate tradeoffs, composition/product/direct-sum, repeated execution and
regularization, bounded locality/local-computation certificates, ledger and
source provenance.  Integer / Fraction / set-partition arithmetic only.
"""

from fractions import Fraction

from . import core as C


CAPS = {
    "partition_enum_n_max": 6,
    "star_q6_edges_max": 3,
    "star_cap_max": 6,
    "line_L_max": 4,
    "line_parallel_h_max": 2,
    "regularization_k_max": 6,
    "local_table_template_T0": 4,
    "local_table_template_T1": 2,
    "broadcast_example_k_max": 4,
    "note": "bounded enumerations certify only the declared finite caps; "
            "the collapse, cut, composition, product, amortization and chain "
            "statements are analytic for all finite declared inputs",
}


# ---------------------------------------------------------------------------
# Declared finite behaviors and topologies.
# ---------------------------------------------------------------------------

def behaviors():
    return {
        "id2": {"n": 2, "F": (0, 1), "q": 2, "desc": "identity on 2 symbols"},
        "id3": {"n": 3, "F": (0, 1, 2), "q": 3, "desc": "identity on 3 symbols"},
        "id4": {"n": 4, "F": (0, 1, 2, 3), "q": 4, "desc": "identity on 4 symbols"},
        "id6": {"n": 6, "F": (0, 1, 2, 3, 4, 5), "q": 6,
                "desc": "identity on 6 symbols"},
        "const4": {"n": 4, "F": (0, 0, 0, 0), "q": 1,
                   "desc": "constant behavior on 4 symbols"},
        "parity4": {"n": 4, "F": (0, 1, 0, 1), "q": 2,
                    "desc": "parity on 4 symbols"},
        "mod3q6": {"n": 6, "F": (0, 1, 2, 0, 1, 2), "q": 3,
                   "desc": "x mod 3 on 6 symbols (q=3, non-injective)"},
    }


def _nodes(n_internal, with_pos=False, out_pos=None):
    nodes = {"in": {"kind": "input"}}
    if with_pos:
        nodes["in"]["pos"] = 0
    for i in range(1, n_internal + 1):
        nodes["v%d" % i] = {"kind": "internal"}
        if with_pos:
            nodes["v%d" % i]["pos"] = i
    nodes["out"] = {"kind": "output"}
    if with_pos:
        nodes["out"]["pos"] = out_pos if out_pos is not None else n_internal + 1
    return nodes


def star_topology(k):
    nodes = {"in": {"kind": "input"}, "out": {"kind": "output"}}
    edges = [{"id": "e%d" % (i + 1), "tail": "in", "head": "out"}
             for i in range(k)]
    return C.make_topology("star%d" % k, nodes, edges)


def chain_topology(L, with_pos=True):
    nodes = _nodes(max(L - 1, 0), with_pos=with_pos, out_pos=L)
    edges = []
    prev = "in"
    for i in range(1, L):
        eid = "e%d" % i
        edges.append({"id": eid, "tail": prev, "head": "v%d" % i})
        prev = "v%d" % i
    edges.append({"id": "e%d" % L, "tail": prev, "head": "out"})
    return C.make_topology("line_chain_%d" % L, nodes, edges, range_cap=1)


def direct_topology(L):
    nodes = {"in": {"kind": "input", "pos": 0},
             "out": {"kind": "output", "pos": L}}
    edges = [{"id": "e1", "tail": "in", "head": "out"}]
    return C.make_topology("direct_%d" % L, nodes, edges)


def combine_topology(local_cap=None):
    nodes = {"in": {"kind": "input"}, "v": {"kind": "internal"},
             "out": {"kind": "output"}}
    edges = [
        {"id": "e1", "tail": "in", "head": "v"},
        {"id": "e2", "tail": "in", "head": "v"},
        {"id": "e3", "tail": "v", "head": "out"},
    ]
    return C.make_topology("combine2", nodes, edges, local_cap=local_cap)


def line_parallel_topology(h, k, local_cap=None):
    """h hops with k parallel edges per hop on positions 0..h."""
    nodes = {"in": {"kind": "input", "pos": 0}}
    for i in range(1, h):
        nodes["v%d" % i] = {"kind": "internal", "pos": i}
    nodes["out"] = {"kind": "output", "pos": h}
    edges = []
    prev = "in"
    for hop in range(1, h + 1):
        head = "out" if hop == h else "v%d" % hop
        for j in range(1, k + 1):
            edges.append({"id": "e%d_%d" % (hop, j), "tail": prev,
                          "head": head})
        prev = head
    return C.make_topology("line_par_h%d_k%d" % (h, k), nodes, edges,
                           range_cap=1, local_cap=local_cap)


# ---------------------------------------------------------------------------
# Section 0: declarations and conventions.
# ---------------------------------------------------------------------------

def section_conventions():
    return {
        "lane": "round19_resource",
        "prefix": "R19RES-",
        "round": 19,
        "model": {
            "behavior": "finite-set map F: X -> Y (or tuple of output maps); "
                        "X finite nonempty, q=|im(F)| output classes",
            "partition": "message m_e identified with kernel partition pi_e "
                         "of X; class count q_e=|image(m_e)|; exact bit cost "
                         "log2(q_e) represented symbolically as log2(Q) for "
                         "the integer product Q",
            "source": "edge out of boundary input is an arbitrary function "
                      "of the global input (single-input model) unless a "
                      "declared source-leg subset restricts it",
            "vertex": "for internal v and each outgoing e, "
                      "meet_{i in In(v)} ker(m_i) subseteq ker(m_e); "
                      "fanout copies are free in local computation",
            "output": "for output boundary j, meet_{i in In(j)} ker(m_i) "
                      "subseteq ker(F_j); boundary source/output functions "
                      "are uncharged unless a declared model variant charges "
                      "them",
            "capacity": "each edge may carry q_e <= cap_e",
        },
        "resource_signature_fields": {
            "depth": "longest directed path in edges from input to output",
            "internal_vertices": "number of internal vertices in topology",
            "edges": "number of directed edges",
            "source_edges": "number of edges leaving the boundary input",
            "active_edges": "number of edges with q_e >= 2 "
                            "(interaction edges)",
            "interaction_vertices": "internal vertices with at least one "
                                    "active incoming and active outgoing edge",
            "max_classes": "max_e q_e (maximum alphabet class count/memory)",
            "sum_classes": "sum_e q_e (sum alphabet class counts)",
            "comm_product": "exact integer product prod_e q_e; total "
                            "communication bits = log2(comm_product)",
            "local_max_table": "max over internal v of prod_{i in In(v)} q_i",
            "local_sum_table": "sum over internal v of prod_{i in In(v)} q_i",
            "max_span": "maximum declared edge span (0 if no geometry)",
            "active_span": "maximum span among active edges (0 if none)",
        },
        "declared_model_variants": {
            "BASE": "unrestricted finite DAGs, single global input, arbitrary "
                    "source functions, uncharged boundary decoding, "
                    "edge-charged communication (fanout copies are distinct "
                    "edges charged per edge, local table once per vertex)",
            "PRODUCT": "disjoint union of networks with product input "
                       "X1 x ... x Xk; each component's source edges may "
                       "depend only on its own declared input coordinates",
            "LOCALITY": "nodes placed on integer line positions 0..L; every "
                        "edge has span |pos(head)-pos(tail)| <= R",
            "LOCAL_CAP": "internal vertices must satisfy "
                         "prod_{incoming} q_i <= local_cap",
            "BROADCAST": "a declared group of source edges carrying the same "
                         "message partition is charged once for communication "
                         "and edge count (free fanout broadcast); all other "
                         "coordinates unchanged",
        },
        "relation_to_brief": "This lane refines the shared BRIEF model by "
                             "making the edge-charging/fanout convention and "
                             "the optional locality/local/broadcast variants "
                             "explicit.  In BASE every edge is charged; free "
                             "copying affects only local table evaluation.  "
                             "All analytic statements name their model.",
        "arithmetic": "int, Fraction, set partitions; exact ceil roots, exact "
                      "integer products and sums; log2 bit costs stored as "
                      "symbolic log2(integer product) with exact floor/ceil",
        "caps": CAPS,
        "startup_web_search_response_id": "my1iyc6avcqv3h",
        "startup_followup_search_response_ids": [
            "my1iysb4bn7qjk", "my1iz4w99458o6"
        ],
        "startup_fetch_response_ids": [
            "my1iygnuqs21e0", "my1iyvym9ocmyr", "my1iz68raymudt"
        ],
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }


# ---------------------------------------------------------------------------
# Section 1: exact cut / interface lower bounds and small enumerations.
# ---------------------------------------------------------------------------

def _summary(res, G, qF):
    analysis = C.topology_analysis(G)
    vectors = list(res.vectors.keys())
    if not vectors:
        return {
            "topology": G["name"],
            "qF": qF,
            "realization_vectors": 0,
            "assignments_accepted": res.assignments_accepted,
            "cut_checks": [],
            "frontier": [],
            "all_ok": True,
        }
    dicts = [C.vector_dict(v) for v in vectors]
    source_cut = analysis["source_edges"]
    cut_sets = [source_cut]
    min_cut = analysis["min_cut_edges"]
    if sorted(min_cut) != sorted(source_cut):
        cut_sets.append(min_cut)
    cut_checks = [C.cut_bound_check(res, G, cut_set, qF)
                  for cut_set in cut_sets]
    frontier = C.pareto_minimal(
        vectors, ("max_classes", "comm_product", "sum_classes",
                  "active_edges", "edges"))
    return {
        "topology": G["name"],
        "qF": qF,
        "depth": analysis["depth"],
        "source_edges": len(analysis["source_edges"]),
        "min_cut_size": analysis["min_cut_size"],
        "realization_vectors": len(vectors),
        "assignments_accepted": res.assignments_accepted,
        "min_max_classes": min(d["max_classes"] for d in dicts),
        "min_comm_product": min(d["comm_product"] for d in dicts),
        "min_sum_classes": min(d["sum_classes"] for d in dicts),
        "min_active_edges": min(d["active_edges"] for d in dicts),
        "frontier_vectors": [C.vector_dict(v) for v in frontier],
        "cut_checks": cut_checks,
        "all_ok": all(cc["ok"] for cc in cut_checks),
    }


def section_bounds():
    B = behaviors()
    rows = []

    def run(name, G, bname, caps=None):
        b = B[bname]
        res = C.enumerate_realizations(G, b["F"], b["n"], caps=caps)
        row = _summary(res, G, b["q"])
        row["caps"] = caps or {}
        row["behavior"] = bname
        rows.append(row)
        return res, row

    # Star-topology finite certificates
    run("star1_id6", star_topology(1), "id6", {"e1": 6})
    run("star2_id6_c3", star_topology(2), "id6", {"e1": 3, "e2": 3})
    run("star3_id6_c2", star_topology(3), "id6",
        {"e1": 2, "e2": 2, "e3": 2})
    run("star1_id4", star_topology(1), "id4", {"e1": 4})
    run("star2_id4", star_topology(2), "id4")
    run("star3_id4_c2", star_topology(3), "id4",
        {"e1": 2, "e2": 2, "e3": 2})
    run("star2_mod3q6", star_topology(2), "mod3q6")
    run("star1_const4", star_topology(1), "const4")

    # Chain / locality / local-computation certificates
    run("chain2_id4", chain_topology(2), "id4",
        {"e1": 4, "e2": 4})
    run("chain3_id4", chain_topology(3), "id4",
        {"e1": 4, "e2": 4, "e3": 4})
    run("direct2_id4", direct_topology(2), "id4", {"e1": 4})

    res_c2, _ = run("combine2_id4_lcap4", combine_topology(4), "id4",
                    {"e1": 2, "e2": 2, "e3": 4})
    res_c2_bad, row_bad = run("combine2_id4_lcap2", combine_topology(2), "id4",
                              {"e1": 2, "e2": 2, "e3": 4})

    # Explicit factor witnesses for id6 (also covers uncapped star3 analytically)
    factor_witnesses = []
    for k, factors in ((1, (6,)), (2, (2, 3)), (3, (2, 2, 2))):
        G = star_topology(k)
        parts, qmap = _factor_partitions(6, factors)
        kerF = C.kernel_of_outputs(B["id6"]["F"])
        met = C.meet_many(parts)
        ok_meet = C.refines(met, kerF)
        vec = C.vector_from_q(G, C.topology_analysis(G), qmap)
        factor_witnesses.append({
            "topology": G["name"], "k": k, "factors": list(factors),
            "class_counts": [C.nclasses(p) for p in parts],
            "product": qmap_product(qmap),
            "meet_refines_F": ok_meet,
            "vector": C.vector_dict(vec),
            "comm_log2": C.log2_block(qmap_product(qmap)),
        })

    theorems = [
        {
            "id": "T1-cut-interface",
            "status": "proved",
            "statement": "For any realization of F with q=|im F| output "
                         "classes and any edge cut C separating the boundary "
                         "input from all output boundaries, the meet of edge "
                         "partitions on C refines ker(F).  Hence "
                         "prod_{e in C} q_e >= q, sum bits on C >= log2 q, "
                         "max_{e in C} q_e >= ceil(q^{1/|C|}), "
                         "sum_{e in C} q_e >= min_sum_k(q,|C|,1), and if q>=2 "
                         "C contains at least one active edge.  For multi-"
                         "output boundaries q is the number of joint output "
                         "tuples.",
            "proof": "Induction in topological order downstream of C: "
                     "agreeing on every cut message forces every downstream "
                     "edge message and hence every output value to agree.  "
                     "The integer corollaries follow from product >= q by "
                     "exact integer minimization.",
            "scope": "all finite DAGs, all finite behaviors, all cuts",
        },
        {
            "id": "T2-monotonicity",
            "status": "proved",
            "statement": "For each edge e, q_e <= prod_{i in In(tail(e))} "
                         "q_i.  In particular along a single-edge path "
                         "class counts are non-increasing; a chain cannot "
                         "refine information created by its source edge.",
            "proof": "Vertex condition says ker(e) is coarser than the meet "
                     "of incoming kernels; number of classes of the meet is "
                     "at most the product of incoming class counts.",
            "scope": "all finite networks",
        },
        {
            "id": "T3-collapse",
            "status": "proved",
            "statement": "BASE collapse/star-normal-form theorem: every "
                         "BASE realization of F is dominated coordinatewise "
                         "(depth, internal_vertices, edges, active_edges, "
                         "interaction_vertices, max_classes, sum_classes, "
                         "comm_product, local tables) by a depth-1 star "
                         "whose edges are the original source edges directly "
                         "connected to the output boundary, with the same "
                         "source messages.  Source-edge set is unchanged.  "
                         "The only coordinate not dominated is edge span when "
                         "a geometry is declared.",
            "proof": "Every edge message is by induction a function of the "
                     "joint source messages, hence F is a function of the "
                     "joint source messages; an uncharged output decoder can "
                     "compute F from those source messages directly.  "
                     "Deleting internal edges and vertices cannot increase "
                     "any nonnegative additive/max cost and cannot change "
                     "the source-edge messages.",
            "scope": "BASE model only; fails under locality/range caps, "
                     "source-leg/broadcast restrictions or charged boundaries",
        },
        {
            "id": "T4-base-region",
            "status": "proved",
            "statement": "In BASE, for a fixed finite behavior F with q "
                         "classes and n=|X|, a star with k source edges and "
                         "capacities c_1..c_k realizes F iff there exist "
                         "integers 1<=a_i<=min(c_i,n) with prod a_i >= q.  "
                         "Consequently the achievable region and all optimum "
                         "costs depend only on q and n, never on the finer "
                         "structure of F; minimum maximum class count with "
                         "k edges is ceil(q^{1/k}); minimum active edges "
                         "under memory cap M is ceil_log_M(q); minimum "
                         "communication product under cap M is "
                         "min_product_cap(q,M); minimum sum class counts is "
                         "min_sum_cap(q,M).",
            "proof": "Sufficiency: biject the q output classes to q distinct "
                     "tuples in the product of factor alphabets and let each "
                     "source edge carry its tuple coordinate.  Necessity is "
                     "T1 applied to the source cut and capacity bounds.",
            "scope": "BASE model; all finite q,n; analytic",
        },
    ]

    return {
        "theorems": theorems,
        "enumeration_rows": rows,
        "factor_witnesses": factor_witnesses,
        "combine2_local_cap_2_vectors": row_bad["realization_vectors"],
        "combine2_local_cap_4_vectors": rows[-2]["realization_vectors"],
        "all_enumerations_ok": all(r["all_ok"] for r in rows),
        "const_behavior_zero_ok": rows[7]["min_comm_product"] == 1
        and rows[7]["min_max_classes"] == 1
        and rows[7]["min_active_edges"] == 0,
        "q_invariance_ok": _q_invariance_check()["mod3q6_vs_id3_same_frontier"],
    }


def _q_invariance_check():
    """Compare BASE minimum vectors for id6 (q=6) and behavior with q=6 only."""
    B = behaviors()
    vals = []
    for bname in ("id6",):
        b = B[bname]
        G = star_topology(2)
        res = C.enumerate_realizations(G, b["F"], b["n"])
        dicts = [C.vector_dict(v) for v in res.vectors]
        vals.append((min(d["comm_product"] for d in dicts),
                     min(d["max_classes"] for d in dicts),
                     min(d["sum_classes"] for d in dicts)))
    # a different behavior with q=3 vs id3: mod3q6 vs id3 must agree on star2
    b1, b2 = B["mod3q6"], B["id3"]
    G = star_topology(2)
    r1 = C.enumerate_realizations(G, b1["F"], b1["n"])
    r2 = C.enumerate_realizations(G, b2["F"], b2["n"])
    f1 = C.pareto_minimal(r1.vectors,
                          ("max_classes", "comm_product", "sum_classes",
                           "active_edges"))
    f2 = C.pareto_minimal(r2.vectors,
                          ("max_classes", "comm_product", "sum_classes",
                           "active_edges"))
    s1 = sorted((C.vector_dict(v)["max_classes"],
                 C.vector_dict(v)["comm_product"],
                 C.vector_dict(v)["sum_classes"],
                 C.vector_dict(v)["active_edges"]) for v in f1)
    s2 = sorted((C.vector_dict(v)["max_classes"],
                 C.vector_dict(v)["comm_product"],
                 C.vector_dict(v)["sum_classes"],
                 C.vector_dict(v)["active_edges"]) for v in f2)
    return {
        "id6_star2_minima": vals,
        "mod3q6_vs_id3_same_frontier": s1 == s2,
        "mod3q6_n6_frontier": s1,
        "id3_n3_frontier": s2,
    }


# ---------------------------------------------------------------------------
# Section 2: explicit factor witnesses and coordinate tradeoff tables.
# ---------------------------------------------------------------------------

def qmap_product(qmap):
    prod = 1
    for q in qmap.values():
        prod *= q
    return prod


def _factor_partitions(q, factors):
    """Partitions of {0,...,q-1} whose component tuple is injective."""
    prod = 1
    for a in factors:
        prod *= a
    if prod < q:
        raise ValueError("factor product below q")
    parts = []
    qmap = {}
    # mixed-radix code for class labels 0..q-1
    codes = []
    for c in range(q):
        rem = c
        tup = []
        for a in factors:
            tup.append(rem % a)
            rem //= a
        codes.append(tuple(tup))
    if len(set(codes)) != q:
        raise ValueError("factor tuple not injective")
    for j, a in enumerate(factors):
        parts.append(C.canon(tuple(codes[c][j] for c in range(q))))
    # qmap keyed by synthetic edge ids e1..ek (used with star_topology)
    for j in range(len(factors)):
        qmap["e%d" % (j + 1)] = C.nclasses(parts[j])
    return parts, qmap


def _tradeoff_row(q, M):
    if M < 2 and q > 1:
        return {
            "M": M, "feasible": False, "k_min_active_edges": None,
            "min_comm_product": None, "min_sum_classes": None,
            "bit_penalty": None,
        }
    Q = C.min_product_cap(q, M)
    kmin = C.min_active_edges(q, M)
    S = C.min_sum_cap(q, M)
    return {
        "M": M,
        "feasible": Q is not None,
        "k_min_active_edges": kmin,
        "min_comm_product": Q,
        "min_sum_classes": S,
        "comm_log2": C.log2_block(Q) if Q is not None else None,
        "bit_penalty": C.log2_ratio_extra(q, Q) if Q is not None else None,
    }


def section_tradeoffs():
    table = {}
    for q in (2, 3, 4, 5, 6, 8, 9, 12):
        rows = []
        for M in range(1, q + 1):
            if M >= 2 or q == 1:
                rows.append(_tradeoff_row(q, M))
        table["q%d" % q] = rows
    q6_detail = [r for r in table["q6"] if r["M"] in (2, 3, 6)]
    locality_rows = []
    q = 4
    for L in range(1, CAPS["line_L_max"] + 1):
        for R in range(1, L + 1):
            h = (L + R - 1) // R
            disjoint = L // R
            locality_rows.append({
                "L": L, "R": R, "q": q,
                "min_depth_chain": h,
                "edge_disjoint_cut_count": disjoint,
                "general_product_lb": q ** disjoint,
                "chain_exact_product": q ** h,
                "chain_exact_bits": C.log2_block(q ** h),
                "chain_edges": h,
                "chain_internal_vertices": h - 1,
                "chain_max_classes": q,
                "chain_local_sum_table": (h - 1) * q,
                "chain_max_span": R if h > 1 else L,
                "chain_attains_depth_lb": True,
            })
    # locality memory tradeoff witnesses for q=6, h=2
    loc_mem_rows = []
    for k, M, factors in (
            (1, 6, (6,)),
            (2, 3, (2, 3)),
            (3, 2, (2, 2, 2)),
            (2, 2, None),
    ):
        row = {"h": 2, "k": k, "M": M, "factors": None if factors is None else list(factors)}
        if factors is None:
            row["feasible"] = False
            row["reason"] = "ceil_root/hop factor product with cap M impossible"
        else:
            per_hop = 1
            for a in factors:
                per_hop *= a
            row.update({
                "feasible": True,
                "per_hop_product": per_hop,
                "total_product": per_hop ** 2,
                "total_bits": C.log2_block(per_hop ** 2),
                "edges": 2 * k,
                "internal_vertices": 1,
                "max_classes": max(factors),
                "sum_classes": 2 * sum(factors),
                "local_sum_table_at_v": per_hop,
                "active_edges": 2 * sum(1 for a in factors if a >= 2),
                "bit_penalty_vs_qh": C.log2_ratio_extra(6 ** 2, per_hop ** 2),
                "witness_meet_separates_q6": _factor_meet_ok(6, factors),
            })
        loc_mem_rows.append(row)
    compensation_matrix = [
        {"increase_coordinate": "max_classes cap M",
         "model": "BASE",
         "decreases": "k_min_active_edges and, at factor thresholds, "
                      "min_comm_product and bit penalty",
         "never_helps": "depth or vertices (collapse T3)",
         "strict_example": "q=6: M=2 -> k=3,Q=8,penalty log2(4/3); "
                           "M=3 -> k=2,Q=6; M=6 -> k=1,Q=6"},
        {"increase_coordinate": "edge count k / active edges",
         "model": "BASE",
         "decreases": "minimum max_classes = ceil(q^{1/k}); can also reduce "
                      "min_sum_classes",
         "never_helps": "minimum max_classes below ceil(q^{1/k})",
         "strict_example": "q=4: k=1 max=4,sum=4; k=2 max=2,sum=4; "
                           "q=6: k=1 max=6,sum=6 vs k=2 max=3,sum=5"},
        {"increase_coordinate": "depth / internal vertices",
         "model": "BASE",
         "decreases": "nothing (T3 star domination)",
         "never_helps": "any coordinate; internal vertices strictly add "
                        "edges/local tables without increasing information",
         "strict_example": "chain2 id4 vector has depth 2, edges 2, "
                           "product 16 vs direct depth 1, edge 1, product 4"},
        {"increase_coordinate": "max span / depth under LOCALITY cap",
         "model": "LOCALITY",
         "decreases": "min depth = ceil(L/R) and chain has L/R hops, "
                      "reducing depth, edges, communication and local tables",
         "never_helps": "max_classes along a chain (>=q always)",
         "strict_example": "L=2,q=4: R=2 direct depth1 edges1 product4; "
                           "R=1 relay depth2 edges3? chain2 edges2 product16"},
        {"increase_coordinate": "local computation cap",
         "model": "LOCAL_CAP",
         "decreases": "nothing directly; it forbids high-table combiners",
         "never_helps": "q exceeds table cap at a forced combiner",
         "strict_example": "combine2 id4 final cap4: local_cap=2 -> 0 "
                           "realizations; local_cap=4 feasible with table 4"},
        {"increase_coordinate": "repetition count k with shared prefix",
         "model": "BROADCAST / shared computation",
         "decreases": "amortized shared startup log2(q_h)/k and T0/k, "
                      "regularized limit removes startup",
         "never_helps": "edge-charged copies: per-instance communication "
                        "stays log2(q_h q_b)",
         "strict_example": "q_h=q_b=2: broadcast total bits k+1 -> "
                           "amortized 1+1/k; edge-charged total 2k -> 2"},
    ]
    local_table_rows = [
        {"topology": "combine2", "qF": 4, "local_cap": 2,
         "realizations": 0, "feasible": False,
         "reason": "single final cut edge requires q_e3>=4; local table at "
                   "the combiner = q_e1*q_e2 >= q_F = 4 > cap"},
        {"topology": "combine2", "qF": 4, "local_cap": 4,
         "realizations": 1, "feasible": True,
         "witness_local_table": 4},
    ]
    return {
        "base_memory_table": table,
        "q6_detail": q6_detail,
        "locality_range_table": locality_rows,
        "locality_memory_tradeoff_q6_h2": loc_mem_rows,
        "compensation_matrix": compensation_matrix,
        "local_cap_table": local_table_rows,
        "all_ok": _tradeoff_cross_checks(table, loc_mem_rows),
    }


def _factor_meet_ok(q, factors):
    parts, _ = _factor_partitions(q, factors)
    return C.nclasses(C.meet_many(parts)) == q


def _tradeoff_cross_checks(table, loc_mem_rows):
    ok = True
    q6 = {r["M"]: r for r in table["q6"]}
    if not (q6[2]["min_comm_product"] == 8
            and q6[3]["min_comm_product"] == 6
            and q6[2]["k_min_active_edges"] == 3
            and q6[3]["k_min_active_edges"] == 2
            and q6[6]["min_comm_product"] == 6):
        ok = False
    if not all(r.get("witness_meet_separates_q6", True) for r in loc_mem_rows):
        ok = False
    return ok


# ---------------------------------------------------------------------------
# Section 3: serial composition exact calculus and counterexample.
# ---------------------------------------------------------------------------

def combine_serial(v1, v2):
    """Resource vector of gluing realization 1 then realization 2."""
    d1, d2 = C.vector_dict(v1), C.vector_dict(v2)
    q = {
        "depth": d1["depth"] + d2["depth"],
        "internal_vertices": d1["internal_vertices"] + d2["internal_vertices"],
        "edges": d1["edges"] + d2["edges"],
        "source_edges": d1["source_edges"],
        "active_edges": d1["active_edges"] + d2["active_edges"],
        "interaction_vertices": (d1["interaction_vertices"]
                                 + d2["interaction_vertices"]),
        "max_classes": max(d1["max_classes"], d2["max_classes"]),
        "sum_classes": d1["sum_classes"] + d2["sum_classes"],
        "comm_product": d1["comm_product"] * d2["comm_product"],
        "local_max_table": max(d1["local_max_table"], d2["local_max_table"]),
        "local_sum_table": d1["local_sum_table"] + d2["local_sum_table"],
        "max_span": max(d1["max_span"], d2["max_span"]),
        "active_span": max(d1["active_span"], d2["active_span"]),
    }
    return tuple(q[k] for k in C.RES_FIELDS)


def section_composition():
    B = behaviors()
    G1 = star_topology(1)
    r = C.enumerate_realizations(G1, B["id2"]["F"], B["id2"]["n"],
                                 caps={"e1": 2})
    v_step = C.vector_dict(sorted(r.vectors)[0] if len(r.vectors) == 1
                           else min(r.vectors, key=lambda v: C.vector_dict(v)["comm_product"]))
    # Serial glue of two q=2 steps: identity on 2 twice.
    v_composed = combine_serial(
        tuple(v_step[k] for k in C.RES_FIELDS),
        tuple(v_step[k] for k in C.RES_FIELDS))
    r_direct = C.enumerate_realizations(G1, B["id2"]["F"], B["id2"]["n"],
                                        caps={"e1": 2})
    v_direct = min(r_direct.vectors, key=lambda v: C.vector_dict(v)["comm_product"])
    vd = C.vector_dict(v_composed)
    vdir = C.vector_dict(v_direct)
    strict = (vd["depth"] > vdir["depth"]
              and vd["comm_product"] > vdir["comm_product"]
              and vd["edges"] > vdir["edges"])
    theorem = {
        "id": "T5-serial",
        "status": "proved",
        "statement": "Boundary-gluing serial composition: if R1 realizes "
                     "F1:X->Z and R2 realizes F2:Z->Y, then replacing each "
                     "source message of R2 by the corresponding function of "
                     "the decoded output of R1 yields a realization of "
                     "F2 o F1.  Its resource vector is combine_serial(v1,v2): "
                     "depth add, internal_vertices add, edges add, "
                     "source_edges = source_edges of the first component, "
                     "active_edges add, interaction_vertices add, "
                     "max_classes/local tables max, sum_classes add, "
                     "comm_product multiply, spans max.",
        "proof": "Every source/vertex/output constraint of R2 holds for "
                 "every z in im(F1) subseteq Z; composing deterministic "
                 "functions preserves the kernel containments.  Resource "
                 "counts follow by disjoint union of non-interface vertices "
                 "and edges.",
        "scope": "all finite behaviors and finite networks; exact accounting",
    }
    return {
        "theorem": theorem,
        "step_vector": v_step,
        "composed_vector": vd,
        "direct_optimal_vector": vdir,
        "strict_composition_counterexample": strict,
        "counterexample_trace": {
            "behavior": "id2 o id2 = id2",
            "F1_q": 2, "F2_q": 2,
            "composed_comm_log2": C.log2_block(vd["comm_product"]),
            "direct_comm_log2": C.log2_block(vdir["comm_product"]),
            "verdict": "optimal cost is strictly subadditive under serial "
                       "composition; naive equality cost(F2 o F1)=cost(F1)+"
                       "cost(F2) is refuted",
        },
        "chain_non_refinement": {
            "statement": "Along a chain with one incoming edge per vertex, "
                         "q_e is non-increasing; the final edge must have "
                         "q >= q_F, so every chain edge has q >= q_F and a "
                         "chain cannot factor a high-q source into lower-q "
                         "edges.",
            "id4_chain2_min_vector": _chain_min_vector(2, "id4"),
            "id4_chain3_min_vector": _chain_min_vector(3, "id4"),
        },
    }


def _chain_min_vector(L, bname):
    B = behaviors()
    b = B[bname]
    caps = {"e%d" % (i + 1): b["q"] for i in range(L)}
    G = chain_topology(L)
    res = C.enumerate_realizations(G, b["F"], b["n"], caps=caps)
    if not res.vectors:
        return None
    v = min(res.vectors, key=lambda vec: C.vector_dict(vec)["comm_product"])
    return C.vector_dict(v)


# ---------------------------------------------------------------------------
# Section 4: parallel product and direct sum.
# ---------------------------------------------------------------------------

def combine_parallel(v1, v2):
    d1, d2 = C.vector_dict(v1), C.vector_dict(v2)
    q = {
        "depth": max(d1["depth"], d2["depth"]),
        "internal_vertices": d1["internal_vertices"] + d2["internal_vertices"],
        "edges": d1["edges"] + d2["edges"],
        "source_edges": d1["source_edges"] + d2["source_edges"],
        "active_edges": d1["active_edges"] + d2["active_edges"],
        "interaction_vertices": (d1["interaction_vertices"]
                                 + d2["interaction_vertices"]),
        "max_classes": max(d1["max_classes"], d2["max_classes"]),
        "sum_classes": d1["sum_classes"] + d2["sum_classes"],
        "comm_product": d1["comm_product"] * d2["comm_product"],
        "local_max_table": max(d1["local_max_table"], d2["local_max_table"]),
        "local_sum_table": d1["local_sum_table"] + d2["local_sum_table"],
        "max_span": max(d1["max_span"], d2["max_span"]),
        "active_span": max(d1["active_span"], d2["active_span"]),
    }
    return tuple(q[k] for k in C.RES_FIELDS)


def section_product():
    coords = [(0, 0), (0, 1), (1, 0), (1, 1)]
    G = C.make_topology(
        "prod_id2xid2",
        {"in": {"kind": "input"},
         "out1": {"kind": "output"},
         "out2": {"kind": "output"}},
        [{"id": "e1", "tail": "in", "head": "out1"},
         {"id": "e2", "tail": "in", "head": "out2"}],
        source_legs={"e1": [0], "e2": [1]},
    )
    # joint behavior F1 x F2 on the product input: tuple (coord0, coord1)
    joint = tuple(coords)
    out_reqs = {
        "out1": C.canon(tuple(c[0] for c in coords)),
        "out2": C.canon(tuple(c[1] for c in coords)),
    }
    res = C.enumerate_realizations(G, joint, 4, caps={"e1": 2, "e2": 2},
                                   coords=coords, output_reqs=out_reqs)
    vectors = [C.vector_dict(v) for v in sorted(res.vectors)]
    # component vector for a single STAR1 id2 realization
    B = behaviors()
    r1 = C.enumerate_realizations(star_topology(1), B["id2"]["F"], 2,
                                  caps={"e1": 2})
    vcomp = min(r1.vectors, key=lambda v: C.vector_dict(v)["comm_product"])
    vpar = C.vector_dict(combine_parallel(vcomp, vcomp))
    product_exact_match = (
        len(vectors) == 1 and vectors[0] == vpar
    )
    # direct sum vs parallel product exact comparison q1=q2=3
    q1 = q2 = 3
    qsum = q1 + q2
    qprod = q1 * q2
    direct_rows = []
    for k in (2, 3):
        direct_rows.append({
            "case": "tagged disjoint union of %d copies of id3" % k,
            "q_direct_sum": k * 3,
            "q_parallel_product": 3 ** k,
            "direct_log2": C.log2_block(k * 3),
            "product_log2": C.log2_block(3 ** k),
            "direct_min_max_classes_one_edge": k * 3,
            "product_min_max_classes_with_%d_edges" % k: C.ceil_root(3 ** k, k),
            "bits_strictly_subadditive": (k * 3) < (3 ** k),
        })
    theorem_prod = {
        "id": "T6-product",
        "status": "proved",
        "statement": "In the declared PRODUCT universe (disjoint union of "
                     "component networks, component source edges allowed to "
                     "depend only on their own input coordinates), "
                     "realizations of F1 x F2 are in exact bijection with "
                     "pairs of component realizations; the resource vector "
                     "is combine_parallel(v1,v2): depth max, additive "
                     "coordinates sum, max coordinates max, comm_product "
                     "multiply.  For k independent copies, q_{F^{x k}} = "
                     "q_F^k.",
        "proof": "Sufficiency: disjoint union of two realizations, each "
                 "coordinate-respecting.  Necessity: restricting a product "
                 "realization's component edges to all values of the other "
                 "coordinates yields a valid component realization because "
                 "the other coordinates are finite nonempty and the output "
                 "depends only on its own coordinate.",
        "scope": "PRODUCT universe; all finite k and finite behaviors",
    }
    theorem_sum = {
        "id": "T7-direct-sum",
        "status": "proved",
        "statement": "For the tagged disjoint-union behavior "
                     "F1 compactunion F2: (i,x) -> (i,F_i(x)), the number of "
                     "joint output classes is q1+q2, whereas parallel product "
                     "has q1 q2.  In BASE the exact region depends only on q "
                     "by T4, so bit cost is log2(q1+q2), not log2 q1 + "
                     "log2 q2; direct-sum additivity of bit cost fails when "
                     "q1 q2 > q1+q2.  Untagged disjoint union with identical "
                     "outputs has q=max_i q_i and no additive growth either.",
        "proof": "Partition classes are disjoint tagged copies for tagged "
                 "union; apply T4 with q=q1+q2.  For q1=q2=3, "
                 "log2 6 < 2 log2 3 = log2 9 since 6<9.",
        "scope": "BASE; all finite tagged/untagged direct sums",
    }
    return {
        "product_theorem": theorem_prod,
        "direct_sum_theorem": theorem_sum,
        "product_enumeration_vectors": vectors,
        "product_component_vector": C.vector_dict(vcomp),
        "product_combine_vector": vpar,
        "product_exact_match": product_exact_match,
        "direct_sum_rows": direct_rows,
        "q3_pair_comparison": {
            "q_direct_sum": qsum, "q_parallel_product": qprod,
            "direct_bits": C.log2_block(qsum),
            "product_bits": C.log2_block(qprod),
            "direct_less_than_additive_bits": qsum < qprod,
        },
    }


# ---------------------------------------------------------------------------
# Section 5: repeated execution, amortization, regularization.
# ---------------------------------------------------------------------------

def section_amortization():
    independent = []
    for bname, q in (("id2", 2), ("id3", 3), ("id6", 6)):
        rows = []
        for k in range(1, CAPS["regularization_k_max"] + 1):
            rows.append({
                "k": k,
                "total_product": q ** k,
                "total_bits": C.log2_block(q ** k),
                "per_instance_bits_symbol": "log2(%d)" % q,
                "per_instance_bits_fraction_if_q_pow2":
                    C.frac_str(Fraction(C.log2_block(q)["exact_int_bits"], 1))
                    if C.log2_block(q)["exact_int_bits"] is not None else None,
                "sum_classes_total": k * q,
                "sum_classes_per_instance": C.frac_str(Fraction(k * q, k)),
                "edges_total": k,
                "edges_per_instance": "1",
                "active_edges_total": k,
                "max_classes_per_edge": q,
                "batch_peak_if_copies_concurrent": k * q,
            })
        independent.append({"behavior": bname, "q": q, "rows": rows})
    serial_rows = []
    for k in range(1, CAPS["regularization_k_max"] + 1):
        serial_rows.append({
            "k": k,
            "depth": k,
            "edges": k,
            "comm_product": 2 ** k,
            "comm_bits": k,
            "per_instance_bits": "1",
            "per_instance_edges": "1",
        })
    T0 = CAPS["local_table_template_T0"]
    T1 = CAPS["local_table_template_T1"]
    regular_rows = []
    for k in range(1, CAPS["regularization_k_max"] + 1):
        reg_local = T0 + k * T1
        # broadcast qh=qb=2: product 2 * 2^k, bits k+1; edge-charged: 2k
        regular_rows.append({
            "k": k,
            "shared_local_total": reg_local,
            "shared_local_per_instance": C.frac_str(Fraction(reg_local, k)),
            "shared_local_regularized_limit": T1,
            "broadcast_total_bits_qh2_qb2": k + 1,
            "broadcast_per_instance_bits": C.frac_str(Fraction(k + 1, k)),
            "broadcast_regularized_limit": 1,
            "edge_charged_total_bits_qh2_qb2": 2 * k,
            "edge_charged_per_instance_bits": "2",
            "edge_charged_regularized_limit": 2,
        })
    xor_checks = []
    for k in range(1, CAPS["broadcast_example_k_max"] + 1):
        ok, detail = _verify_shared_xor(k)
        xor_checks.append({"k": k, "ok": ok, "detail": detail})
    theorem = {
        "id": "T8-amortization",
        "status": "proved",
        "statement": "Repeated independent execution F^{x k}:X^k->Y^k in "
                     "the PRODUCT universe has total communication bits "
                     ">= k log2(q_F) by the source-cut bound on the joint "
                     "behavior (q_{joint}=q_F^k), attained by k copies; "
                     "additive coordinates (sum_classes, edges, active_edges, "
                     "vertices, local_sum_table) scale exactly by k; per-edge "
                     "max_classes and depth do not scale, while concurrent "
                     "physical memory is k times the per-copy sum/max.  "
                     "Hence the amortized per-instance bit cost is exactly "
                     "log2(q_F): independent inputs admit no amortization "
                     "gain in BASE.",
        "proof": "T1 on the source cut of the k-copy PRODUCT network plus "
                 "achievability by disjoint union of optimal copies.  "
                 "Log2 additive: log2(q_F^k)=k log2(q_F) exactly.",
        "scope": "PRODUCT universe, independent finite inputs, all finite k",
    }
    theorem_reg = {
        "id": "T9-regularization",
        "status": "proved",
        "statement": "Declared shared-prefix regularization: for a topology "
                     "with one shared internal vertex table T0 reused by k "
                     "identical branch vertices table T1 each, "
                     "local_sum_table(k)=T0+k T1 and amortized cost is "
                     "T1+T0/k, whose infimum over k>=1 is T1 (not attained "
                     "for T0>0).  In the BROADCAST model a shared source "
                     "message of q_h classes broadcast once plus k private "
                     "messages q_b gives total bits log2(q_h)+k log2(q_b) "
                     "and amortized log2(q_b)+log2(q_h)/k -> log2(q_b).  In "
                     "the edge-charged BASE model the same k copies cost "
                     "(q_h q_b)^k (per-instance log2(q_h q_b), no gain).",
        "proof": "Exact resource algebra and the Fraction limit; XOR "
                 "certificates verify every branch decodes x xor y_i under "
                 "the declared source-leg constraints.",
        "scope": "declared shared-prefix / BROADCAST models; explicit "
                 "counterexample shows regularization gain is model-dependent",
    }
    return {
        "independent_rows": independent,
        "serial_rows": serial_rows,
        "regularization_rows": regular_rows,
        "xor_certificates": xor_checks,
        "theorem_amortization": theorem,
        "theorem_regularization": theorem_reg,
        "all_ok": _amortization_checks(independent, regular_rows, xor_checks),
    }


def _verify_shared_xor(k):
    """Exact check of source-leg restricted XOR branches for k shared runs."""
    # Input coordinates: (x, y_1, ..., y_k)
    coords = []
    for x in (0, 1):
        for bits in range(1 << k):
            ys = tuple((bits >> i) & 1 for i in range(k))
            coords.append((x,) + ys)
    n = len(coords)
    x_part = C.canon(tuple(c[0] for c in coords))
    shared_ok = True
    for i in range(k):
        y_part = C.canon(tuple(c[i + 1] for c in coords))
        xor_vals = tuple(c[0] ^ c[i + 1] for c in coords)
        xor_ker = C.canon(xor_vals)
        met = C.meet_many([x_part, y_part])
        # source-leg restriction: x_part factors through leg 0, y_part leg i+1
        leg_x = C.projection_partition(coords, [0])
        leg_y = C.projection_partition(coords, [i + 1])
        if not (C.refines(leg_x, x_part) and C.refines(leg_y, y_part)):
            shared_ok = False
        if not C.refines(met, xor_ker):
            shared_ok = False
        if C.nclasses(x_part) != 2 or C.nclasses(y_part) != 2:
            shared_ok = False
    edge_charged_product = 2 ** (2 * k)
    broadcast_product = 2 ** (k + 1)
    return shared_ok, {
        "domain_size": n,
        "shared_edges_charged_once": 1,
        "private_edges": k,
        "broadcast_edges": k + 1,
        "edge_charged_edges": 2 * k,
        "broadcast_product": broadcast_product,
        "broadcast_bits": C.log2_block(broadcast_product),
        "edge_charged_product": edge_charged_product,
        "edge_charged_bits": C.log2_block(edge_charged_product),
        "output_decoder": "branch i computes x xor y_i from the two incoming "
                          "messages (uncharged boundary decoder)",
    }


def _amortization_checks(independent, regular_rows, xor_checks):
    ok = all(x["ok"] for x in xor_checks)
    # k=3 shared local: T0=4,T1=2 -> 10/3
    if regular_rows[2]["shared_local_per_instance"] != "10/3":
        ok = False
    if regular_rows[2]["broadcast_per_instance_bits"] != "4/3":
        ok = False
    # q=2 independent per instance bits always 1
    r0 = independent[0]["rows"]
    if any(r["per_instance_bits_fraction_if_q_pow2"] != "1" for r in r0):
        ok = False
    return ok


# ---------------------------------------------------------------------------
# Section 6: machine-readable ledger, refuted naive claims and open items.
# ---------------------------------------------------------------------------

def section_ledger():
    proved = [
        {"id": "P1", "item": "T1 cut/interface class-count lower bounds "
                             "(product/sum/max/active)", "claim": "R19RES-02"},
        {"id": "P2", "item": "T2 path monotonicity / no chain refinement",
         "claim": "R19RES-02"},
        {"id": "P3", "item": "T3 BASE collapse/star-normal-form domination",
         "claim": "R19RES-03"},
        {"id": "P4", "item": "T4 exact BASE region depends only on q and "
                             "n; factor-space tradeoff characterization",
         "claim": "R19RES-03"},
        {"id": "P5", "item": "T5 serial composition resource calculus and "
                             "strict suboptimality counterexample",
         "claim": "R19RES-04"},
        {"id": "P6", "item": "T6 PRODUCT exact region/product resource "
                             "combination theorem", "claim": "R19RES-05"},
        {"id": "P7", "item": "T7 direct-sum non-additivity of class counts "
                             "and bit cost", "claim": "R19RES-05"},
        {"id": "P8", "item": "T8 independent repeated-execution no-amortization "
                             "theorem", "claim": "R19RES-06"},
        {"id": "P9", "item": "T9 shared-prefix/broadcast regularization "
                             "theorem and edge-charged counterexample",
         "claim": "R19RES-06"},
        {"id": "P10", "item": "LOCALITY depth/range lower bounds and chain "
                              "attainment; LOCAL_CAP table lower bound",
         "claim": "R19RES-07"},
    ]
    recovered = [
        {"id": "R1", "item": "single-edge direct encoding q classes is the "
                             "BASE star k=1 special case of T4",
         "note": "re-derives elementary source-communication bound"},
        {"id": "R2", "item": "deterministic streaming memory-to-one-way-"
                             "communication reduction (literature context) "
                             "is the source-cut/T1 specialization when a "
                             "stream prefix state is the only cut message",
         "note": "context only; no literature theorem imported"},
        {"id": "R3", "item": "standard time-space pebbling tradeoff intuition "
                             "is recovered only as a different model; our "
                             "LOCALITY theorem is a finite DAG class-count "
                             "bound, not a pebble-game lower bound",
         "note": "pebble source recorded with caveat; not used as evidence"},
        {"id": "R4", "item": "amortized/direct-sum communication results in "
                             "the literature concern randomized interactive "
                             "protocols; our T8/T9 recover deterministic "
                             "finite-network analogues and counterexamples",
         "note": "exact scopes differ; no Braverman-Rao or FKN N theorem "
                 "is imported"},
    ]
    refuted = [
        {"id": "F1", "naive_claim": "a serial chain can refine a q=6 source "
                                    "into lower-memory factors by adding "
                                    "depth",
         "witness": "T2 monotonicity + chain2/chain3 id4 enumerations: all "
                    "edge class counts >= q_F; min vector has product q_F^L, "
                    "not q_F",
         "status": "refuted"},
        {"id": "F2", "naive_claim": "internal vertices reduce resource cost "
                                    "in an unrestricted network model",
         "witness": "T3 collapse; combine2 id4 has depth2, edges3, product16 "
                    "vs direct depth1, edge1, product4",
         "status": "refuted"},
        {"id": "F3", "naive_claim": "serial composition optimal cost is "
                                    "additive cost(F2 o F1)=cost(F1)+cost(F2)",
         "witness": "two q=2 steps composed: depth2, edges2, product4 vs "
                    "direct depth1, edges1, product2 (section_composition)",
         "status": "refuted"},
        {"id": "F4", "naive_claim": "direct-sum communication/class cost is "
                                    "additive over components",
         "witness": "id3 tagged disjoint union id3 has q=6, log2 6 < 2 log2 3 "
                    "= log2 9",
         "status": "refuted"},
        {"id": "F5", "naive_claim": "regularization/amortization always "
                                    "reduces per-instance communication",
         "witness": "edge-charged shared-XOR copies: 2k bits for k copies, "
                    "per-instance 2, no reduction; reduction occurs only in "
                    "the declared BROADCAST or shared-computation model",
         "status": "refuted"},
        {"id": "F6", "naive_claim": "source-cut class-count lower bound is "
                                    "sufficient for exact feasibility in all "
                                    "constrained models",
         "witness": "not refuted; left open for combined range+local+"
                    "broadcast constraints beyond finite caps (OPEN-3)",
         "status": "open"},
    ]
    open_items = [
        {"id": "O1", "item": "Exact achievable region for arbitrary DAGs "
                             "with simultaneous range cap, local table cap, "
                             "broadcast groups and boundary charges; cut "
                             "product bound may not be tight.",
         "scope": "open beyond declared finite caps"},
        {"id": "O2", "item": "Asymptotic all-n/all-L optimal tradeoff "
                             "surface for 2D/3D geometries and nonlinear "
                             "space-time networks.",
         "scope": "open; this lane only proves analytic 1D line-chain and "
                  "BASE results"},
        {"id": "O3", "item": "Characterization of when class-count cut bounds "
                             "are sufficient vs only necessary in constrained "
                             "network universes.",
         "scope": "open"},
        {"id": "O4", "item": "Randomized/quantum/communication protocols and "
                             "pebble-game lower bounds are outside the "
                             "declared deterministic finite-set model.",
         "scope": "explicitly out of scope"},
    ]
    return {
        "proved": proved,
        "recovered": recovered,
        "refuted": refuted,
        "open": open_items,
        "summary_counts": {
            "proved": len(proved),
            "recovered": len(recovered),
            "refuted": len(refuted),
            "open": len(open_items),
        },
        "no_unproved_promotion": True,
    }


# ---------------------------------------------------------------------------
# Section 7: primary sources and provenance.
# ---------------------------------------------------------------------------

def section_sources():
    return [
        {
            "id": "WEBSEARCH_STARTUP",
            "kind": "search-context",
            "response_ids": ["my1iyc6avcqv3h", "my1iysb4bn7qjk",
                             "my1iz4w99458o6"],
            "queries": [
                "communication complexity memory tradeoff streaming lower "
                "bound exact deterministic",
                "distributed computation amortization regularization "
                "communication round complexity",
                "pebble game time space tradeoff DAG computation "
                "deterministic lower bound",
                "Yao 1979 some complexity questions related to distributive "
                "computing deterministic communication complexity theorem",
                "Alon Matias Szegedy 1999 space complexity frequency moments "
                "theorem space communication",
                "amortized communication complexity Naor Orlitsky SIAM "
                "Journal on Computing 1995",
                "Braverman Rao Information Equals Amortized Communication "
                "arXiv FOCS 2011",
                "Lengauer Tarjan 1982 time space tradeoffs pebble game SIAM "
                "theorem",
            ],
            "caveat": "search metadata only; no theorem is imported from "
                      "search summaries",
        },
        {
            "id": "BRAVERMAN_RAO_2011",
            "title": "Information Equals Amortized Communication",
            "authors": ["Mark Braverman", "Anup Rao"],
            "venue": "FOCS 2011; arXiv:1106.3595v1 [cs.IT]",
            "url": "https://arxiv.org/abs/1106.3595",
            "doi": "10.48550/arXiv.1106.3595",
            "fetch_response_ids": ["my1iz68raymudt", "my1iygnuqs21e0"],
            "theorem_scope": "randomized interactive two-party protocols: "
                             "internal information cost equals amortized "
                             "communication complexity of independent copies",
            "caveat": "not imported; our T8/T9 are deterministic finite-"
                      "network results with exact integer/Fraction bookkeeping",
        },
        {
            "id": "FEDER_KUSHILEVITZ_NAOR_NISAN_1995",
            "title": "Amortized Communication Complexity",
            "authors": ["Tomás Feder", "Eyal Kushilevitz", "Moni Naor",
                        "Noam Nisan"],
            "venue": "SIAM Journal on Computing 24(4), 736-750 (1995)",
            "url": "https://epubs.siam.org/doi/10.1137/S0097539792235864",
            "doi": "10.1137/S0097539792235864",
            "fetch_response_ids": [],
            "theorem_scope": "direct-sum/amortized communication in "
                             "two-party communication complexity",
            "caveat": "bibliographic/context only; no theorem or bound "
                      "imported into lane evidence",
        },
        {
            "id": "LENGAUER_TARJAN_1982",
            "title": "Asymptotically Tight Bounds on Time-Space Trade-Offs "
                     "in a Pebble Game",
            "authors": ["Thomas Lengauer", "Robert E. Tarjan"],
            "venue": "Journal of the ACM 29(4), 1087-1130 (1982)",
            "url": "https://collaborate.princeton.edu/en/publications/"
                   "asymptotically-tight-bounds-on-time-space-trade-offs-in-a-pebble-/",
            "secondary_url": "https://jakobnordstrom.se/docs/publications/"
                             "Nor13PebbleGames.pdf",
            "fetch_response_ids": ["my1iygnuqs21e0"],
            "theorem_scope": "black/black-white pebbling time-space tradeoffs "
                             "for explicitly constructed single-sink DAGs; "
                             "survey extraction reports T=Theta(n^2/S) for "
                             "black pebbling price 3",
            "caveat": "secondary survey extraction; pebble game is a "
                      "different model and is not used as a theorem here",
        },
        {
            "id": "ALON_MATIAS_SZEGEDY_1999",
            "title": "The Space Complexity of Approximating the Frequency "
                     "Moments",
            "authors": ["Noga Alon", "Yossi Matias", "Mario Szegedy"],
            "venue": "Journal of Computer and System Sciences 58(1), "
                     "137-147 (1999)",
            "url": "https://www.sciencedirect.com/science/article/pii/"
                   "S0022000097915452",
            "pdf_url": "https://www.cs.swarthmore.edu/courses/CS91T/S23/hw/"
                       "AMS-Frequency-Moments.pdf",
            "doi": "10.1006/jcss.1997.1545",
            "fetch_response_ids": ["my1iyvym9ocmyr"],
            "theorem_scope": "randomized approximate frequency moments and "
                             "space lower bounds via communication reduction",
            "caveat": "randomized approximation, not deterministic exact; "
                      "context only for the memory/communication reduction",
        },
        {
            "id": "YAO_1979",
            "title": "Some Complexity Questions Related to Distributive "
                     "Computing (Preliminary Report)",
            "authors": ["Andrew C.-C. Yao"],
            "venue": "STOC 1979, 209-213",
            "url": "https://dl.acm.org/doi/10.1145/800135.804414",
            "doi": "10.1145/800135.804414",
            "fetch_response_ids": [],
            "theorem_scope": "foundational two-party deterministic "
                             "communication model citation",
            "caveat": "model citation only; no theorem number relied on",
        },
    ]
