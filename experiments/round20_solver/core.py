"""Independent brute-force message-function solver for Round-20 lane ``round20_solver``.

Small finite deterministic acyclic message networks are solved by exhaustive
enumeration of normalized message functions ``m_e: X -> {0,..,q-1}``
(``q <= cap``).  Local-gate existence and output decodability are checked by
pointwise factorization on the actual message functions, not by a production
partition-enumeration solver.  All arithmetic is exact ``int``/``Fraction``;
no floats, RNG, clock, third-party library or sibling import occur here.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

CANDIDATE_CACHE = {}
MAX_ASSIGNMENT_SPACE = 1_000_000
PLAIN_CHECK_CAP = 200_000


def ceil_log2(q):
    q = int(q)
    if q < 1:
        raise ValueError("q must be >= 1")
    b, p = 0, 1
    while p < q:
        p <<= 1
        b += 1
    return b


def generate_normalized_messages(n, cap):
    """All surjective functions X -> {0,...,q-1} for q=1..cap (image-normalized)."""
    key = (n, cap)
    if key in CANDIDATE_CACHE:
        return CANDIDATE_CACHE[key]
    out = []
    for q in range(1, cap + 1):
        for vals in product(range(q), repeat=n):
            if len(set(vals)) == q:
                rgs = canonical_rgs(vals)
                out.append({"vals": vals, "q": q, "bits": ceil_log2(q),
                            "rgs": rgs})
    CANDIDATE_CACHE[key] = tuple(out)
    return CANDIDATE_CACHE[key]


def canonical_rgs(vals):
    seen, out = {}, []
    for v in vals:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def factor_through(out_vals, in_vals_list):
    """True iff out_vals is a function of the joint tuple of in_vals_list."""
    seen = {}
    for x in range(len(out_vals)):
        key = tuple(vals[x] for vals in in_vals_list)
        ov = out_vals[x]
        if key in seen:
            if seen[key] != ov:
                return False
        else:
            seen[key] = ov
    return True


def deep_copy_network(net):
    return {
        "n": net["n"],
        "boundary_inputs": {k: list(v) for k, v in net.get("boundary_inputs", {}).items()},
        "edges": [dict(e) for e in net["edges"]],
        "sources": [{"edge": s["edge"], "available": list(s.get("available", []))}
                    for s in net.get("sources", [])],
        "vertices": [{"id": v["id"], "in": list(v["in"]), "out": list(v["out"])}
                     for v in net.get("vertices", [])],
        "outputs": [{"id": o["id"], "in": list(o["in"]), "F": list(o["F"])}
                    for o in net.get("outputs", [])],
    }


def _boundary_default(net):
    if net.get("boundary_inputs"):
        names = sorted(net["boundary_inputs"])
        return names[0]
    return None


def compile_network(net):
    n = int(net["n"])
    if n < 1:
        raise ValueError("n must be >= 1")
    boundary = {k: tuple(v) for k, v in net.get("boundary_inputs", {}).items()}
    for k, v in boundary.items():
        if len(v) != n:
            raise ValueError("boundary input %s length != n" % k)
    raw_edges = net.get("edges", [])
    if not raw_edges:
        raise ValueError("network needs at least one edge")
    edges = {}
    for e in raw_edges:
        eid = e["id"]
        if eid in edges:
            raise ValueError("duplicate edge %s" % eid)
        cap_raw = e.get("cap", None)
        if cap_raw is None:
            cap = n
        else:
            if not isinstance(cap_raw, int) or isinstance(cap_raw, bool) or cap_raw < 1:
                raise ValueError("cap of %s must be a positive int or null" % eid)
            cap = min(n, cap_raw)
        edges[eid] = {"id": eid, "cap": cap, "copy_of": e.get("copy_of")}
    for eid, e in edges.items():
        if e["copy_of"] is not None and e["copy_of"] not in edges:
            raise ValueError("copy_of target missing for %s" % eid)
        if e["copy_of"] == eid:
            raise ValueError("edge cannot copy itself: %s" % eid)
    # Resolve copy chains.
    def root_of(eid):
        seen = set()
        cur = eid
        while edges[cur]["copy_of"] is not None:
            if cur in seen:
                raise ValueError("copy_of cycle")
            seen.add(cur)
            cur = edges[cur]["copy_of"]
        return cur
    for eid in edges:
        edges[eid]["group"] = root_of(eid)
    groups = sorted({e["group"] for e in edges.values()})
    members = {g: sorted(e for e in edges if edges[e]["group"] == g) for g in groups}
    eff_cap = {g: min(edges[m]["cap"] for m in members[g]) for g in groups}
    # Producers: exactly one source or vertex per group root.
    producer = {}
    sources = {}
    for s in net.get("sources", []):
        eid = s["edge"]
        if eid not in edges:
            raise ValueError("unknown source edge %s" % eid)
        if edges[eid]["copy_of"] is not None:
            raise ValueError("copy edge cannot be source")
        g = edges[eid]["group"]
        if g in producer:
            raise ValueError("multiple producers for group %s" % g)
        avail = list(s.get("available", []))
        for name in avail:
            if name not in boundary:
                raise ValueError("unknown boundary input %s" % name)
        producer[g] = {"kind": "source", "edge": eid, "available": avail}
        sources[eid] = producer[g]
    vertices = {}
    for v in net.get("vertices", []):
        vid = v["id"]
        if vid in vertices:
            raise ValueError("duplicate vertex %s" % vid)
        ins, outs = list(v["in"]), list(v["out"])
        if not ins or not outs:
            raise ValueError("vertex %s requires nonempty in/out" % vid)
        for eid in ins + outs:
            if eid not in edges:
                raise ValueError("unknown edge %s at vertex %s" % (eid, vid))
        for eid in outs:
            if edges[eid]["copy_of"] is not None:
                raise ValueError("vertex cannot produce copy edge %s" % eid)
            g = edges[eid]["group"]
            if g in producer:
                raise ValueError("multiple producers for group %s" % g)
            producer[g] = {"kind": "vertex", "id": vid, "in": ins, "out_edge": eid}
        vertices[vid] = {"id": vid, "in": ins, "out": outs}
    for g in groups:
        if g not in producer:
            raise ValueError("group %s has no producer" % g)
    outputs = []
    for o in net.get("outputs", []):
        F = tuple(o["F"])
        if len(F) != n:
            raise ValueError("output %s F length != n" % o["id"])
        for eid in o["in"]:
            if eid not in edges:
                raise ValueError("unknown output edge %s" % eid)
        outputs.append({"id": o["id"], "in": list(o["in"]), "F": F})
    # Topological order of groups.
    deps = {g: set() for g in groups}
    for g, pr in producer.items():
        if pr["kind"] == "vertex":
            for eid in pr["in"]:
                dg = edges[eid]["group"]
                if dg == g:
                    raise ValueError("self-loop group %s" % g)
                deps[g].add(dg)
    order = []
    remaining = set(groups)
    while remaining:
        ready = sorted(g for g in remaining if deps[g] <= set(order))
        if not ready:
            raise ValueError("cycle in group dependency graph")
        order.extend(ready)
        remaining -= set(ready)
    return {
        "n": n, "boundary": boundary, "edges": edges, "groups": groups,
        "group_members": members, "eff_cap": eff_cap, "producer": producer,
        "vertices": vertices, "outputs": outputs, "order": order,
    }


def _source_allowed(vals, available, boundary, n):
    arrays = [boundary[name] for name in available]
    if not arrays:
        return len(set(vals)) == 1
    return factor_through(vals, arrays)


def _prepare(net):
    comp = compile_network(net)
    n = comp["n"]
    order = comp["order"]
    pos = {g: i for i, g in enumerate(order)}
    candidates = {g: generate_normalized_messages(n, comp["eff_cap"][g])
                  for g in order}
    # Source filtering.
    domains = []
    for g in order:
        pr = comp["producer"][g]
        cands = list(candidates[g])
        if pr["kind"] == "source":
            cands = [c for c in cands
                     if _source_allowed(c["vals"], pr["available"],
                                        comp["boundary"], n)]
        domains.append(cands)
    # Constraint list: (involved positions, check function).
    constraints = []
    for g in order:
        pr = comp["producer"][g]
        if pr["kind"] == "vertex":
            in_groups = []
            for eid in pr["in"]:
                rg = comp["edges"][eid]["group"]
                if rg not in in_groups:
                    in_groups.append(rg)
            involved = tuple(sorted({pos[g]} | {pos[x] for x in in_groups}))
            out_pos = pos[g]
            in_pos = [pos[x] for x in in_groups]

            def make_vcheck(out_pos=out_pos, in_pos=in_pos):
                def chk(assign):
                    return factor_through(assign[out_pos]["vals"],
                                          [assign[p]["vals"] for p in in_pos])
                return chk
            constraints.append({"kind": "vertex", "vertex": pr["id"],
                                "involved": involved, "max_pos": max(involved),
                                "out_pos": out_pos, "in_pos": in_pos,
                                "check": make_vcheck()})
    for o in comp["outputs"]:
        in_groups = []
        for eid in o["in"]:
            rg = comp["edges"][eid]["group"]
            if rg not in in_groups:
                in_groups.append(rg)
        in_pos = [pos[x] for x in in_groups]
        involved = tuple(sorted(set(in_pos)))

        def make_ocheck(F=o["F"], in_pos=in_pos):
            def chk(assign):
                return factor_through(F, [assign[p]["vals"] for p in in_pos])
            return chk
        constraints.append({"kind": "output", "output": o["id"],
                            "involved": involved,
                            "max_pos": max(involved) if involved else -1,
                            "in_pos": in_pos, "check": make_ocheck()})
    by_depth = {}
    for c in constraints:
        by_depth.setdefault(c["max_pos"], []).append(c)
    return comp, order, pos, domains, constraints, by_depth


def _cost_from_assign(comp, assign, order):
    n = comp["n"]
    q_by_group = {g: assign[i]["q"] for i, g in enumerate(order)}
    root_total = sum(q_by_group[g] for g in comp["groups"])
    bits_total = sum(ceil_log2(q_by_group[g]) for g in comp["groups"])
    max_classes = max(q_by_group.values())
    all_edges_total = sum(q_by_group[comp["edges"][e]["group"]] for e in comp["edges"])
    all_edges_product = 1
    for e in comp["edges"]:
        all_edges_product *= q_by_group[comp["edges"][e]["group"]]
    root_product = 1
    for g in comp["groups"]:
        root_product *= q_by_group[g]
    return {
        "total_classes_root_edges": root_total,
        "total_communication_bit_ceiling": bits_total,
        "max_edge_classes": max_classes,
        "total_classes_all_edges": all_edges_total,
        "root_edge_count": len(comp["groups"]),
        "total_edge_count": len(comp["edges"]),
        "_root_product": root_product,
        "_all_edges_product": all_edges_product,
    }


def _build_witness(net, comp, order, assign):
    n = comp["n"]
    group_vals = {g: assign[i]["vals"] for i, g in enumerate(order)}
    edge_maps = {}
    edge_sizes = {}
    for eid in comp["edges"]:
        g = comp["edges"][eid]["group"]
        edge_maps[eid] = list(group_vals[g])
        edge_sizes[eid] = assign[order.index(g)]["q"]
    cost = _cost_from_assign(comp, assign, order)
    # Explicit local tables.
    source_tables = {}
    for g, pr in comp["producer"].items():
        if pr["kind"] == "source":
            avail = pr["available"]
            table = {}
            for x in range(n):
                key = tuple(comp["boundary"][name][x] for name in avail)
                table[key] = group_vals[g][x]
            source_tables[pr["edge"]] = [
                {"input": list(k), "output": v} for k, v in sorted(table.items())]
    vertex_tables = {}
    for vid, v in comp["vertices"].items():
        for eid_out in v["out"]:
            in_vals = [edge_maps[eid] for eid in v["in"]]
            table = {}
            for x in range(n):
                key = tuple(arr[x] for arr in in_vals)
                table[key] = edge_maps[eid_out][x]
            vertex_tables["%s:%s" % (vid, eid_out)] = [
                {"input": list(k), "output": val} for k, val in sorted(table.items())]
    output_decoders = {}
    for o in comp["outputs"]:
        in_vals = [edge_maps[eid] for eid in o["in"]]
        table = {}
        for x in range(n):
            key = tuple(arr[x] for arr in in_vals)
            table[key] = o["F"][x]
        output_decoders[o["id"]] = [
            {"input": list(k), "output": val} for k, val in sorted(table.items())]
    witness = {
        "edge_maps": edge_maps,
        "edge_alphabet_sizes": edge_sizes,
        "source_tables": source_tables,
        "vertex_tables": vertex_tables,
        "output_decoders": output_decoders,
        "cost": {k: v for k, v in cost.items() if not k.startswith("_")},
    }
    return witness


def verify_witness(net, witness):
    """Independent pointwise verification of an explicit witness."""
    comp = compile_network(net)
    n = comp["n"]
    errors = []
    edge_maps = witness["edge_maps"]
    for eid in comp["edges"]:
        if eid not in edge_maps or len(edge_maps[eid]) != n:
            errors.append("edge_map missing or wrong length: %s" % eid)
            continue
        q = len(set(edge_maps[eid]))
        if q > comp["edges"][eid]["cap"]:
            errors.append("cap exceeded: %s" % eid)
    if errors:
        return {"passed": False, "errors": errors}
    for eid, e in comp["edges"].items():
        if e["copy_of"] is not None:
            if list(edge_maps[eid]) != list(edge_maps[e["copy_of"]]):
                errors.append("copy mismatch: %s" % eid)
    for g in comp["groups"]:
        root_edge = g
        if list(edge_maps[root_edge]) != list(edge_maps[root_edge]):
            errors.append("root inconsistent")
    for pr in comp["producer"].values():
        if pr["kind"] == "source":
            eid = pr["edge"]
            arrays = [comp["boundary"][name] for name in pr["available"]]
            if arrays:
                if not factor_through(edge_maps[eid], arrays):
                    errors.append("source factorization failed: %s" % eid)
            elif len(set(edge_maps[eid])) != 1:
                errors.append("empty-input source must be constant: %s" % eid)
        else:
            in_vals = [edge_maps[eid] for eid in pr["in"]]
            if not factor_through(edge_maps[pr["out_edge"]], in_vals):
                errors.append("vertex factorization failed: %s" % pr["id"])
    for o in comp["outputs"]:
        in_vals = [edge_maps[eid] for eid in o["in"]]
        if not factor_through(o["F"], in_vals):
            errors.append("output factorization failed: %s" % o["id"])
    return {"passed": len(errors) == 0, "errors": errors,
            "checked_edges": len(comp["edges"]),
            "checked_vertices": len(comp["vertices"]),
            "checked_outputs": len(comp["outputs"])}


def plain_product_feasible(net):
    """Standalone no-pruning product enumeration over source-filtered domains."""
    comp, order, pos, domains, constraints, _ = _prepare(net)
    space = 1
    for d in domains:
        space *= len(d)
    if space > PLAIN_CHECK_CAP:
        return {"executed": False, "reason": "plain check cap exceeded",
                "assignment_space": space}
    checked = 0
    feasible = 0
    for tup in product(*domains):
        checked += 1
        assign = list(tup)
        ok = True
        for c in constraints:
            if not c["check"](assign):
                ok = False
                break
        if ok:
            feasible += 1
    return {"executed": True, "assignment_space": space,
            "assignments_checked": checked, "feasible_assignments": feasible,
            "feasible": feasible > 0}


def solve(net, max_assignment_space=MAX_ASSIGNMENT_SPACE, run_plain_check=True):
    """Exhaustive solver returning witness or independently checkable negative."""
    comp, order, pos, domains, constraints, by_depth = _prepare(net)
    total_space = 1
    for d in domains:
        total_space *= len(d)
    if total_space > max_assignment_space:
        raise ValueError("solver assignment-space cap exceeded: %d" % total_space)
    search = {"nodes": 0, "complete_leaves": 0, "pruned_branches": 0,
              "exhausted": True}
    best_key = None
    best_assign = None
    best_cost = None
    canonical_solutions = set()
    feasible_assignments = 0
    assign = [None] * len(order)

    def dfs(i):
        nonlocal best_key, best_assign, best_cost, feasible_assignments
        search["nodes"] += 1
        if i == len(order):
            search["complete_leaves"] += 1
            feasible_assignments += 1
            canon = tuple(assign[j]["rgs"] for j in range(len(order)))
            canonical_solutions.add(canon)
            cost = _cost_from_assign(comp, assign, order)
            key = (cost["total_classes_root_edges"],
                   cost["total_communication_bit_ceiling"],
                   cost["max_edge_classes"], canon)
            if best_key is None or key < best_key:
                best_key = key
                best_assign = list(assign)
                best_cost = cost
            return
        for cand in domains[i]:
            assign[i] = cand
            ok = True
            for c in by_depth.get(i, []):
                if not c["check"](assign):
                    ok = False
                    break
            if not ok:
                search["pruned_branches"] += 1
                continue
            dfs(i + 1)
        assign[i] = None

    # Constraint with max_pos == -1 (no inputs) must be checked at root.
    root_constraints = by_depth.get(-1, [])
    if root_constraints:
        for c in root_constraints:
            if not c["check"]([]):
                search["pruned_branches"] += 1
                return _negative_result(net, comp, order, domains, total_space,
                                        search, run_plain_check)
    dfs(0)
    if best_assign is None:
        return _negative_result(net, comp, order, domains, total_space,
                                search, run_plain_check)
    witness = _build_witness(net, comp, order, best_assign)
    verification = verify_witness(net, witness)
    if not verification["passed"]:
        raise AssertionError("internal witness verification failed: %s"
                             % verification["errors"])
    cost = {k: v for k, v in best_cost.items() if not k.startswith("_")}
    result = {
        "feasible": True,
        "witness": witness,
        "verification": verification,
        "best_relations": {g: list(best_assign[i]["rgs"])
                           for i, g in enumerate(order)},
        "min_cost": cost,
        "root_product": best_cost["_root_product"],
        "all_edges_product": best_cost["_all_edges_product"],
        "feasible_assignments": feasible_assignments,
        "solution_count": len(canonical_solutions),
        "search": search,
        "assignment_space": total_space,
        "group_order": list(order),
        "negative_certificate": None,
        "caps": {g: comp["eff_cap"][g] for g in comp["groups"]},
    }
    return result


def _negative_result(net, comp, order, domains, total_space, search,
                     run_plain_check):
    plain = (plain_product_feasible(net) if run_plain_check else
             {"executed": False, "reason": "disabled"})
    if plain.get("executed") and plain["feasible"]:
        raise AssertionError("negative certificate contradicted by plain check")
    cert = {
        "method": "exhaustive_normalized_message_function_enumeration",
        "exhausted": True,
        "domains": [
            {"group": g, "cap": comp["eff_cap"][g],
             "source_filtered_candidates": len(domains[i]),
             "all_normalized_candidates": len(generate_normalized_messages(comp["n"], comp["eff_cap"][g]))}
            for i, g in enumerate(order)
        ],
        "assignment_space_after_source_filter": total_space,
        "search": search,
        "normalization_lemma": (
            "Every finite message m: X -> A has a unique image-normalized "
            "representative onto {0,..,q-1} with the same kernel and class count; "
            "source/vertex/output factorization and caps depend only on kernels "
            "and class counts, hence enumerating surjective functions q<=cap is "
            "exhaustive up to alphabet renaming."
        ),
        "independent_plain_check": plain,
    }
    if plain.get("executed"):
        if plain["feasible_assignments"] != 0:
            raise AssertionError("plain check found feasible assignment for negative case")
    return {
        "feasible": False,
        "witness": None,
        "verification": None,
        "best_relations": None,
        "min_cost": None,
        "root_product": None,
        "all_edges_product": None,
        "feasible_assignments": 0,
        "solution_count": 0,
        "search": search,
        "assignment_space": total_space,
        "group_order": list(order),
        "negative_certificate": cert,
        "caps": {g: comp["eff_cap"][g] for g in comp["groups"]},
    }


# ---------------------------------------------------------------------------
# Metamorphic transformations
# ---------------------------------------------------------------------------

def relabel_network(net, perm):
    """Permute input domain X by perm[x]; every array a becomes a[perm[x]]."""
    n = net["n"]
    if sorted(perm) != list(range(n)):
        raise ValueError("perm must be a permutation of range(n)")
    out = deep_copy_network(net)
    for k, arr in out["boundary_inputs"].items():
        out["boundary_inputs"][k] = [arr[perm[x]] for x in range(n)]
    for o in out["outputs"]:
        o["F"] = [o["F"][perm[x]] for x in range(n)]
    return out


def add_unused_edge(net, edge_id="dummy", cap=2, available=None):
    out = deep_copy_network(net)
    ids = {e["id"] for e in out["edges"]}
    if edge_id in ids:
        raise ValueError("edge id exists")
    if available is None:
        name = _boundary_default(out)
        available = [] if name is None else [name]
    out["edges"].append({"id": edge_id, "cap": cap, "copy_of": None})
    out["sources"].append({"edge": edge_id, "available": list(available)})
    return out


def add_message_input(net, vertex_id, edge_id="extra_msg", cap=None,
                      available=None):
    """Add a new source message and include it in an internal vertex's inputs."""
    out = deep_copy_network(net)
    ids = {e["id"] for e in out["edges"]}
    if edge_id in ids:
        raise ValueError("edge id exists")
    if cap is None:
        cap = out["n"]
    if available is None:
        name = _boundary_default(out)
        available = [] if name is None else [name]
    out["edges"].append({"id": edge_id, "cap": cap, "copy_of": None})
    out["sources"].append({"edge": edge_id, "available": list(available)})
    found = False
    for v in out["vertices"]:
        if v["id"] == vertex_id:
            v["in"].append(edge_id)
            found = True
    if not found:
        raise ValueError("unknown vertex %s" % vertex_id)
    return out


