"""Exact finite deterministic spacetime-network resource core (R19RES-).

All central arithmetic is exact integer / Fraction / set-partition arithmetic.
Communication bit costs are stored symbolically as ``log2(Q)`` for the exact
integer class-count product ``Q``; comparisons are done on integers.  No
floats, RNG, clocks, third-party libraries or sibling-lane imports are used.
"""

from fractions import Fraction
from functools import lru_cache


# ---------------------------------------------------------------------------
# Partitions of a finite set {0,...,n-1} (represented by restricted growth
# strings).  A message map m: X -> A is identified with ker(m).
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def partitions(n):
    if n == 0:
        return ((),)
    out = []

    def rec(i, cur, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for v in range(mx + 2):
            cur.append(v)
            rec(i + 1, cur, mx if v <= mx else v)
            cur.pop()

    rec(1, [0], 0)
    return tuple(out)


def canon(labels):
    mp = {}
    out = []
    for v in labels:
        if v not in mp:
            mp[v] = len(mp)
        out.append(mp[v])
    return tuple(out)


def nclasses(p):
    if not p:
        return 0
    return max(p) + 1


def refines(p, q):
    """True iff p is finer than or equal to q (ker p subseteq ker q)."""
    if len(p) != len(q):
        raise ValueError("partition length mismatch")
    seen = {}
    for a, b in zip(p, q):
        if a in seen:
            if seen[a] != b:
                return False
        else:
            seen[a] = b
    return True


def meet_two(p, q):
    pairs = list(zip(p, q))
    return canon(pairs)


def meet_many(parts):
    parts = list(parts)
    if not parts:
        raise ValueError("meet of empty family has no declared domain")
    if len(parts) == 1:
        return parts[0]
    acc = [() for _ in range(len(parts[0]))]
    for p in parts:
        acc = [a + (b,) for a, b in zip(acc, p)]
    return canon(acc)


def partition_from_map(vals):
    return canon(vals)


def kernel_of_outputs(outputs):
    """Kernel of a tuple-valued behavior F: X -> Y (outputs is tuple/list)."""
    return canon(outputs)


def projection_partition(coords, allowed):
    """Partition of a product input induced by the declared coordinate set."""
    if not allowed:
        return tuple(0 for _ in coords)
    return canon(tuple(tuple(c[i] for i in allowed) for c in coords))


# ---------------------------------------------------------------------------
# Exact integer bounds on class counts, products and sums.
# ---------------------------------------------------------------------------

def ceil_root(q, k):
    """Least integer m >= 1 with m**k >= q (q >= 1, k >= 1)."""
    if q <= 1:
        return 1
    lo, hi = 1, q
    while lo < hi:
        mid = (lo + hi) // 2
        if mid ** k >= q:
            hi = mid
        else:
            lo = mid + 1
    return lo


def ceil_log(base, q):
    """Least integer a >= 0 with base**a >= q (base >= 2, q >= 1)."""
    if q <= 1:
        return 0
    a = 0
    v = 1
    while v < q:
        v *= base
        a += 1
    return a


@lru_cache(maxsize=None)
def _min_prod_cap(q, cap):
    if q <= 1:
        return 1
    if cap < 2:
        return None
    best = None
    for a in range(2, min(cap, q) + 1):
        need = (q + a - 1) // a
        sub = _min_prod_cap(need, cap)
        if sub is None:
            continue
        val = a * sub
        if best is None or val < best:
            best = val
    # factors equal to q are covered when cap >= q (a=q -> need=1 -> sub=1)
    return best


def min_product_cap(q, cap):
    """Minimal product of integers in {1,...,cap} with product >= q."""
    if q <= 1:
        return 1
    return _min_prod_cap(q, min(cap, q))


@lru_cache(maxsize=None)
def _min_sum_cap(q, cap):
    if q <= 1:
        return 0
    if cap < 2:
        return None
    best = None
    for a in range(2, min(cap, q) + 1):
        need = (q + a - 1) // a
        sub = _min_sum_cap(need, cap)
        if sub is None:
            continue
        val = a + sub
        if best is None or val < best:
            best = val
    return best


def min_sum_cap(q, cap):
    """Minimal sum of integers in {1,...,cap} with product >= q (none if q>1,cap=1)."""
    if q <= 1:
        return 0
    return _min_sum_cap(q, min(cap, q))


@lru_cache(maxsize=None)
def min_prod_k(q, k, minf=1, cap=None):
    """Minimal product of exactly k integers in [minf, cap] with product >= q."""
    if cap is None:
        cap = q
    if k == 1:
        if q <= minf:
            return minf
        if q > cap:
            return None
        return q
    if minf > cap:
        return None
    best = None
    upper = min(cap, max(q, minf))
    for a in range(minf, upper + 1):
        need = (q + a - 1) // a
        sub = min_prod_k(need, k - 1, minf, cap)
        if sub is None:
            continue
        val = a * sub
        if best is None or val < best:
            best = val
    return best


@lru_cache(maxsize=None)
def min_sum_k(q, k, minf=1, cap=None):
    """Minimal sum of exactly k integers in [minf, cap] with product >= q."""
    if cap is None:
        cap = q
    if k == 1:
        if q <= minf:
            return minf
        if q > cap:
            return None
        return q
    if minf > cap:
        return None
    best = None
    upper = min(cap, max(q, minf))
    for a in range(minf, upper + 1):
        need = (q + a - 1) // a
        sub = min_sum_k(need, k - 1, minf, cap)
        if sub is None:
            continue
        val = a + sub
        if best is None or val < best:
            best = val
    return best


def min_active_edges(q, M):
    if q <= 1:
        return 0
    if M < 2:
        return None
    return ceil_log(M, q)


def log2_block(Q):
    """Exact symbolic log2 of a positive integer product Q."""
    if Q <= 0:
        raise ValueError("log2 product must be positive")
    k = Q.bit_length() - 1
    exact = (1 << k) == Q
    return {
        "product": Q,
        "symbol": "log2(%d)" % Q,
        "floor": k,
        "ceil": k if exact else k + 1,
        "exact_int_bits": k if exact else None,
    }


def frac_str(fr):
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    return "%d/%d" % (fr.numerator, fr.denominator)


# ---------------------------------------------------------------------------
# Finite DAG topologies.
# ---------------------------------------------------------------------------

def make_topology(name, nodes, edges, source_legs=None, local_cap=None,
                  range_cap=None, broadcast_groups=None):
    """Build a declared finite DAG topology.

    nodes: dict node_id -> {"kind": "input"|"internal"|"output", "pos": int}
    edges: list of {"id", "tail", "head", optional "cap"}
    source_legs: optional dict edge_id -> list of input-coordinate indices
                 (None means the single-input model: arbitrary function of X).
    """
    G = {
        "name": name,
        "nodes": nodes,
        "edges": [
            {
                "id": e["id"],
                "tail": e["tail"],
                "head": e["head"],
                "cap": e.get("cap"),
            }
            for e in edges
        ],
        "source_legs": dict(source_legs or {}),
        "local_cap": local_cap,
        "range_cap": range_cap,
        "broadcast_groups": [list(g) for g in (broadcast_groups or [])],
    }
    validate_topology(G)
    return G


def validate_topology(G):
    nodes = G["nodes"]
    kinds = {}
    for nid, meta in nodes.items():
        kind = meta["kind"]
        if kind not in ("input", "internal", "output"):
            raise ValueError("bad node kind %r" % (kind,))
        kinds[nid] = kind
    inputs = [nid for nid, k in kinds.items() if k == "input"]
    outputs = [nid for nid, k in kinds.items() if k == "output"]
    if len(inputs) != 1:
        raise ValueError("topology needs exactly one input node")
    if not outputs:
        raise ValueError("topology needs at least one output node")
    ids = set()
    for e in G["edges"]:
        if e["id"] in ids:
            raise ValueError("duplicate edge id")
        ids.add(e["id"])
        if e["tail"] not in nodes or e["head"] not in nodes:
            raise ValueError("edge endpoint missing")
        if kinds[e["tail"]] == "output":
            raise ValueError("edge leaves output boundary")
        if kinds[e["head"]] == "input":
            raise ValueError("edge enters input boundary")
        if e["tail"] == e["head"]:
            raise ValueError("self-loop")
        if e["cap"] is not None and e["cap"] < 1:
            raise ValueError("capacity must be positive")
    # acyclicity
    indeg = {nid: 0 for nid in nodes}
    out_adj = {nid: [] for nid in nodes}
    for e in G["edges"]:
        out_adj[e["tail"]].append(e["head"])
        indeg[e["head"]] += 1
    ready = [nid for nid, d in indeg.items() if d == 0]
    seen = 0
    while ready:
        u = ready.pop()
        seen += 1
        for v in out_adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
    if seen != len(nodes):
        raise ValueError("topology is not acyclic")
    if G["range_cap"] is not None:
        for e in G["edges"]:
            span = edge_span(G, e)
            if span is not None and span > G["range_cap"]:
                raise ValueError("topology violates declared range cap")
    return True


def edge_span(G, e):
    p1 = G["nodes"][e["tail"]].get("pos")
    p2 = G["nodes"][e["head"]].get("pos")
    if p1 is None or p2 is None:
        return None
    return abs(p2 - p1)


def topo_order(G):
    nodes = G["nodes"]
    indeg = {nid: 0 for nid in nodes}
    out_adj = {nid: [] for nid in nodes}
    for e in G["edges"]:
        out_adj[e["tail"]].append(e["head"])
        indeg[e["head"]] += 1
    ready = sorted([nid for nid, d in indeg.items() if d == 0])
    order = []
    while ready:
        u = ready.pop(0)
        order.append(u)
        for v in out_adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
                ready.sort()
    return order


def topology_analysis(G):
    nodes = G["nodes"]
    edges = G["edges"]
    inputs = [nid for nid, m in nodes.items() if m["kind"] == "input"]
    outputs = [nid for nid, m in nodes.items() if m["kind"] == "output"]
    in_node = inputs[0]
    order = topo_order(G)
    rank = {nid: i for i, nid in enumerate(order)}
    # longest path in edge counts from input
    dist = {nid: None for nid in nodes}
    dist[in_node] = 0
    for u in order:
        if dist[u] is None:
            continue
        for e in edges:
            if e["tail"] == u:
                v = e["head"]
                cand = dist[u] + 1
                if dist[v] is None or cand > dist[v]:
                    dist[v] = cand
    depth = max(dist[o] for o in outputs)
    if any(dist[o] is None for o in outputs):
        raise ValueError("output unreachable from input")
    in_edges = {nid: [] for nid in nodes}
    out_edges = {nid: [] for nid in nodes}
    for e in edges:
        in_edges[e["head"]].append(e["id"])
        out_edges[e["tail"]].append(e["id"])
    spans = [edge_span(G, e) for e in edges]
    max_span = max([s for s in spans if s is not None]) if all(
        s is not None for s in spans) and spans else None
    # edge assignment order: source edges first, then outgoing edges of each
    # internal vertex in a topological order.
    edge_order = []
    for e in edges:
        if e["tail"] == in_node:
            edge_order.append(e["id"])
    internal_order = [u for u in order
                      if nodes[u]["kind"] == "internal"]
    for u in internal_order:
        for eid in out_edges[u]:
            edge_order.append(eid)
    # any remaining edge should have tail=input already placed
    if len(edge_order) != len(edges):
        raise ValueError("unplaced edge in topology")
    min_cut, min_cut_set = min_edge_cut(G, in_node, outputs)
    return {
        "input_node": in_node,
        "output_nodes": outputs,
        "internal_nodes": internal_order,
        "topo_rank": rank,
        "depth": depth,
        "in_edges": in_edges,
        "out_edges": out_edges,
        "edge_order": edge_order,
        "max_span": max_span,
        "min_cut_size": min_cut,
        "min_cut_edges": min_cut_set,
        "source_edges": [e["id"] for e in edges if e["tail"] == in_node],
        "source_cut_edges": [e["id"] for e in edges if e["tail"] == in_node],
    }


def _reachable_without(G, removed):
    nodes = G["nodes"]
    in_node = [nid for nid, m in nodes.items() if m["kind"] == "input"][0]
    outputs = set(nid for nid, m in nodes.items() if m["kind"] == "output")
    seen = {in_node}
    stack = [in_node]
    while stack:
        u = stack.pop()
        for e in G["edges"]:
            if e["id"] in removed:
                continue
            if e["tail"] == u:
                v = e["head"]
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return bool(seen & outputs), seen


def is_edge_cut(G, edge_id_set):
    hit, _ = _reachable_without(G, set(edge_id_set))
    return not hit


def min_edge_cut(G, in_node=None, outputs=None):
    """Exact minimum-cardinality edge cut separating input from all outputs."""
    ids = [e["id"] for e in G["edges"]]
    for k in range(1, len(ids) + 1):
        for comb in _combinations(ids, k):
            if is_edge_cut(G, comb):
                return k, list(comb)
    return len(ids), ids


def _combinations(seq, k):
    if k == 0:
        yield ()
        return
    if k > len(seq):
        return
    for i in range(len(seq) - k + 1):
        for rest in _combinations(seq[i + 1:], k - 1):
            yield (seq[i],) + rest


def all_cuts_up_to(G, max_size=3):
    ids = [e["id"] for e in G["edges"]]
    cuts = []
    for k in range(1, min(max_size, len(ids)) + 1):
        for comb in _combinations(ids, k):
            if is_edge_cut(G, comb):
                cuts.append(list(comb))
    return cuts


# ---------------------------------------------------------------------------
# Resource vector and realization enumeration.
# ---------------------------------------------------------------------------

RES_FIELDS = (
    "depth",
    "internal_vertices",
    "edges",
    "source_edges",
    "active_edges",
    "interaction_vertices",
    "max_classes",
    "sum_classes",
    "comm_product",
    "local_max_table",
    "local_sum_table",
    "max_span",
    "active_span",
)


def vector_from_q(G, analysis, qmap):
    qs = {eid: qmap[eid] for eid in qmap}
    active_edges = sum(1 for q in qs.values() if q >= 2)
    comm_product = 1
    for q in qs.values():
        comm_product *= q
    internal = analysis["internal_nodes"]
    in_edges = analysis["in_edges"]
    out_edges = analysis["out_edges"]
    interaction_vertices = 0
    local_tables = []
    for v in internal:
        inc = [qs[eid] for eid in in_edges[v]]
        tab = 1
        for q in inc:
            tab *= q
        local_tables.append(tab)
        has_in_active = any(q >= 2 for q in inc)
        has_out_active = any(qs[eid] >= 2 for eid in out_edges[v])
        if has_in_active and has_out_active:
            interaction_vertices += 1
    local_max = max(local_tables) if local_tables else 0
    local_sum = sum(local_tables)
    spans = {}
    for e in G["edges"]:
        s = edge_span(G, e)
        if s is not None:
            spans[e["id"]] = s
    all_spans_known = len(spans) == len(G["edges"])
    max_span = max(spans.values()) if spans and all_spans_known else 0
    active_spans = [spans[eid] for eid, q in qs.items()
                    if q >= 2 and eid in spans]
    active_span = max(active_spans) if active_spans and all_spans_known else 0
    return (
        analysis["depth"],
        len(internal),
        len(G["edges"]),
        len(analysis["source_edges"]),
        active_edges,
        interaction_vertices,
        max(qs.values()),
        sum(qs.values()),
        comm_product,
        local_max,
        local_sum,
        max_span,
        active_span,
    )


def vector_dict(vec):
    return {k: v for k, v in zip(RES_FIELDS, vec)}


def log2_ratio_extra(q_from, q_to):
    """Exact symbolic extra bit cost log2(q_to/q_from), q_to >= q_from > 0."""
    fr = Fraction(q_to, q_from)
    exact_bits = None
    if fr.denominator == 1:
        Q = fr.numerator
        b = Q.bit_length() - 1
        if 1 << b == Q:
            exact_bits = b
    return {
        "from": q_from,
        "to": q_to,
        "ratio": frac_str(fr),
        "symbol": "log2(%d/%d)" % (q_to, q_from) if q_from != 1 else "log2(%d)" % q_to,
        "exact_int_bits": exact_bits,
    }


class EnumerationResult:
    def __init__(self, G, behavior_name, q, caps, source_legs=None):
        self.G = G
        self.behavior_name = behavior_name
        self.q = q
        self.caps = caps
        self.source_legs = source_legs or {}
        self.vectors = {}  # vec tuple -> q tuple in edge order
        self.assignments_checked = 0
        self.assignments_accepted = 0


def enumerate_realizations(G, behavior_outputs, n, caps=None, coords=None,
                           output_reqs=None, max_vectors=None):
    """Exact DFS over all partition assignments satisfying the global model.

    behavior_outputs: tuple/list of length n (kernel used when output_reqs is None)
    output_reqs: optional dict output node -> kernel partition of X
    coords: optional list of coordinate tuples for a product input
    """
    caps = dict(caps or {})
    analysis = topology_analysis(G)
    if output_reqs is None:
        kerF = kernel_of_outputs(behavior_outputs)
        output_reqs = {o: kerF for o in analysis["output_nodes"]}
    qF = nclasses(kernel_of_outputs(behavior_outputs))
    res = EnumerationResult(G, "behavior", qF, caps)
    edge_map = {e["id"]: e for e in G["edges"]}
    all_parts = partitions(n)

    src_candidate_cache = {}

    def source_candidates(eid):
        e = edge_map[eid]
        cap = caps.get(eid, e["cap"])
        allowed_legs = G["source_legs"].get(eid)
        if eid in src_candidate_cache:
            base = src_candidate_cache[eid]
        else:
            if allowed_legs is None or coords is None:
                p_min = tuple(range(n))
            else:
                p_min = projection_partition(coords, allowed_legs)
            base = tuple(p for p in all_parts
                         if refines(p_min, p)
                         and (cap is None or nclasses(p) <= cap))
            src_candidate_cache[eid] = base
        return base

    coarsen_cache = {}

    def coarsen_candidates(p_min, cap):
        key = (p_min, cap)
        if key not in coarsen_cache:
            coarsen_cache[key] = tuple(
                p for p in all_parts
                if refines(p_min, p)
                and (cap is None or nclasses(p) <= cap)
            )
        return coarsen_cache[key]

    edge_order = analysis["edge_order"]
    in_edges = analysis["in_edges"]
    internal_nodes = analysis["internal_nodes"]
    out_nodes = analysis["output_nodes"]
    local_cap = G["local_cap"]
    assign = {}
    qmap = {}

    def leaf():
        for o in out_nodes:
            inc = in_edges[o]
            if not inc:
                met = None
            else:
                met = meet_many([assign[eid] for eid in inc])
            req = output_reqs[o]
            if met is None:
                ok = nclasses(req) <= 1
            else:
                ok = refines(met, req)
            if not ok:
                return
        vec = vector_from_q(G, analysis, qmap)
        if vec not in res.vectors:
            res.vectors[vec] = tuple(qmap[eid] for eid in edge_order)
            if max_vectors is not None and len(res.vectors) >= max_vectors:
                raise RuntimeError("max_vectors reached")
        res.assignments_accepted += 1

    def dfs(idx):
        if idx == len(edge_order):
            leaf()
            return
        eid = edge_order[idx]
        e = edge_map[eid]
        cap = caps.get(eid, e["cap"])
        tail = e["tail"]
        if tail == analysis["input_node"]:
            cands = source_candidates(eid)
        else:
            inc = in_edges[tail]
            inc_q = 1
            for ie in inc:
                inc_q *= qmap[ie]
            if local_cap is not None and inc_q > local_cap:
                return
            p_min = meet_many([assign[ie] for ie in inc])
            cands = coarsen_candidates(p_min, cap)
        for p in cands:
            assign[eid] = p
            qmap[eid] = nclasses(p)
            res.assignments_checked += 1
            dfs(idx + 1)
        assign.pop(eid, None)
        qmap.pop(eid, None)

    dfs(0)
    return res


# ---------------------------------------------------------------------------
# Pareto and cut lower-bound verification helpers.
# ---------------------------------------------------------------------------

def pareto_minimal(vectors, coords):
    """Return vectors minimal (coordinatewise <=) projected on coords."""
    idxs = [RES_FIELDS.index(c) for c in coords]
    pts = []
    for v in vectors:
        pts.append((tuple(v[i] for i in idxs), v))
    out = []
    for p, v in pts:
        dominated = False
        for p2, v2 in pts:
            if p2 == p and v2 == v:
                continue
            if all(a <= b for a, b in zip(p2, p)) and any(
                    a < b for a, b in zip(p2, p)):
                dominated = True
                break
        if not dominated:
            if v not in out:
                out.append(v)
    return sorted(out)


def cut_bound_check(res, G, cut_edges, qF):
    """Verify every enumerated realization satisfies the exact cut bounds."""
    k = len(cut_edges)
    lb_max = ceil_root(qF, k)
    lb_sum_cut = min_sum_k(qF, k, minf=1)
    rows = []
    ok = True
    for vec in res.vectors:
        vd = vector_dict(vec)
        # reconstruct cut class sum from q tuple stored in edge order
        edge_order = topology_analysis(G)["edge_order"]
        q_by_e = {eid: res.vectors[vec][i]
                  for i, eid in enumerate(edge_order)}
        cut_prod = 1
        for eid in cut_edges:
            cut_prod *= q_by_e[eid]
        cut_sum = sum(q_by_e[eid] for eid in cut_edges)
        if vd["max_classes"] < lb_max:
            ok = False
        if vd["comm_product"] < cut_prod or cut_prod < qF:
            ok = False
        if cut_sum < lb_sum_cut:
            ok = False
        if not [eid for eid in cut_edges if q_by_e[eid] >= 2] and qF > 1:
            ok = False
        rows.append({
            "cut_edges": list(cut_edges),
            "cut_size": k,
            "cut_product": cut_prod,
            "cut_sum": cut_sum,
            "max_classes_observed": vd["max_classes"],
            "active_in_cut": sum(1 for eid in cut_edges if q_by_e[eid] >= 2),
        })
    return {
        "ok": ok,
        "cut_edges": list(cut_edges),
        "cut_size": k,
        "qF": qF,
        "lb_max_classes": lb_max,
        "lb_cut_product": qF,
        "lb_cut_sum": lb_sum_cut,
        "realization_vectors": len(rows),
        "observed_min_cut_product": min([r["cut_product"] for r in rows], default=None),
        "observed_min_cut_sum": min([r["cut_sum"] for r in rows], default=None),
        "observed_min_max_classes": min(
            [r["max_classes_observed"] for r in rows], default=None),
    }


def _edge_pos(G, eid):
    order = topology_analysis(G)["edge_order"]
    return order.index(eid)
