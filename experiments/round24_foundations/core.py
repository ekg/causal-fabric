"""Exact finite endogenous event/local-execution/causal-interface semantics.

The model has no primitive global clock.  A finite event structure supplies
events, a node label and declared direct causal dependencies.  Local pass counts
are derived positions along each node's local chain.  Causal order is the
reflexive-transitive closure of dependencies plus local-successor edges.
All computations use exact ints/bools and stdlib only.
"""
from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Sequence, Set, Tuple

CAPS = {
    "max_refinement_chain": 4,
    "residual_continuation_cap": 3,
    "dags_on_4_events_natural_order": 64,
    "natural_order_dag_representatives_up_to_4": 75,
    "all_labelled_dags_up_to_4": 572,
    "relations_distinguished": 6,
}


def transitive_closure(n: int, edges: Iterable[Tuple[int, int]]) -> Set[Tuple[int, int]]:
    reach = {(a, b) for a, b in edges if a != b}
    changed = True
    while changed:
        changed = False
        new = set(reach)
        for a, b in reach:
            for c, d in reach:
                if b == c and (a, d) not in new and a != d:
                    new.add((a, d))
                    changed = True
        reach = new
    return reach


def closure_reflexive(n: int, edges: Iterable[Tuple[int, int]]) -> Set[Tuple[int, int]]:
    reach = transitive_closure(n, edges)
    reach |= {(i, i) for i in range(n)}
    return reach


def validate_poset(n: int, edges: Iterable[Tuple[int, int]]) -> dict:
    raw = set(edges)
    reach = transitive_closure(n, raw)
    irreflexive = all((i, i) not in reach for i in range(n))
    transitive = all((a, c) in reach for a, b in reach for b2, c in reach if b == b2)
    antisym = all((b, a) not in reach for a, b in reach)
    return {
        "n": n,
        "irreflexive": irreflexive,
        "transitive": transitive,
        "antisymmetric": antisym,
        "ok": irreflexive and transitive and antisym,
        "reach": reach,
    }


def causal_downsets(n: int, strict_edges: Iterable[Tuple[int, int]]) -> List[frozenset]:
    reach = transitive_closure(n, strict_edges)
    preds = {i: {a for a, b in reach if b == i} for i in range(n)}
    cuts = []
    for mask in range(1 << n):
        S = frozenset(i for i in range(n) if (mask >> i) & 1)
        if all(preds[i] <= set(S) for i in S):
            cuts.append(S)
    return cuts


def frontier(n: int, strict_edges: Iterable[Tuple[int, int]], cut: frozenset) -> frozenset:
    """Maximal elements of a downset in the causal order (an antichain)."""
    reach = transitive_closure(n, strict_edges)
    return frozenset(e for e in cut if not any((e, f) in reach and f in cut for f in range(n)))


def boundary_sources(n: int, direct_edges: Iterable[Tuple[int, int]], cut: frozenset) -> frozenset:
    """Events in cut with at least one direct edge to outside cut."""
    edges = set(direct_edges)
    return frozenset(a for a, b in edges if a in cut and b not in cut)


