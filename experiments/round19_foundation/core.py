"""Exact core for the Round-19 lane `round19_foundation`.

Everything here is finite and exact: set partitions of a finite set
``X = {0, ..., n-1}`` represented as restricted-growth strings (RGS),
intersection/transitive-closure operations on equivalence relations, an exact
backtracking solver over declared small caps, exhaustive realization
verification over all ``x in X`` and exact integer cost coordinates.

No floating point, no random numbers, no wall clock, no third-party or
sibling-lane imports.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# Declared finite solver/table caps (certify finite statements only).
MAX_SOLVER_N = 4
MAX_SOLVER_GROUPS = 6
MAX_TABLE_ENTRIES = 4096


# ---------------------------------------------------------------------------
# Partitions of a finite set X = {0, ..., n-1}; canonical RGS representation
# ---------------------------------------------------------------------------


def all_partitions(n: int) -> List[Tuple[int, ...]]:
    """All set partitions of {0,...,n-1} as canonical restricted-growth strings."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0:
        return [()]
    out: List[Tuple[int, ...]] = []

    def rec(prefix: List[int], maxv: int) -> None:
        if len(prefix) == n:
            out.append(tuple(prefix))
            return
        for v in range(maxv + 2):
            prefix.append(v)
            rec(prefix, v if v > maxv else maxv)
            prefix.pop()

    rec([0], 0)
    return out


def rgs_from_values(values: Sequence[Any]) -> Tuple[int, ...]:
    """Canonical RGS of the kernel partition of a finite map ``values``."""
    seen: Dict[Any, int] = {}
    out: List[int] = []
    for v in values:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def kernel_rgs(f: Sequence[Any]) -> Tuple[int, ...]:
    return rgs_from_values(f)


def class_count(rgs: Sequence[int]) -> int:
    if len(rgs) == 0:
        return 0
    return max(rgs) + 1


def class_blocks(rgs: Sequence[int]) -> Tuple[Tuple[int, ...], ...]:
    k = class_count(rgs)
    blocks: List[List[int]] = [[] for _ in range(k)]
    for x, c in enumerate(rgs):
        blocks[c].append(x)
    return tuple(tuple(b) for b in blocks)


def universal_rgs(n: int) -> Tuple[int, ...]:
    return (0,) * n


def discrete_rgs(n: int) -> Tuple[int, ...]:
    return tuple(range(n))


def refines(a: Sequence[int], b: Sequence[int]) -> bool:
    """True iff ker(a) is a subset of ker(b): partition ``a`` is finer than ``b``.

    Equivalently every pair identified by ``a`` is identified by ``b``.
    """
    if len(a) != len(b):
        raise ValueError("partitions must live on the same finite set")
    amap: Dict[int, int] = {}
    for ca, cb in zip(a, b):
        prev = amap.get(ca)
        if prev is None:
            amap[ca] = cb
        elif prev != cb:
            return False
    return True


def meet_rgs(a: Sequence[int], b: Sequence[int]) -> Tuple[int, ...]:
    """Meet of two partitions = intersection of their equivalence relations."""
    if len(a) != len(b):
        raise ValueError("partitions must live on the same finite set")
    return rgs_from_values([(ca, cb) for ca, cb in zip(a, b)])


def join_rgs(a: Sequence[int], b: Sequence[int]) -> Tuple[int, ...]:
    """Join of two partitions = transitive closure of the union of relations."""
    if len(a) != len(b):
        raise ValueError("partitions must live on the same finite set")
    n = len(a)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    for r in (a, b):
        first: Dict[int, int] = {}
        for x, c in enumerate(r):
            if c in first:
                union(first[c], x)
            else:
                first[c] = x
    roots = [find(x) for x in range(n)]
    return rgs_from_values(roots)


@lru_cache(maxsize=None)
def partition_tables(n: int) -> Dict[str, Any]:
    """Precomputed exact partition lattice tables for a fixed finite n."""
    parts = tuple(all_partitions(n))
    idx = {p: i for i, p in enumerate(parts)}
    k = len(parts)
    ref = [[False] * k for _ in range(k)]
    meet = [[0] * k for _ in range(k)]
    join = [[0] * k for _ in range(k)]
    counts = [class_count(p) for p in parts]
    for i, a in enumerate(parts):
        for j, b in enumerate(parts):
            ref[i][j] = refines(a, b)
            meet[i][j] = idx[meet_rgs(a, b)]
            join[i][j] = idx[join_rgs(a, b)]
    return {
        "n": n,
        "partitions": parts,
        "index": idx,
        "refines": ref,
        "meet": meet,
        "join": join,
        "class_counts": counts,
        "universal": idx[universal_rgs(n)],
        "discrete": idx[discrete_rgs(n)],
    }


def meet_all_indices(tables: Dict[str, Any], indices: Sequence[int]) -> int:
    cur = tables["universal"]
    mm = tables["meet"]
    for i in indices:
        cur = mm[cur][i]
    return cur


def join_all_indices(tables: Dict[str, Any], indices: Sequence[int]) -> int:
    cur = tables["discrete"]
    jj = tables["join"]
    for i in indices:
        cur = jj[cur][i]
    return cur