def relax_caps(net, updates):
    out = deep_copy_network(net)
    for e in out["edges"]:
        if e["id"] in updates:
            e["cap"] = updates[e["id"]]
    return out


def add_output_constraint(net, output_id="extra_out", in_edges=None, F=None):
    out = deep_copy_network(net)
    if in_edges is None:
        in_edges = [out["edges"][0]["id"]]
    if F is None:
        F = list(range(out["n"]))
    out["outputs"].append({"id": output_id, "in": list(in_edges), "F": list(F)})
    return out


def strengthen_output(net, output_id, F):
    out = deep_copy_network(net)
    for o in out["outputs"]:
        if o["id"] == output_id:
            o["F"] = list(F)
            return out
    raise ValueError("unknown output %s" % output_id)


def add_fanout_copy(net, source_edge, copy_id="copy", cap=None,
                    redirect_consumers=False):
    """Add a zero-charge copy edge of source_edge (optionally redirect outputs)."""
    out = deep_copy_network(net)
    ids = {e["id"] for e in out["edges"]}
    if copy_id in ids:
        raise ValueError("copy id exists")
    if cap is None:
        for e in out["edges"]:
            if e["id"] == source_edge:
                cap = e["cap"]
    out["edges"].append({"id": copy_id, "cap": cap, "copy_of": source_edge})
    if redirect_consumers:
        for o in out["outputs"]:
            o["in"] = [copy_id if eid == source_edge else eid for eid in o["in"]]
        for v in out["vertices"]:
            v["in"] = [copy_id if eid == source_edge else eid for eid in v["in"]]
    return out


def required_min_input_classes(net, output_id):
    """Simple independent lower bound: class count of ker(F) for an output."""
    comp = compile_network(net)
    for o in comp["outputs"]:
        if o["id"] == output_id:
            return len(set(o["F"]))
    raise ValueError("unknown output")