def cut_checks_exhaustive(max_n: int = 4) -> dict:
    """Check cut/maximal-frontier/boundary laws on all labelled DAGs up to n=4."""
    checked = 0
    failures = []
    boundary_antichain_failures = []
    chain_checks = []
    for n in range(1, max_n + 1):
        possible = [(i, j) for i in range(n) for j in range(n) if i != j]
        for bits in range(1 << len(possible)):
            edges = [possible[k] for k in range(len(possible)) if (bits >> k) & 1]
            val = validate_poset(n, edges)
            if not val["ok"]:
                # non-DAG directed subgraphs are skipped; only labelled DAGs are counted
                continue
            reach = val["reach"]
            cuts = causal_downsets(n, edges)
            cut_set = set(cuts)
            for C in cuts:
                F = frontier(n, edges, C)
                if any((a, b) in reach for a in F for b in F):
                    failures.append({"n": n, "edges": edges, "cut": sorted(C), "reason": "frontier_not_antichain"})
                B = boundary_sources(n, edges, C)
                # boundary sources are precisely sources of direct cut-crossing edges
                expected = frozenset(a for a in C if any((a, b) in edges and b not in C for b in range(n)))
                if B != expected:
                    failures.append({"n": n, "edges": edges, "cut": sorted(C), "reason": "boundary_definition"})
                if any((a, b) in direct_reach for a in B for b in B
                       for direct_reach in [transitive_closure(n, edges)]):
                    if len(boundary_antichain_failures) < 5:
                        boundary_antichain_failures.append({"n": n, "edges": edges, "cut": sorted(C), "boundary": sorted(B)})
            # cuts closed under union/intersection
            for C1 in cuts:
                for C2 in cuts:
                    if C1 | C2 not in cut_set or C1 & C2 not in cut_set:
                        failures.append({"n": n, "edges": edges, "reason": "cut_lattice"})
            # on the canonical cover chain (consecutive successor edges), maximal frontier
            # equals crossing boundary sources at every nonempty proper prefix cut
            canonical_chain = [(i, i + 1) for i in range(n - 1)]
            if set(edges) == set(canonical_chain):
                for C in cuts:
                    if 0 < len(C) < n and frontier(n, edges, C) != boundary_sources(n, edges, C):
                        failures.append({"n": n, "edges": edges, "cut": sorted(C), "reason": "chain_frontier_boundary"})
                chain_checks.append(n)
            if frozenset() not in cut_set or frozenset(range(n)) not in cut_set:
                failures.append({"n": n, "edges": edges, "reason": "trivial_cut_missing"})
            checked += 1
    return {"ok": not failures and checked == CAPS["all_labelled_dags_up_to_4"] and bool(boundary_antichain_failures),
            "checked_dags": checked, "failures": failures[:8],
            "boundary_sources_not_antichain_witnesses": boundary_antichain_failures,
            "chain_posets_checked": sorted(set(chain_checks)),
            "law_note": "maximal frontier of any downset is an antichain; general causal-cut crossing boundary sources need not be an antichain, so interfaces must record boundary edges/traces rather than only maximal events; on total chains the two coincide.",
            "caps": CAPS}


def derive_local_pass_counts(events: Sequence[dict], local_successor: Set[Tuple[int, int]]) -> dict:
    """Derive local pass counts per node from local successor chains.

    `events` is a list of dicts with `id` and `node`.  local_successor edges must
    be acyclic per node, and each node's events must form a single chain (every
    pair comparable by transitive closure within the node).  No time field is an
    input: pass counts emerge from the chain.
    """
    ids = [e["id"] for e in events]
    nodes = {e["id"]: e["node"] for e in events}
    n = len(ids)
    idx = {eid: i for i, eid in enumerate(ids)}
    # validate local edges stay within node
    for a, b in local_successor:
        if nodes[a] != nodes[b]:
            return {"ok": False, "reason": "cross_node_local_edge"}
    reach = transitive_closure(n, [(idx[a], idx[b]) for a, b in local_successor])
    pass_count = {}
    for eid in ids:
        i = idx[eid]
        # ancestors within same node
        anc = [j for j in range(n) if (j, i) in reach and nodes[ids[j]] == nodes[eid]]
        pass_count[eid] = len(anc)
    by_node: Dict[str, List[Tuple[int, int]]] = {}
    for eid in ids:
        by_node.setdefault(nodes[eid], []).append((pass_count[eid], eid))
    chain_ok = True
    for node, vals in by_node.items():
        vals.sort()
        if [p for p, _ in vals] != list(range(len(vals))):
            chain_ok = False
        # pairwise comparable in local reach
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                a = idx[vals[i][1]]; b = idx[vals[j][1]]
                if (a, b) not in reach:
                    chain_ok = False
    return {"ok": chain_ok, "pass_count": pass_count,
            "nodes": {node: [eid for _, eid in sorted(vals)] for node, vals in by_node.items()}}