# ---------------------------------------------------------------------------
# Exact local compatibility (Theorem R19FND-02)
# ---------------------------------------------------------------------------


def local_table_exists(m_in: Sequence[Sequence[Any]], m_out: Sequence[Any]) -> bool:
    """Direct executable test: does a deterministic local g exist with m_out=g(m_in)?

    ``m_in`` is a sequence of finite maps X -> A_i represented by value tuples;
    ``m_out`` is a finite map X -> A_e.  Builds the truth table on the image of
    the incoming tuple and checks well-definedness by exhaustive evaluation.
    """
    n = len(m_out)
    if any(len(v) != n for v in m_in):
        raise ValueError("all maps must have the same finite domain")
    table: Dict[Tuple[Any, ...], Any] = {}
    for x in range(n):
        key = tuple(v[x] for v in m_in)
        val = m_out[x]
        if key in table:
            if table[key] != val:
                return False
        else:
            table[key] = val
    return True


def local_compatibility_predicted(m_in_rgs: Sequence[Sequence[int]],
                                  m_out_rgs: Sequence[int]) -> bool:
    """Theorem R19FND-02 prediction: exists g iff meet_i ker(m_i) refines ker(m_e)."""
    n = len(m_out_rgs)
    if not m_in_rgs:
        # Empty incoming family: meet = universal relation; only constant m_e.
        return refines(universal_rgs(n), m_out_rgs)
    cur = m_in_rgs[0]
    for r in m_in_rgs[1:]:
        cur = meet_rgs(cur, r)
    return refines(cur, m_out_rgs)


