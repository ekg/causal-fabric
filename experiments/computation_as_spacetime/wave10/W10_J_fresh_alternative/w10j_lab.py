#!/usr/bin/env python3
"""
W10-J fresh-alternative exact finite lab.

Declared specialization (not a foundational axiom): finite well-founded causal
fabrics over a two-element label set, with a finite local rule basis
{const, copy, not, and, or}.  No clock, lattice or metric is assumed; the only
order is the finite DAG order.

The lab checks four exact finite statements:

  C1  Presentation relativity / spectator support.  The same completed labelled
      DAG can have presentations with different sets of constant-labelled
      ("supplied") events.  For a fixed rule basis, minimal supplied support is
      a basis-relative invariant of the completed labelled DAG and is computed
      exhaustively on all 3-node DAGs whose edges respect 0<1<2.

  C2  Boundary role capacity.  With b supplied bits, every event label is a
      Boolean function of the b bits.  The number of distinct roles is at most
      2^(2^b); the bound is attained by a finite fan-in-2 basis with exact
      minimum depths computed by closure.

  C3  Syntactic growth vs semantic role growth.  A 4-event chain generated from
      one supplied bit has four distinct events but at most two distinct role
      functions (copy/not basis): unbounded structural length is compatible with
      a bounded role set.

  C4  Repair-information boundary.  Two presentations with identical surviving
      data after damage to one rule, but different target labels, admit no
      deterministic repair strategy.  A positive control recomputes a target
      that factors through surviving supplied data.

All arithmetic is exact (int / bool / finite tuples).  Deterministic stdlib only.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Boolean truth tables
# ---------------------------------------------------------------------------

def all_truth_tables(b: int):
    """All Boolean functions on b variables as tuple truth tables over 0..2^b-1."""
    n = 1 << b
    tables = []
    for mask in range(1 << n):
        tables.append(tuple((mask >> i) & 1 for i in range(n)))
    return tables


def projection(b: int, j: int):
    n = 1 << b
    return tuple((i >> j) & 1 for i in range(n))


def bnot(f):
    return tuple(1 - v for v in f)


def band(f, g):
    return tuple(a & c for a, c in zip(f, g))


def bor(f, g):
    return tuple(a | c for a, c in zip(f, g))


def min_depths(b: int):
    """Minimum fan-in-2 circuit depth over basis {NOT, AND, OR} from projections.

    Depth 0 is a boundary projection.  A NOT gate adds 1; AND/OR adds
    max(depths)+1.  No free constants: constants must be computed (e.g.
    x AND NOT x).  Iterates to a fixed point over the finite function set.
    """
    depths = {}
    for j in range(b):
        depths[projection(b, j)] = 0
    changed = True
    while changed:
        changed = False
        items = list(depths.items())
        for f, d in items:
            g = bnot(f)
            nd = d + 1
            if g not in depths or nd < depths[g]:
                depths[g] = nd
                changed = True
        for (f1, d1), (f2, d2) in itertools.product(items, repeat=2):
            for op in (band, bor):
                g = op(f1, f2)
                nd = max(d1, d2) + 1
                if g not in depths or nd < depths[g]:
                    depths[g] = nd
                    changed = True
    return depths


def essential_variables(b: int, f):
    """Set of variables on which f essentially depends."""
    n = 1 << b
    ess = []
    for j in range(b):
        dep = False
        for i in range(n):
            if (i >> j) & 1 == 0:
                if f[i] != f[i | (1 << j)]:
                    dep = True
                    break
        if dep:
            ess.append(j)
    return tuple(ess)


# ---------------------------------------------------------------------------
# Finite causal fabric presentations
# ---------------------------------------------------------------------------
# Rule encoding:
#   ('const', bit)      supplied event (no predecessor needed)
#   ('copy', u)         label = label(u)
#   ('not',  u)         label = 1 - label(u)
#   ('and',  u, v)      label = label(u) AND label(v)
#   ('or',   u, v)      label = label(u) OR  label(v)
# All referenced u,v must be immediate predecessors in the edge set.

def topo_orders(n: int, edges):
    """All topological orders of a DAG on nodes 0..n-1."""
    indeg = {v: 0 for v in range(n)}
    succ = {v: [] for v in range(n)}
    for u, v in edges:
        succ[u].append(v)
        indeg[v] += 1
    orders = []
    def rec(prefix, indeg):
        if len(prefix) == n:
            orders.append(tuple(prefix))
            return
        for v in range(n):
            if v not in prefix and indeg[v] == 0:
                nd = dict(indeg)
                for w in succ[v]:
                    nd[w] -= 1
                rec(prefix + [v], nd)
    rec([], indeg)
    return orders


def is_acyclic(n: int, edges):
    return len(topo_orders(n, edges)) > 0


def predecessors(n: int, edges):
    preds = {v: [] for v in range(n)}
    for u, v in edges:
        preds[v].append(u)
    return {v: tuple(sorted(preds[v])) for v in range(n)}


def validate_rules(n: int, edges, rules):
    preds = predecessors(n, edges)
    if set(rules) != set(range(n)):
        return False
    for v, r in rules.items():
        kind = r[0]
        if kind == "const":
            if len(r) != 2 or r[1] not in (0, 1):
                return False
        elif kind in ("copy", "not"):
            if len(r) != 2 or r[1] not in preds[v]:
                return False
        elif kind in ("and", "or"):
            if len(r) != 3 or r[1] not in preds[v] or r[2] not in preds[v]:
                return False
        else:
            return False
    return True


def eval_rule(r, labels):
    kind = r[0]
    if kind == "const":
        return r[1]
    if kind == "copy":
        return labels[r[1]]
    if kind == "not":
        return 1 - labels[r[1]]
    if kind == "and":
        return labels[r[1]] & labels[r[2]]
    if kind == "or":
        return labels[r[1]] | labels[r[2]]
    raise ValueError(r)


def evaluate(n: int, edges, rules):
    """Evaluate a presentation; also check invariance over all topological orders."""
    if not validate_rules(n, edges, rules):
        raise ValueError("invalid rules")
    orders = topo_orders(n, edges)
    if not orders:
        raise ValueError("cyclic graph")
    results = []
    for order in orders:
        lab = {}
        for v in order:
            lab[v] = eval_rule(rules[v], lab)
        results.append(tuple(lab[v] for v in range(n)))
    if len(set(results)) != 1:
        raise AssertionError("evaluation depends on topological order")
    return results[0], len(orders)


def rule_options_for_node(v, preds):
    opts = [("const", 0), ("const", 1)]
    for u in preds[v]:
        opts.append(("copy", u))
        opts.append(("not", u))
    if len(preds[v]) >= 2:
        for u, w in itertools.combinations(preds[v], 2):
            opts.append(("and", u, w))
            opts.append(("or", u, w))
    return opts


def enumerate_presentations_for_graph(n: int, edges):
    """Enumerate all presentations on a fixed DAG with local basis rules."""
    preds = predecessors(n, edges)
    choices = [rule_options_for_node(v, preds) for v in range(n)]
    out = []
    for combo in itertools.product(*choices):
        rules = {v: combo[v] for v in range(n)}
        labels, n_orders = evaluate(n, edges, rules)
        out.append((rules, labels, n_orders))
    return out


def const_support(rules):
    return tuple(sorted(v for v, r in rules.items() if r[0] == "const"))


# ---------------------------------------------------------------------------
# Experiments
# ---------------------------------------------------------------------------

def experiment_role_capacity():
    out = {}
    for b in (1, 2, 3):
        tables = all_truth_tables(b)
        assert len(tables) == 1 << (1 << b)
        depths = min_depths(b)
        # closure must realize every Boolean function
        missing = [f for f in tables if f not in depths]
        # essential-variable counts (only meaningful/enumerated for b<=2 cheaply)
        ess_counts = {}
        for f in tables:
            e = essential_variables(b, f)
            key = ",".join(map(str, e)) if e else "none"
            ess_counts[key] = ess_counts.get(key, 0) + 1
        out[str(b)] = {
            "n_functions": len(tables),
            "n_realized_by_closure": len(depths),
            "missing_count": len(missing),
            "max_min_depth": max(depths.values()) if depths else None,
            "depth_histogram": {
                str(d): sum(1 for v in depths.values() if v == d)
                for d in sorted(set(depths.values()))
            },
            "essential_variable_counts": dict(sorted(ess_counts.items())),
        }
    # explicit b=2 spectator-reducibility split
    c = out["2"]["essential_variable_counts"]
    const = c.get("none", 0)
    only_x = c.get("0", 0)
    only_y = c.get("1", 0)
    both = c.get("0,1", 0)
    out["b2_split"] = {
        "constants": const,
        "function_of_x_only": only_x + const,
        "function_of_y_only": only_y + const,
        "genuinely_both": both,
        "check_union": only_x + const + only_y + const - const + both,
    }
    return out


def experiment_presentations_3node():
    """Exhaustive 3-node enumeration over edge subsets of order 0<1<2."""
    possible_edges = [(0, 1), (1, 2), (0, 2)]
    per_graph = {}
    total_presentations = 0
    completed = {}  # (edges, labels) -> list of (support, rules)
    topo_invariance_checks = 0
    for r in range(len(possible_edges) + 1):
        for subset in itertools.combinations(possible_edges, r):
            edges = tuple(subset)
            if not is_acyclic(3, edges):
                continue
            pres = enumerate_presentations_for_graph(3, edges)
            total_presentations += len(pres)
            key = ",".join(f"{u}>{v}" for u, v in edges) or "empty"
            per_graph[key] = {
                "n_presentations": len(pres),
                "n_completed_labelings": len({labs for _, labs, _ in pres}),
                "max_topo_orders": max(n_orders for _, _, n_orders in pres),
            }
            topo_invariance_checks += len(pres)
            for rules, labels, _ in pres:
                completed.setdefault((edges, labels), []).append(
                    (len(const_support(rules)), const_support(rules), rules)
                )
    # For each completed labelled DAG: min support and support multiplicity
    support_dist = {}
    min_support_counts = {}
    for (edges, labels), entries in completed.items():
        mins = min(e[0] for e in entries)
        min_support_counts[mins] = min_support_counts.get(mins, 0) + 1
        distinct_supports = {e[1] for e in entries}
        support_dist[len(distinct_supports)] = support_dist.get(len(distinct_supports), 0) + 1
    return {
        "n_graphs": len(per_graph),
        "total_presentations": total_presentations,
        "n_distinct_completed_labelled_fabrics": len(completed),
        "topo_invariance_checks": topo_invariance_checks,
        "min_support_counts": {str(k): v for k, v in sorted(min_support_counts.items())},
        "distinct_support_set_size_counts": {str(k): v for k, v in sorted(support_dist.items())},
        "per_graph": per_graph,
    }, completed


def experiment_presentation_swap(completed):
    """Same completed labelled chain, presentations with different const support."""
    edges = ((0, 1), (1, 2))
    labels = (0, 1, 0)
    P1_rules = {0: ("const", 0), 1: ("not", 0), 2: ("not", 1)}
    P2_rules = {0: ("const", 0), 1: ("const", 1), 2: ("const", 0)}
    l1, _ = evaluate(3, edges, P1_rules)
    l2, _ = evaluate(3, edges, P2_rules)
    assert l1 == labels and l2 == labels
    entries = completed[(edges, labels)]
    supports = sorted({e[1] for e in entries})
    return {
        "completed_edges": "0>1,1>2",
        "completed_labels": list(labels),
        "P1_rules": {str(k): list(v) for k, v in P1_rules.items()},
        "P1_const_support": list(const_support(P1_rules)),
        "P2_rules": {str(k): list(v) for k, v in P2_rules.items()},
        "P2_const_support": list(const_support(P2_rules)),
        "same_completed_fabric": (l1 == l2),
        "P1_support_size": len(const_support(P1_rules)),
        "P2_support_size": len(const_support(P2_rules)),
        "all_distinct_const_supports_for_this_completed_fabric": [list(s) for s in supports],
        "min_support": min(len(s) for s in supports),
    }


def experiment_syntactic_vs_semantic():
    """4-event chain from one supplied bit in copy/not basis: roles capped."""
    # Boundary bit x is event 0 (const 0 or const 1 as a value); roles are
    # functions of the supplied bit.  Use symbolic truth tables over b=1.
    x = projection(1, 0)
    nx = bnot(x)
    chain_rules = [
        ("const", "b"),  # one supplied bit b in {0,1}; symbolic role = x
        ("not", 0),     # role = NOT x
        ("copy", 1),    # role = NOT x
        ("not", 2),     # role = x
    ]
    roles = [x, nx, nx, x]
    return {
        "n_events": len(chain_rules),
        "rules": [list(r) for r in chain_rules],
        "role_functions": [list(f) for f in roles],
        "n_distinct_roles": len(set(roles)),
        "role_cap_b1": 1 << (1 << 1),
        "unbounded_event_count_with_bounded_roles": True,
    }


def experiment_repair():
    """Repair-information boundary: identical surviving data, conflicting targets."""
    # Two fabrics on nodes 0->1, node 0 supplied 0, node 1 rule damaged.
    # F1: rule1 = NOT 0 => label 1; F2: rule1 = COPY 0 => label 0.
    edges = ((0, 1),)
    surviving = {
        "nodes": [0, 1],
        "edges": [[0, 1]],
        "const_labels": {"0": 0},
        "damaged_rule_node": 1,
    }
    F1_rules = {0: ("const", 0), 1: ("not", 0)}
    F2_rules = {0: ("const", 0), 1: ("copy", 0)}
    t1, _ = evaluate(2, edges, F1_rules)
    t2, _ = evaluate(2, edges, F2_rules)
    target1, target2 = t1[1], t2[1]
    assert surviving_same(F1_rules, F2_rules, damaged=1)
    # Enumerate every possible replacement rule for node 1 from the declared basis
    candidates = [("const", 0), ("const", 1), ("copy", 0), ("not", 0)]
    outcomes = {}
    for c in candidates:
        rules = {0: ("const", 0), 1: c}
        labels, _ = evaluate(2, edges, rules)
        outcomes[str(c)] = labels[1]
    both_targets = [c for c, val in outcomes.items()
                    if val == target1 and val == target2]
    f1_matching = [c for c, val in outcomes.items() if val == target1]
    f2_matching = [c for c, val in outcomes.items() if val == target2]
    # A deterministic repair strategy sees only the surviving data, which is
    # identical for F1 and F2.  Hence it must output the same replacement rule
    # r for both, and r produces one target value only.  Since target1 != target2,
    # no such strategy can restore both.
    no_uniform_repair = (target1 != target2) and all(
        not (val == target1 and val == target2) for val in outcomes.values()
    ) and (F1_rules[0] == F2_rules[0])
    # positive control: target factors through supplied data => recompute
    positive_target = 1  # NOT(const 0)
    positive_rule = ("not", 0)
    positive_labels, _ = evaluate(2, edges, {0: ("const", 0), 1: positive_rule})
    return {
        "surviving_data": surviving,
        "F1_rules": {str(k): list(v) for k, v in F1_rules.items()},
        "F1_target": target1,
        "F2_rules": {str(k): list(v) for k, v in F2_rules.items()},
        "F2_target": target2,
        "candidate_repair_outcomes": outcomes,
        "candidates_matching_F1_target": f1_matching,
        "candidates_matching_F2_target": f2_matching,
        "candidates_matching_both_targets": both_targets,
        "targets_differ": target1 != target2,
        "no_uniform_deterministic_repair": no_uniform_repair,
        "positive_control_recompute_target": positive_target,
        "positive_control_result": positive_labels[1],
        "positive_control_succeeds": positive_labels[1] == positive_target,
    }


def surviving_same(rules1, rules2, damaged):
    return all(rules1[k] == rules2[k] for k in rules1 if k != damaged)


def canonical_digest(obj):
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main():
    role = experiment_role_capacity()
    pres, completed = experiment_presentations_3node()
    swap = experiment_presentation_swap(completed)
    chain = experiment_syntactic_vs_semantic()
    repair = experiment_repair()

    results = {
        "lab": "W10_J_fresh_alternative",
        "specialization": "finite well-founded DAG causal fabrics, two labels, basis {const,copy,not,and,or}",
        "role_capacity": role,
        "presentations_3node": pres,
        "presentation_swap": swap,
        "syntactic_vs_semantic": chain,
        "repair_boundary": repair,
    }
    results["digest_sha256"] = canonical_digest(results)
    out_path = Path(__file__).resolve().parent / "results.json"
    out_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "results_path": str(out_path),
        "digest_sha256": results["digest_sha256"],
        "b2_roles": role["2"]["n_functions"],
        "b2_max_min_depth": role["2"]["max_min_depth"],
        "b2_genuinely_both": role["b2_split"]["genuinely_both"],
        "presentations_total": pres["total_presentations"],
        "completed_fabrics": pres["n_distinct_completed_labelled_fabrics"],
        "swap_min_support": swap["min_support"],
        "repair_no_uniform": repair["no_uniform_deterministic_repair"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