def relation_distinction_witness() -> dict:
    """Finite two-node event/table system separating six causal notions.

    Local deterministic functions on the DAG with direct edges
      0->1, 1->2, 2->3, 0->3, 3->4, 0->4:
      0: source a = x
      1: b = 1-a                 (depends on a)
      2: send m = b              (message output)
      3: r = m xor a             (locally depends on both m and a)
      4: c = a                   (locally depends on a, ignores r)
    Actual functional dependence is direct local table sensitivity of a child
    to each declared parent.  Counterfactual influence is total interventional
    propagation: override one event's output and recompute descendants.  The
    xor at event 3 makes event 0 counterfactually cancel out of event 3 even
    though event 3's local table depends on a and on m; event 0 still changes
    event 2 indirectly.  All six relation sets are pairwise distinct.
    """
    events = [
        {"id": 0, "node": "A", "kind": "transform", "outputs": "a=x"},
        {"id": 1, "node": "B", "kind": "transform", "outputs": "b=1-a"},
        {"id": 2, "node": "B", "kind": "send", "outputs": "m=b"},
        {"id": 3, "node": "A", "kind": "recv", "outputs": "r=m xor a"},
        {"id": 4, "node": "A", "kind": "transform", "outputs": "c=a"},
    ]
    parents = {0: [], 1: [0], 2: [1], 3: [2, 0], 4: [0, 3]}
    declared_edges = {(u, v) for v in range(5) for u in parents[v]}
    # direct local tables (exact, all boolean inputs)
    def table1(a): return 1 - a
    def table2(b): return b
    def table3(m, a): return m ^ a
    def table4(a, r): return a
    tables = {1: table1, 2: table2, 3: table3, 4: table4}
    causal_edges = set(declared_edges)
    reach = transitive_closure(5, causal_edges)
    # actual functional dependence: exists a parent assignment where toggling u changes v
    actual = set()
    for v in range(1, 5):
        ps = parents[v]
        for idx, u in enumerate(ps):
            other = [p for p in ps if p != u]
            import itertools
            dep = False
            for vals in itertools.product((0, 1), repeat=len(other)):
                base = dict(zip(other, vals))
                outs = []
                for uv in (0, 1):
                    args = []
                    for p in ps:
                        args.append(uv if p == u else base[p])
                    outs.append(tables[v](*args))
                if outs[0] != outs[1]:
                    dep = True
                    break
            if dep:
                actual.add((u, v))
    # baseline evaluation for source x and counterfactual intervention on one node
    def evaluate(x, override=None, override_val=None):
        vals = {}
        vals[0] = override_val if override == 0 else x
        vals[1] = table1(vals[0])
        vals[2] = table2(vals[1])
        vals[3] = table3(vals[2], vals[0])
        vals[4] = table4(vals[0], vals[3])
        if override is not None and override != 0:
            vals[override] = override_val
            # recompute descendants in topological order, respecting overridden node
            vals[1] = table1(vals[0]) if override != 1 else vals[1]
            vals[2] = table2(vals[1]) if override != 2 else vals[2]
            vals[3] = table3(vals[2], vals[0]) if override != 3 else vals[3]
            vals[4] = table4(vals[0], vals[3]) if override != 4 else vals[4]
        return vals
    counterfactual = set()
    for x in (0, 1):
        base = evaluate(x)
        for u in range(5):
            v0 = base[u]
            changed = evaluate(x, override=u, override_val=1 - v0)
            for v in range(5):
                if v != u and changed[v] != base[v]:
                    counterfactual.add((u, v))
    transmission = {(2, 3)}
    prerequisite = set(declared_edges)
    linear_extension = [0, 1, 2, 3, 4]
    observed_order = {(linear_extension[i], linear_extension[i + 1]) for i in range(4)}
    sets = {
        "potential_causal_reachability": reach,
        "actual_functional_dependence": actual,
        "message_transmission": transmission,
        "logical_prerequisite": prerequisite,
        "observed_order_adjacent_in_one_extension": observed_order,
        "counterfactual_influence": counterfactual,
    }
    distinct = len({frozenset(v) for v in sets.values()}) == 6
    ok = (distinct and (0, 1) in prerequisite and (0, 1) not in transmission
          and (2, 3) in transmission and (2, 3) in actual and (2, 3) in counterfactual
          and (3, 4) in prerequisite and (3, 4) not in actual and (3, 4) not in counterfactual
          and (0, 3) in actual and (0, 3) not in counterfactual
          and (0, 2) in counterfactual and (0, 2) not in actual
          and observed_order != reach)
    return {
        "ok": ok,
        "events": events,
        "direct_parents": {str(k): v for k, v in parents.items()},
        "causal_reach": sorted([list(e) for e in reach]),
        "relations": {k: sorted([list(e) for e in v]) for k, v in sets.items()},
        "counts": {k: len(v) for k, v in sets.items()},
        "pairwise_distinct_relation_sets": distinct,
        "note": "Actual functional dependence is direct local-table sensitivity. Counterfactual influence is total interventional propagation after overriding one event output: event 0 changes events 1,2,4 but cancels at event 3 via xor with local a, so (0,3) is actual but not counterfactual while (0,2)/(1,3) are counterfactual but not direct actual; event 4 ignores received r, so (3,4) is prerequisite/potential but neither actual nor counterfactual. Observed order is the adjacent trace order of one linear extension, not the causal partial order.",
    }