# ---------------------------------------------------------------------------
# Network model, validation and compilation
# ---------------------------------------------------------------------------


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def compile_network(net: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a finite deterministic DAG network and compile group structure.

    Network JSON schema:
      n: int (>=1)
      boundary_inputs: {name: [values length n]}
      edges: [{"id": str, "cap": int|None, "copy_of": str|None}]
      sources: [{"edge": str, "available": [input names]}]
      vertices: [{"id": str, "in": [edge ids], "out": [edge ids]}]
      outputs: [{"id": str, "in": [edge ids], "F": [values length n]}]
    Fanout is free copying of an edge message: one edge id may be consumed by
    any number of vertices/outputs; ``copy_of`` optionally declares a forced
    equal-message copy edge (charged zero communication).
    """
    n = int(net["n"])
    _require(1 <= n, "n must be positive")
    tables = partition_tables(n)

    # Boundary inputs normalized to canonical quotient maps of their kernels.
    boundary: Dict[str, Dict[str, Any]] = {}
    for name, vals in net.get("boundary_inputs", {}).items():
        vals = list(vals)
        _require(len(vals) == n, f"boundary input {name} must have length n")
        rgs = rgs_from_values(vals)
        boundary[name] = {
            "rgs": rgs,
            "alphabet_size": class_count(rgs),
            "kernel_index": tables["index"][rgs],
        }

    raw_edges = net.get("edges", [])
    _require(len(raw_edges) > 0, "network must have at least one edge")
    edges: Dict[str, Dict[str, Any]] = {}
    for e in raw_edges:
        eid = e["id"]
        _require(eid not in edges, f"duplicate edge id {eid}")
        cap_raw = e.get("cap", None)
        if cap_raw is None:
            cap = n
        else:
            _require(isinstance(cap_raw, int) and not isinstance(cap_raw, bool),
                     f"cap of {eid} must be a positive integer or null")
            _require(cap_raw >= 1, f"cap of {eid} must be >= 1")
            cap = min(n, cap_raw)
        copy_of = e.get("copy_of", None)
        if copy_of is not None:
            _require(copy_of in [x["id"] for x in raw_edges],
                     f"copy_of target {copy_of} missing for edge {eid}")
            _require(copy_of != eid, f"edge {eid} cannot copy itself")
        edges[eid] = {"raw_cap": cap_raw, "cap": cap, "copy_of": copy_of}

    # Resolve copy chains to root edges (groups).
    def root_of(eid: str) -> str:
        seen = set()
        cur = eid
        while edges[cur]["copy_of"] is not None:
            _require(cur not in seen, f"copy_of cycle at {eid}")
            seen.add(cur)
            cur = edges[cur]["copy_of"]
        return cur

    for eid in edges:
        edges[eid]["group"] = root_of(eid)
    groups = sorted({e["group"] for e in edges.values()})
    group_members: Dict[str, List[str]] = {g: sorted(eid for eid, e in edges.items()
                                                     if e["group"] == g)
                                           for g in groups}
    for g in groups:
        group_members[g] = sorted(group_members[g])
    eff_cap: Dict[str, int] = {}
    for g in groups:
        caps = [edges[m]["cap"] for m in group_members[g]]
        eff_cap[g] = max(1, min(caps))

    vertices: Dict[str, Dict[str, Any]] = {}
    produced: Dict[str, List[Tuple[str, Any]]] = {g: [] for g in groups}
    for v in net.get("vertices", []):
        vid = v["id"]
        _require(vid not in vertices, f"duplicate vertex id {vid}")
        ins = list(v["in"])
        outs = list(v["out"])
        _require(len(ins) >= 1, f"internal vertex {vid} must have incoming edges")
        _require(len(outs) >= 1, f"internal vertex {vid} must have outgoing edges")
        for eid in ins + outs:
            _require(eid in edges, f"unknown edge {eid} at vertex {vid}")
        vertices[vid] = {"in": ins, "out": outs}
        for eid in outs:
            _require(edges[eid]["copy_of"] is None,
                     f"vertex {vid} may not produce copy edge {eid}")
            produced[edges[eid]["group"]].append(("vertex", vid))

    sources: Dict[str, Dict[str, Any]] = {}
    for s in net.get("sources", []):
        eid = s["edge"]
        _require(eid in edges, f"unknown source edge {eid}")
        _require(edges[eid]["copy_of"] is None,
                 f"source edge {eid} cannot be a copy edge")
        g = edges[eid]["group"]
        _require(eid not in sources, f"duplicate source declaration for {eid}")
        avail = list(s.get("available", []))
        for name in avail:
            _require(name in boundary, f"unknown boundary input {name} for source {eid}")
        sources[eid] = {"edge": eid, "available": avail, "group": g}
        produced[g].append(("source", eid))

    # Exactly one producer per group root.
    producer: Dict[str, Dict[str, Any]] = {}
    for g in groups:
        prods = produced[g]
        _require(len(prods) == 1,
                 f"edge group {g} must have exactly one producer, found {prods}")
        kind, ref = prods[0]
        if kind == "source":
            src = sources[ref]
            bidx = meet_all_indices(
                tables, [boundary[name]["kernel_index"] for name in src["available"]]
            )
            producer[g] = {
                "kind": "source",
                "edge": ref,
                "available": list(src["available"]),
                "B_index": bidx,
                "B_rgs": tables["partitions"][bidx],
            }
        else:
            vinfo = vertices[ref]
            producer[g] = {
                "kind": "vertex",
                "vertex": ref,
                "in_edges": list(vinfo["in"]),
                "out_edge": next(
                    eid for eid in vinfo["out"] if edges[eid]["group"] == g
                ),
            }

    outputs: Dict[str, Dict[str, Any]] = {}
    for o in net.get("outputs", []):
        oid = o["id"]
        _require(oid not in outputs, f"duplicate output id {oid}")
        ins = list(o["in"])
        _require(len(ins) >= 1, f"output {oid} must have incoming edges")
        for eid in ins:
            _require(eid in edges, f"unknown edge {eid} at output {oid}")
        F = list(o["F"])
        _require(len(F) == n, f"behavior F of output {oid} must have length n")
        Frgs = rgs_from_values(F)
        outputs[oid] = {
            "id": oid,
            "in": ins,
            "F_raw": F,
            "F_rgs": Frgs,
            "K_index": tables["index"][Frgs],
        }

    # Group-level dependency graph and deterministic topological order.
    deps: Dict[str, List[str]] = {g: [] for g in groups}
    for g in groups:
        p = producer[g]
        if p["kind"] == "vertex":
            ds = sorted({edges[eid]["group"] for eid in p["in_edges"]})
            _require(g not in ds, f"vertex {p['vertex']} directly self-loops edge group {g}")
            deps[g] = ds
    order: List[str] = []
    remaining = set(groups)
    while remaining:
        ready = sorted(g for g in remaining if all(d not in remaining for d in deps[g]))
        if not ready:
            raise ValueError("network is cyclic or copy structure unresolved")
        for g in ready:
            order.append(g)
            remaining.remove(g)

    # Consumer/fanout declaration.
    consumers: Dict[str, List[str]] = {eid: [] for eid in edges}
    for vid, v in vertices.items():
        for eid in v["in"]:
            consumers[eid].append(f"vertex:{vid}")
    for oid, o in outputs.items():
        for eid in o["in"]:
            consumers[eid].append(f"output:{oid}")

    return {
        "n": n,
        "tables": tables,
        "boundary": boundary,
        "edges": edges,
        "groups": groups,
        "group_members": group_members,
        "eff_cap": eff_cap,
        "sources": sources,
        "vertices": vertices,
        "outputs": outputs,
        "producer": producer,
        "deps": deps,
        "topo_groups": order,
        "consumers": consumers,
    }


# ---------------------------------------------------------------------------
# Exact solver over declared finite partition domains (Theorem R19FND-06)
# ---------------------------------------------------------------------------


def _assignment_cost(comp: Dict[str, Any], assignment: Sequence[int]) -> Dict[str, int]:
    tables = comp["tables"]
    counts = tables["class_counts"]
    order = comp["topo_groups"]
    pos = {g: i for i, g in enumerate(order)}
    total_classes = 0
    total_bits = 0
    for g in order:
        k = counts[assignment[pos[g]]]
        total_classes += k
        total_bits += (k - 1).bit_length()  # ceil(log2 k), exact integer
    max_classes = max(counts[assignment[i]] for i in range(len(order)))
    total_all_edges = 0
    for eid, info in comp["edges"].items():
        total_all_edges += counts[assignment[pos[info["group"]]]]
    return {
        "total_classes_root_edges": total_classes,
        "total_communication_bit_ceiling": total_bits,
        "max_edge_classes": max_classes,
        "total_classes_all_edges": total_all_edges,
        "root_edge_count": len(order),
        "total_edge_count": len(comp["edges"]),
    }


def solve_network(net: Dict[str, Any], verify: bool = True,
                  fixed_relations: Dict[str, Sequence[int]] | None = None) -> Dict[str, Any]:
    """Exact solver: returns least-cost certified realization or infeasibility.

    Enumerates the finite product of declared partition domains (partitions
    with at most the effective class cap, restricted to source-compatible
    partitions) in topological edge-group order.  Declared caps: |X| <= 4,
    number of edge groups <= 6.

    ``fixed_relations`` optionally fixes edge relations (keyed by edge id) to
    exact partitions of X; this decides capacity-constrained extension of a
    partial equivalence-relation assignment exactly.
    """
    n = int(net["n"])
    _require(n <= MAX_SOLVER_N, f"solver cap |X| <= {MAX_SOLVER_N} exceeded")
    comp = compile_network(net)
    nb = len(comp["topo_groups"])
    _require(nb <= MAX_SOLVER_GROUPS,
             f"solver cap edge groups <= {MAX_SOLVER_GROUPS} exceeded")
    tables = comp["tables"]
    parts = tables["partitions"]
    counts = tables["class_counts"]
    ref = tables["refines"]
    mm = tables["meet"]
    order = comp["topo_groups"]
    pos = {g: i for i, g in enumerate(order)}

    fixed_group: Dict[str, int] = {}
    if fixed_relations is not None:
        for eid, rgs in fixed_relations.items():
            _require(eid in comp["edges"], f"fixed relation for unknown edge {eid}")
            _require(len(list(rgs)) == n, f"fixed relation for {eid} must have length n")
            canon = rgs_from_values(list(rgs))
            idx = tables["index"][canon]
            g = comp["edges"][eid]["group"]
            if g in fixed_group and fixed_group[g] != idx:
                raise ValueError(f"inconsistent fixed relations on edge group {g}")
            fixed_group[g] = idx

    # Domains from declared source and capacity constraints only.
    domains: List[List[int]] = []
    for g in order:
        cap = comp["eff_cap"][g]
        prod = comp["producer"][g]
        cand = [i for i, p in enumerate(parts) if counts[i] <= cap]
        if prod["kind"] == "source":
            B = prod["B_index"]
            cand = [i for i in cand if ref[B][i]]
        if g in fixed_group:
            fi = fixed_group[g]
            cand = [fi] if fi in cand else []
        domains.append(cand)
    domain_sizes = {order[i]: len(domains[i]) for i in range(nb)}
    domain_product = 1
    for d in domains:
        domain_product *= len(d)

    # Vertex lower-bound constraints for each produced group (all deps earlier).
    vertex_reqs: List[Tuple[str, List[int]]] = []
    for i, g in enumerate(order):
        prod = comp["producer"][g]
        if prod["kind"] == "vertex":
            in_positions = [pos[comp["edges"][eid]["group"]] for eid in prod["in_edges"]]
            _require(all(p < i for p in in_positions),
                     f"topological order violated at group {g}")
            vertex_reqs.append((g, in_positions))

    # Output checks keyed by the last group position they depend on.
    outputs_at: Dict[int, List[Tuple[str, List[int], int]]] = {i: [] for i in range(nb)}
    for oid, o in comp["outputs"].items():
        in_positions = [pos[comp["edges"][eid]["group"]] for eid in o["in"]]
        last = max(in_positions) if in_positions else -1
        if last < 0:
            # Output with no incoming edges: check directly (not used in templates).
            outputs_at[0].append((oid, [], o["K_index"]))
        else:
            outputs_at[last].append((oid, in_positions, o["K_index"]))

    nodes = 0
    leaves = 0
    pruned = 0
    solution_count = 0
    best_key = None
    best_assign: List[int] | None = None
    best_cost: Dict[str, int] | None = None
    assign: List[int] = [tables["universal"]] * nb

    def check_vertex_constraints(i: int, idx: int) -> bool:
        for g, in_positions in vertex_reqs:
            if pos[g] == i:
                m = tables["universal"]
                for p in in_positions:
                    m = mm[m][assign[p]]
                if not ref[m][idx]:
                    return False
        return True

    def check_outputs_at(i: int) -> bool:
        for oid, in_positions, Kidx in outputs_at.get(i, []):
            m = tables["universal"]
            for p in in_positions:
                m = mm[m][assign[p]]
            if not ref[m][Kidx]:
                return False
        return True

    def dfs(i: int) -> None:
        nonlocal nodes, leaves, pruned, solution_count, best_key, best_assign, best_cost
        nodes += 1
        if i == nb:
            leaves += 1
            cost = _assignment_cost(comp, assign)
            key = (
                cost["total_classes_root_edges"],
                cost["total_communication_bit_ceiling"],
                cost["max_edge_classes"],
                tuple(assign),
            )
            solution_count += 1
            if best_key is None or key < best_key:
                best_key = key
                best_assign = list(assign)
                best_cost = cost
            return
        any_ok = False
        for idx in domains[i]:
            if not check_vertex_constraints(i, idx):
                pruned += 1
                continue
            assign[i] = idx
            if not check_outputs_at(i):
                pruned += 1
                continue
            any_ok = True
            dfs(i + 1)
        if not any_ok and not domains[i]:
            pruned += 1

    dfs(0)

    result: Dict[str, Any] = {
        "feasible": best_assign is not None,
        "search": {
            "n": n,
            "groups": order,
            "domain_sizes": domain_sizes,
            "domain_product_upper_bound": domain_product,
            "search_nodes": nodes,
            "complete_leaves": leaves,
            "pruned_branches": pruned,
            "exhausted": True,
            "solver_caps": {"max_n": MAX_SOLVER_N, "max_groups": MAX_SOLVER_GROUPS},
        },
        "solution_count": solution_count,
    }
    if best_assign is not None:
        assign_map = {order[i]: list(parts[best_assign[i]]) for i in range(nb)}
        result["solution_count"] = solution_count
        result["min_cost"] = best_cost
        result["best_relations"] = assign_map
        realization = build_realization(comp, {order[i]: parts[best_assign[i]]
                                              for i in range(nb)})
        if verify:
            v = verify_realization(net, realization)
            if not v["passed"]:
                raise AssertionError(f"internal certificate verification failed: {v}")
            realization["verification"] = v
        result["realization"] = realization
        result["infeasibility_certificate"] = None
    else:
        result["min_cost"] = None
        result["best_relations"] = None
        result["realization"] = None
        result["infeasibility_certificate"] = {
            "kind": "exhaustive_declared_domains",
            "exhausted": True,
            "n": n,
            "groups": order,
            "domain_sizes": domain_sizes,
            "domain_product_upper_bound": domain_product,
            "search_nodes": nodes,
            "compact_leaves_checked": leaves,
            "pruned_branches": pruned,
            "statement": (
                "Every assignment of equivalence relations in the product of the "
                "declared source/capacity domains was checked by exact "
                "backtracking over vertex and output constraints; none is "
                "feasible. No realization exists within the declared caps."
            ),
        }
    return result


# ---------------------------------------------------------------------------
# Certification: build explicit normalized alphabets, maps and truth tables
# ---------------------------------------------------------------------------


def _full_table(input_alphabets: Sequence[int],
                observed: Dict[Tuple[int, ...], int]) -> Dict[str, Any]:
    total = 1
    for k in input_alphabets:
        total *= k
    entries: List[Dict[str, Any]] = []
    if total <= MAX_TABLE_ENTRIES:
        for tup in product(*[range(k) for k in input_alphabets]):
            entries.append({"input": list(tup), "output": observed.get(tup, 0)})
        return {"input_alphabets": list(input_alphabets), "table": entries,
                "partial": False, "default_output": 0,
                "table_entries": len(entries)}
    keys = sorted(observed)
    for tup in keys:
        entries.append({"input": list(tup), "output": observed[tup]})
    return {"input_alphabets": list(input_alphabets), "table": entries,
            "partial": True, "default_output": 0,
            "table_entries": len(entries)}


def build_realization(comp: Dict[str, Any],
                      root_assignment: Dict[str, Tuple[int, ...]]) -> Dict[str, Any]:
    """Construct normalized edge maps, local truth tables and output decoders."""
    n = comp["n"]
    tables = comp["tables"]
    counts = tables["class_counts"]
    edges = comp["edges"]

    edge_maps: Dict[str, List[int]] = {}
    edge_alpha: Dict[str, int] = {}
    for eid, info in edges.items():
        g = info["group"]
        rgs = root_assignment[g]
        edge_maps[eid] = list(rgs)
        edge_alpha[eid] = counts[tables["index"][rgs]]

    relations = {}
    for g in comp["groups"]:
        rgs = root_assignment[g]
        relations[g] = {
            "rgs": list(rgs),
            "blocks": [list(b) for b in class_blocks(rgs)],
            "class_count": class_count(rgs),
            "member_edges": comp["group_members"][g],
        }
    edge_relations = {eid: edges[eid]["group"] for eid in edges}

    # Source functions h_e from available boundary alphabets to edge alphabet.
    source_tables: Dict[str, Any] = {}
    for g, prod in comp["producer"].items():
        if prod["kind"] != "source":
            continue
        eid = prod["edge"]
        avail = prod["available"]
        alphabets = [comp["boundary"][name]["alphabet_size"] for name in avail]
        observed: Dict[Tuple[int, ...], int] = {}
        for x in range(n):
            tup = tuple(comp["boundary"][name]["rgs"][x] for name in avail)
            val = edge_maps[eid][x]
            if tup in observed and observed[tup] != val:
                raise AssertionError("source table not well defined")
            observed[tup] = val
        spec = _full_table(alphabets, observed)
        spec["edge"] = eid
        spec["available"] = list(avail)
        source_tables[eid] = spec

    # Vertex local functions g_{v,e}.
    vertex_tables: Dict[str, Any] = {}
    for vid, v in comp["vertices"].items():
        per_out: Dict[str, Any] = {}
        for out_e in v["out"]:
            alphabets = [edge_alpha[eid] for eid in v["in"]]
            observed = {}
            for x in range(n):
                tup = tuple(edge_maps[eid][x] for eid in v["in"])
                val = edge_maps[out_e][x]
                if tup in observed and observed[tup] != val:
                    raise AssertionError("vertex table not well defined")
                observed[tup] = val
            spec = _full_table(alphabets, observed)
            spec["in_edges"] = list(v["in"])
            spec["out_edge"] = out_e
            per_out[out_e] = spec
        vertex_tables[vid] = per_out

    # Output decoders d_j.
    output_decoders: Dict[str, Any] = {}
    for oid, o in comp["outputs"].items():
        alphabets = [edge_alpha[eid] for eid in o["in"]]
        observed = {}
        Frgs = o["F_rgs"]
        for x in range(n):
            tup = tuple(edge_maps[eid][x] for eid in o["in"])
            val = Frgs[x]
            if tup in observed and observed[tup] != val:
                raise AssertionError("output decoder not well defined")
            observed[tup] = val
        spec = _full_table(alphabets, observed)
        spec["in_edges"] = list(o["in"])
        spec["output"] = oid
        spec["behavior_rgs"] = list(Frgs)
        output_decoders[oid] = spec

    cost = _assignment_cost(comp, [tables["index"][root_assignment[g]]
                                   for g in comp["topo_groups"]])
    return {
        "n": n,
        "relations": relations,
        "edge_relations": edge_relations,
        "edge_maps": edge_maps,
        "edge_alphabet_sizes": edge_alpha,
        "source_tables": source_tables,
        "vertex_tables": vertex_tables,
        "output_decoders": output_decoders,
        "cost": cost,
    }


def verify_realization(net: Dict[str, Any], realization: Dict[str, Any]) -> Dict[str, Any]:
    """Independently verify a certificate by exhaustive evaluation on all x in X."""
    n = int(net["n"])
    comp = compile_network(net)
    edge_maps = realization["edge_maps"]
    edge_alpha = realization["edge_alphabet_sizes"]
    checks = 0

    def fail(msg: str) -> Dict[str, Any]:
        return {"passed": False, "failure": msg, "checks": checks, "x_evaluated": 0}

    # Structural checks on maps and normalized alphabets.
    for eid, info in comp["edges"].items():
        if eid not in edge_maps:
            return fail(f"missing edge map {eid}")
        mp = list(edge_maps[eid])
        if len(mp) != n:
            return fail(f"edge map {eid} length")
        if rgs_from_values(mp) != tuple(mp):
            return fail(f"edge map {eid} not canonical RGS")
        if edge_alpha[eid] != class_count(mp):
            return fail(f"edge alphabet size mismatch {eid}")
        if edge_alpha[eid] > info["cap"]:
            return fail(f"capacity exceeded on {eid}")
        checks += 3
    for eid, info in comp["edges"].items():
        if info["copy_of"] is not None:
            if edge_maps[eid] != edge_maps[info["group"]]:
                return fail(f"copy fanout mismatch {eid}")
            checks += 1

    src_lookup = {}
    for eid, spec in realization["source_tables"].items():
        src_lookup[eid] = {tuple(ent["input"]): ent["output"] for ent in spec["table"]}
    vt_lookup = {}
    for vid, per_out in realization["vertex_tables"].items():
        vt_lookup[vid] = {
            oe: {tuple(ent["input"]): ent["output"] for ent in spec["table"]}
            for oe, spec in per_out.items()
        }
    out_lookup = {}
    for oid, spec in realization["output_decoders"].items():
        out_lookup[oid] = {tuple(ent["input"]): ent["output"] for ent in spec["table"]}

    for x in range(n):
        for eid in comp["edges"]:
            v = edge_maps[eid][x]
            if not (0 <= v < edge_alpha[eid]):
                return fail(f"edge value out of alphabet {eid} at x={x}")
            checks += 1
        for eid, src in comp["sources"].items():
            avail = src["available"]
            tup = tuple(comp["boundary"][name]["rgs"][x] for name in avail)
            got = src_lookup[eid].get(tup)
            if got != edge_maps[eid][x]:
                return fail(f"source function mismatch {eid} at x={x}")
            checks += 1
        for vid, v in comp["vertices"].items():
            for out_e in v["out"]:
                tup = tuple(edge_maps[eid][x] for eid in v["in"])
                got = vt_lookup[vid][out_e].get(tup)
                if got != edge_maps[out_e][x]:
                    return fail(f"vertex function mismatch {vid}->{out_e} at x={x}")
                checks += 1
        for oid, o in comp["outputs"].items():
            tup = tuple(edge_maps[eid][x] for eid in o["in"])
            got = out_lookup[oid].get(tup)
            if got != o["F_rgs"][x]:
                return fail(f"output decoder mismatch {oid} at x={x}")
            checks += 1
    return {"passed": True, "checks": checks, "x_evaluated": n,
            "edge_count": len(comp["edges"]),
            "vertex_count": len(comp["vertices"]),
            "output_count": len(comp["outputs"])}


def brute_force_feasible(net: Dict[str, Any]) -> Dict[str, Any]:
    """Plain product-enumeration feasibility check (no pruning), for cross-checks."""
    comp = compile_network(net)
    tables = comp["tables"]
    parts = tables["partitions"]
    counts = tables["class_counts"]
    ref = tables["refines"]
    mm = tables["meet"]
    order = comp["topo_groups"]
    pos = {g: i for i, g in enumerate(order)}
    domains: List[List[int]] = []
    for g in order:
        cap = comp["eff_cap"][g]
        cand = [i for i, p in enumerate(parts) if counts[i] <= cap]
        prod = comp["producer"][g]
        if prod["kind"] == "source":
            cand = [i for i in cand if ref[prod["B_index"]][i]]
        domains.append(cand)
    out_reqs = []
    for oid, o in comp["outputs"].items():
        out_reqs.append(([pos[comp["edges"][eid]["group"]] for eid in o["in"]],
                         o["K_index"]))
    checked = 0
    feasible_count = 0
    for combo in product(*domains):
        checked += 1
        ok = True
        for g in order:
            prod = comp["producer"][g]
            if prod["kind"] == "vertex":
                m = tables["universal"]
                for eid in prod["in_edges"]:
                    m = mm[m][combo[pos[comp["edges"][eid]["group"]]]]
                if not ref[m][combo[pos[g]]]:
                    ok = False
                    break
        if not ok:
            continue
        for in_positions, Kidx in out_reqs:
            m = tables["universal"]
            for pp in in_positions:
                m = mm[m][combo[pp]]
            if not ref[m][Kidx]:
                ok = False
                break
        if ok:
            feasible_count += 1
    return {"feasible": feasible_count > 0, "feasible_assignments": feasible_count,
            "assignments_checked": checked}


# ---------------------------------------------------------------------------
# Partial extension: cap-free forced closure (Theorem R19FND-04)
# ---------------------------------------------------------------------------


def forced_closure(net: Dict[str, Any],
                   fixed_relations: Dict[str, Sequence[int]] | None = None) -> Dict[str, Any]:
    """Compute the least relation assignment extending fixed edge relations.

    Returns the forced closure and the cap-free extension decision: the partial
    assignment extends to a capacity-free realization iff all source/vertex
    lower bounds on fixed edges and all output constraints hold for the forced
    assignment.
    """
    comp = compile_network(net)
    n = comp["n"]
    tables = comp["tables"]
    parts = tables["partitions"]
    counts = tables["class_counts"]
    ref = tables["refines"]
    mm = tables["meet"]
    order = comp["topo_groups"]
    idx = tables["index"]

    fixed_group: Dict[str, int] = {}
    if fixed_relations is not None:
        for eid, rgs in fixed_relations.items():
            _require(eid in comp["edges"], f"fixed relation for unknown edge {eid}")
            rgs_l = list(rgs)
            _require(len(rgs_l) == n, f"fixed relation for {eid} must have length n")
            canon = rgs_from_values(rgs_l)
            gi = idx[canon]
            g = comp["edges"][eid]["group"]
            if g in fixed_group and fixed_group[g] != gi:
                return {"extendable": False, "failure": f"inconsistent fixed relations on group {g}",
                        "forced_relations": None, "checks": 0}
            fixed_group[g] = gi

    forced: Dict[str, int] = {}
    failures: List[str] = []
    checks = 0
    for g in order:
        prod = comp["producer"][g]
        if prod["kind"] == "source":
            base = prod["B_index"]
        else:
            base = tables["universal"]
            for eid in prod["in_edges"]:
                base = mm[base][forced[comp["edges"][eid]["group"]]]
        if g in fixed_group:
            fi = fixed_group[g]
            checks += 1
            if not ref[base][fi]:
                failures.append(
                    f"fixed relation on group {g} violates lower bound (must contain forced base)"
                )
            forced[g] = fi
        else:
            forced[g] = base
    for oid, o in comp["outputs"].items():
        m = tables["universal"]
        for eid in o["in"]:
            m = mm[m][forced[comp["edges"][eid]["group"]]]
        checks += 1
        if not ref[m][o["K_index"]]:
            failures.append(f"output {oid} not decodable from forced incoming meet")
    forced_rel = {g: list(parts[forced[g]]) for g in order}
    return {
        "extendable": len(failures) == 0,
        "failures": failures,
        "checks": checks,
        "forced_relations": forced_rel,
        "forced_class_counts": {g: counts[forced[g]] for g in order},
    }


# ---------------------------------------------------------------------------
# Small declared network templates
# ---------------------------------------------------------------------------


def _id_input(n: int) -> List[int]:
    return list(range(n))


def template_direct(n: int, F: Sequence[Any], cap: int | None) -> Dict[str, Any]:
    return {
        "name": "direct",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e0", "cap": cap}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)}],
    }


def template_chain2(n: int, F: Sequence[Any], c0: int | None, c1: int | None) -> Dict[str, Any]:
    return {
        "name": "chain2",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e0", "cap": c0}, {"id": "e1", "cap": c1}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e0"], "out": ["e1"]}],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F)}],
    }


def template_two_source(n: int, F: Sequence[Any],
                        c1: int | None, c2: int | None,
                        c3: int | None) -> Dict[str, Any]:
    return {
        "name": "two_source",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2},
                  {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_two_index(n: int, F: Sequence[Any], I1: Sequence[Any], I2: Sequence[Any],
                       c1: int | None, c2: int | None,
                       c3: int | None) -> Dict[str, Any]:
    return {
        "name": "two_index",
        "n": n,
        "boundary_inputs": {"I1": list(I1), "I2": list(I2)},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2},
                  {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e1", "available": ["I1"]},
                    {"edge": "e2", "available": ["I2"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_broadcast(n: int, F1: Sequence[Any], F2: Sequence[Any],
                       cap: int | None) -> Dict[str, Any]:
    return {
        "name": "broadcast",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e0", "cap": cap}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F1)},
                    {"id": "o1", "in": ["e0"], "F": list(F2)}],
    }


def template_fanout_separate(n: int, F1: Sequence[Any], F2: Sequence[Any],
                             c1: int | None, c2: int | None) -> Dict[str, Any]:
    return {
        "name": "fanout_separate",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e1", "cap": c1}, {"id": "e2", "cap": c2}],
        "sources": [{"edge": "e1", "available": ["id"]},
                    {"edge": "e2", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e1"], "F": list(F1)},
                    {"id": "o1", "in": ["e2"], "F": list(F2)}],
    }


def template_diamond(n: int, F: Sequence[Any], caps: Sequence[int | None]) -> Dict[str, Any]:
    c0, c1, c2, c3 = list(caps)
    return {
        "name": "diamond",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e0", "cap": c0}, {"id": "e1", "cap": c1},
                  {"id": "e2", "cap": c2}, {"id": "e3", "cap": c3}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [
            {"id": "v1", "in": ["e0"], "out": ["e1"]},
            {"id": "v2", "in": ["e0"], "out": ["e2"]},
            {"id": "v3", "in": ["e1", "e2"], "out": ["e3"]},
        ],
        "outputs": [{"id": "o0", "in": ["e3"], "F": list(F)}],
    }


def template_fanout_copy(n: int, F: Sequence[Any], cap: int | None) -> Dict[str, Any]:
    """Explicit free fanout copy: e1 is a zero-cost copy of source edge e0."""
    return {
        "name": "fanout_copy",
        "n": n,
        "boundary_inputs": {"id": _id_input(n)},
        "edges": [{"id": "e0", "cap": cap}, {"id": "e1", "cap": cap, "copy_of": "e0"}],
        "sources": [{"edge": "e0", "available": ["id"]}],
        "vertices": [],
        "outputs": [{"id": "o0", "in": ["e0"], "F": list(F)},
                    {"id": "o1", "in": ["e1"], "F": list(F)}],
    }


# ---------------------------------------------------------------------------
# Resource signature of a fixed topology / realization
# ---------------------------------------------------------------------------


def network_signature(net: Dict[str, Any], realization: Dict[str, Any] | None = None) -> Dict[str, Any]:
    comp = compile_network(net)
    # Longest path in edge groups from any source edge to any output.
    order = comp["topo_groups"]
    pos = {g: i for i, g in enumerate(order)}
    depth = {g: 0 for g in order}
    for g in order:
        prod = comp["producer"][g]
        if prod["kind"] == "vertex":
            preds = [comp["edges"][eid]["group"] for eid in prod["in_edges"]]
            depth[g] = 1 + max(depth[p] for p in preds)
    out_depth = 0
    for o in comp["outputs"].values():
        for eid in o["in"]:
            out_depth = max(out_depth, depth[comp["edges"][eid]["group"]])
    max_indegree = 0
    for v in comp["vertices"].values():
        max_indegree = max(max_indegree, len(v["in"]))
    source_edge_count = sum(1 for eid in comp["edges"]
                            if comp["edges"][eid]["copy_of"] is None
                            and comp["producer"][comp["edges"][eid]["group"]]["kind"] == "source")
    internal_edge_count = sum(1 for eid in comp["edges"]
                              if comp["edges"][eid]["copy_of"] is None
                              and comp["producer"][comp["edges"][eid]["group"]]["kind"] == "vertex")
    copy_edge_count = sum(1 for eid in comp["edges"] if comp["edges"][eid]["copy_of"] is not None)
    sig: Dict[str, Any] = {
        "topology": {
            "vertex_count": len(comp["vertices"]),
            "edge_count_total": len(comp["edges"]),
            "source_edge_count": source_edge_count,
            "internal_edge_count": internal_edge_count,
            "fanout_copy_edge_count": copy_edge_count,
            "edge_group_count": len(order),
            "depth_internal_vertices_to_output": out_depth,
            "max_vertex_indegree": max_indegree,
            "declared_geometry": "none",
            "locality_proxy": "max_vertex_indegree (no geometric metric declared)",
            "boundary_input_count": len(comp["boundary"]),
            "output_count": len(comp["outputs"]),
        },
        "boundary_input_alphabets": {
            name: comp["boundary"][name]["alphabet_size"] for name in comp["boundary"]
        },
        "capacity_caps": {eid: comp["edges"][eid]["cap"] for eid in comp["edges"]},
        "effective_group_caps": dict(comp["eff_cap"]),
    }
    if realization is not None:
        sig["realized_cost"] = realization["cost"]
        sig["edge_alphabet_sizes"] = dict(realization["edge_alphabet_sizes"])
    return sig