def run_outputs(step, state, inputs):
    out = []
    s = state
    for x in inputs:
        s, o = step(s, x)
        out.append(o)
    return tuple(out)


def residual_classes(step, states, alphabet, cap: int) -> dict:
    """Compute bounded Myhill-Nerode residual classes exactly (inputs length<=cap)."""
    words = [()]
    for L in range(1, cap + 1):
        words += list(product(alphabet, repeat=L))
    sigs = {}
    for s in states:
        sigs[s] = tuple(run_outputs(step, s, w) for w in words)
    classes = {}
    for s in states:
        classes.setdefault(sigs[s], []).append(s)
    reps = sorted(tuple(sorted(v)) for v in classes.values())
    # verify equivalence relation, extension congruence and distinguishability witness counts
    eq = [[sigs[s1] == sigs[s2] for s2 in states] for s1 in states]
    reflexive = all(eq[i][i] for i in range(len(states)))
    symmetric = all(eq[i][j] == eq[j][i] for i in range(len(states)) for j in range(len(states)))
    transitive = all((not (eq[i][j] and eq[j][k])) or eq[i][k]
                     for i in range(len(states)) for j in range(len(states)) for k in range(len(states)))
    # extension congruence: if equivalent at cap, then successors under any symbol equivalent at cap-1
    cong = True
    for s1 in states:
        for s2 in states:
            if eq[s1][s2]:
                for a in alphabet:
                    t1, _ = step(s1, a); t2, _ = step(s2, a)
                    if tuple(tuple(run_outputs(step, t1, w)) for w in words if len(w) <= cap - 1) != \
                       tuple(tuple(run_outputs(step, t2, w)) for w in words if len(w) <= cap - 1):
                        cong = False
    return {"ok": reflexive and symmetric and transitive and cong,
            "classes": reps, "class_count": len(reps), "states": list(states),
            "words_checked": len(words), "reflexive": reflexive,
            "symmetric": symmetric, "transitive": transitive,
            "extension_congruence": cong}


def residual_interface_example() -> dict:
    """Three-state deterministic transducer; residual quotient has 2 classes."""
    # states 0,1 equivalent: outputs 0 on input 0; state 2 distinguishes on empty? use output behavior
    # step returns (next_state, output)
    def step(s, x):
        if s == 0:
            return (1, x ^ 0)
        if s == 1:
            return (0, x ^ 0)
        return (2, x ^ 1)
    r = residual_classes(step, [0, 1, 2], [0, 1], cap=3)
    # causal region interface: hidden internal state 0 vs 1 residual-equivalent, state 2 not
    return {"ok": r["ok"] and r["class_count"] == 2 and r["classes"] == [(0, 1), (2,)],
            "residual": r,
            "region_note": "Histories ending in hidden states 0 and 1 have identical bounded observable behavior through boundary outputs; state 2 differs; residual quotient is the interface object."}


def refinement_check() -> dict:
    """Event subdivision: replace one event by a chain; preserve original reachability."""
    base_events = [{"id": i, "node": "A" if i < 2 else "B"} for i in range(4)]
    base_edges = {(0, 1), (1, 2), (2, 3)}
    base_reach = transitive_closure(4, base_edges)
    base_height = 4 if base_reach else 0  # chain 0<1<2<3 height 4
    rows = []
    ok = True
    for k in range(2, CAPS["max_refinement_chain"] + 1):
        # refine base event 1 into k events 10..10+k-1; map original events: 0->0,1->10,2->30,3->40
        # order: 0 < 10 < ... < 10+k-1 < 30 < 40
        m = {0: 0, 1: 10, 2: 30, 3: 40}
        ev_ids = [0, 30, 40] + [10 + i for i in range(k)]
        n_new = len(ev_ids)
        idx = {eid: i for i, eid in enumerate(ev_ids)}
        new_edges = set()
        chain = [0] + [10 + i for i in range(k)] + [30, 40]
        for a, b in zip(chain, chain[1:]):
            new_edges.add((idx[a], idx[b]))
        new_reach = transitive_closure(n_new, new_edges)
        # original reachability preserved under map
        old_to_new = {a: idx[m[a]] for a in range(4)}
        preserved = all(((a, b) in base_reach) == ((old_to_new[a], old_to_new[b]) in new_reach)
                        for a in range(4) for b in range(4) if a != b)
        new_height = len(chain)
        ok = ok and preserved and new_height == 3 + k
        rows.append({"k": k, "new_event_count": n_new, "new_height": new_height,
                     "preserves_original_reachability": preserved,
                     "old_height": base_height})
    return {"ok": ok and len({r["new_height"] for r in rows}) == len(rows),
            "base_height": base_height, "rows": rows,
            "note": "Raw height/event count is not refinement-invariant; causal reachability among declared primitive events and interface residuals are the invariant objects."}


def synchronous_recovery_check() -> dict:
    """A layered poset has a synchronous trace presentation; no global clock primitive is needed."""
    # diamond poset: 0 < 1, 0 < 2, 1 < 3, 2 < 3; level 0: {0}, level1:{1,2}, level2:{3}
    n = 4
    edges = {(0, 1), (0, 2), (1, 3), (2, 3)}
    reach = transitive_closure(n, edges)
    level = {0: 0, 1: 1, 2: 1, 3: 2}
    strict = all(level[a] < level[b] for a, b in reach)
    layers = {}
    for e, l in level.items(): layers.setdefault(l, []).append(e)
    # linear extensions: topological orders satisfying edges; count via brute force
    import itertools
    lin = []
    for p in itertools.permutations(range(n)):
        pos = {e: i for i, e in enumerate(p)}
        if all(pos[a] < pos[b] for a, b in reach):
            lin.append(p)
    # synchronous presentation derived from layers is one linear extension
    sync_order = tuple(sorted(range(n), key=lambda e: (level[e], e)))
    sync_valid = sync_order in lin
    # event 1 and 2 incomparable in causal order but occur together at level 1
    incomparable = (1, 2) not in reach and (2, 1) not in reach
    return {"ok": strict and sync_valid and incomparable and len(lin) >= 2,
            "strict_layering": strict, "layers": {str(k): sorted(v) for k, v in layers.items()},
            "linear_extensions": [list(p) for p in lin],
            "synchronous_presentation_valid": sync_valid,
            "incomparable_events": [[1, 2]],
            "note": "The layer index is a chosen rank/foliation; incomparable events share a layer without acquiring causal order."}


def build_all() -> dict:
    local = {
        "events": [
            {"id": 0, "node": "A"}, {"id": 1, "node": "A"},
            {"id": 2, "node": "B"}, {"id": 3, "node": "B"},
        ],
        "local_successor": {(0, 1), (2, 3)},
    }
    local_res = derive_local_pass_counts(local["events"], local["local_successor"])
    checks = {
        "causal_cut_frontier_exhaustive": cut_checks_exhaustive(4),
        "relation_distinction_witness": relation_distinction_witness(),
        "local_pass_counts_derived_no_clock": {
            "ok": local_res["ok"] and local_res["pass_count"] == {0: 0, 1: 1, 2: 0, 3: 1},
            "row": local_res,
        },
        "residual_interface_quotient": residual_interface_example(),
        "refinement_invariance_and_noninvariance": refinement_check(),
        "synchronous_layered_recovery": synchronous_recovery_check(),
    }
    passed = sum(1 for v in checks.values() if v["ok"])
    return {
        "checks": checks,
        "summary": {"check_count": len(checks), "checks_passed": passed,
                    "failed_checks": [k for k, v in checks.items() if not v["ok"]]},
    }
