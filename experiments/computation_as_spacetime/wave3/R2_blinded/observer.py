"""Public observer for the Wave-3 R2 blinded experiment (frozen from L5).

The observer receives ONLY the serialized public fabric
(`format`, `events` with anonymous `id`, binary `label`, ordered `preds`).
It has no access to the generator, ground truth, rule/family names, coordinates,
timestamps or ranks.  All outputs are simple pre-registered features/decisions.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# graph utilities
# ---------------------------------------------------------------------------

def _index(public: dict):
    events = public["events"]
    n = len(events)
    labels = [0] * n
    preds: List[List[int]] = [[] for _ in range(n)]
    for e in events:
        v = e["id"]
        labels[v] = int(e["label"])
        preds[v] = [int(p) for p in e["preds"]]
    succs: List[List[int]] = [[] for _ in range(n)]
    for v in range(n):
        for p in preds[v]:
            succs[p].append(v)
    return n, labels, preds, succs


def _undirected_adj(n: int, preds: List[List[int]]) -> List[set]:
    adj = [set() for _ in range(n)]
    for v in range(n):
        for p in preds[v]:
            adj[v].add(p)
            adj[p].add(v)
    return adj


def _components(n: int, adj: List[set]) -> List[List[int]]:
    seen = [False] * n
    comps = []
    for s in range(n):
        if seen[s]:
            continue
        comp = []
        q = deque([s])
        seen[s] = True
        while q:
            u = q.popleft()
            comp.append(u)
            for w in adj[u]:
                if not seen[w]:
                    seen[w] = True
                    q.append(w)
        comps.append(comp)
    return comps


def _ranks(n: int, preds: List[List[int]]) -> List[int]:
    """Longest-path rank from sources (0 for events with no predecessors)."""
    ranks = [0] * n
    indeg = [len(p) for p in preds]
    succs = [[] for _ in range(n)]
    for v in range(n):
        for p in preds[v]:
            succs[p].append(v)
    q = deque([v for v in range(n) if indeg[v] == 0])
    while q:
        u = q.popleft()
        for v in succs[u]:
            if ranks[v] < ranks[u] + 1:
                ranks[v] = ranks[u] + 1
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return ranks


def _conflict_free_fraction(groups: Dict[tuple, tuple]) -> Tuple[float, int]:
    """Fraction of events in groups whose output label is single-valued.

    `groups` maps key -> (count, set_of_output_labels).
    """
    total = 0
    clean = 0
    for key, (cnt, outs) in groups.items():
        total += cnt
        if len(outs) == 1:
            clean += cnt
    return (clean / total if total else 0.0), total


def _ordered_determinism(labels: List[int], preds: List[List[int]]) -> float:
    groups: Dict[tuple, list] = {}
    for v, ps in enumerate(preds):
        if not ps:
            continue
        key = (len(ps), tuple(labels[p] for p in ps))
        if key not in groups:
            groups[key] = [0, set()]
        groups[key][0] += 1
        groups[key][1].add(labels[v])
    frac, total = _conflict_free_fraction({k: (v[0], v[1]) for k, v in groups.items()})
    return frac


# ---------------------------------------------------------------------------
# pre-registered features / decisions
# ---------------------------------------------------------------------------

def _estimate_arity(labels: List[int], preds: List[List[int]]) -> Optional[int]:
    non_initial = [v for v in range(len(preds)) if preds[v]]
    if not non_initial:
        return None
    if len({labels[v] for v in non_initial}) == 1:
        return 0
    import itertools
    for k in (1, 2, 3):
        for mask in itertools.combinations(range(3), k):
            eligible = [v for v in non_initial if len(preds[v]) > max(mask)]
            if len(eligible) < 8:
                continue
            groups: Dict[tuple, set] = {}
            for v in eligible:
                key = tuple(labels[preds[v][i]] for i in mask)
                groups.setdefault(key, set()).add(labels[v])
            if all(len(s) == 1 for s in groups.values()):
                return k
    return None


def _reverse_determinism(labels: List[int], preds: List[List[int]],
                         succs: List[List[int]], ranks: List[int],
                         n: int) -> float:
    """Best conflict-free fraction in the reversed orientation over a fixed set
    of global structural successor orderings (simple pre-registered conventions).

    Orderings may depend on the pair (source, successor); this permits
    recovering a structurally distinguished middle cover when one exists.
    """
    out_deg = [len(s) for s in succs]
    in_deg = [len(p) for p in preds]
    pred_sets = [set(p) for p in preds]
    pair_shared: Dict[Tuple[int, int], int] = {}
    for u in range(n):
        ss = succs[u]
        if len(ss) <= 1:
            for w in ss:
                pair_shared[(u, w)] = 0
            continue
        for w in ss:
            pair_shared[(u, w)] = sum(
                len(pred_sets[w] & pred_sets[z]) for z in ss if z != w)

    key_funcs = [
        lambda u, w: (w,),
        lambda u, w: (labels[w],),
        lambda u, w: (pair_shared[(u, w)], labels[w], out_deg[w], in_deg[w]),
        lambda u, w: (-pair_shared[(u, w)], labels[w], out_deg[w], in_deg[w]),
        lambda u, w: (out_deg[w], in_deg[w], labels[w], pair_shared[(u, w)]),
        lambda u, w: (in_deg[w], out_deg[w], labels[w], pair_shared[(u, w)]),
        lambda u, w: (ranks[w], labels[w], pair_shared[(u, w)], out_deg[w]),
    ]
    best = 0.0
    any_reverse_node = False
    for keyf in key_funcs:
        groups: Dict[tuple, list] = {}
        for u in range(n):
            ss = succs[u]
            if not ss:
                continue
            any_reverse_node = True
            ordered = sorted(ss, key=lambda w: keyf(u, w))
            key = (len(ss), tuple(labels[w] for w in ordered))
            if key not in groups:
                groups[key] = [0, set()]
            groups[key][0] += 1
            groups[key][1].add(labels[u])
        frac, _ = _conflict_free_fraction({k: (v[0], v[1]) for k, v in groups.items()})
        best = max(best, frac)
    if not any_reverse_node:
        return 0.0
    return best


def _object_features(labels: List[int], preds: List[List[int]],
                     adj: List[set], ranks: List[int], n: int):
    c1 = sum(labels)
    background = 1 if c1 > n - c1 else 0
    minority = [v for v in range(n) if labels[v] != background]
    frac = len(minority) / n if n else 0.0
    largest = 0
    largest_span = 0
    if minority:
        seen = set()
        min_set = set(minority)
        for s in minority:
            if s in seen:
                continue
            comp = []
            q = deque([s])
            seen.add(s)
            while q:
                u = q.popleft()
                comp.append(u)
                for w in adj[u]:
                    if w in min_set and w not in seen:
                        seen.add(w)
                        q.append(w)
            if len(comp) > largest:
                largest = len(comp)
                largest_span = len({ranks[v] for v in comp})
    est = bool(0 < frac <= 0.40 and largest >= 2 and largest_span >= 2)
    return {
        "background": background,
        "minority_fraction": round(frac, 4),
        "largest_minority_component": largest,
        "minority_rank_span": largest_span,
        "object_present_est": est,
    }


def observe(public: dict) -> dict:
    """Reconstruct features and predictions from a public unlabelled fabric."""
    n, labels, preds, succs = _index(public)
    adj = _undirected_adj(n, preds)
    comps = _components(n, adj)
    m = sum(len(p) for p in preds)
    cycle_rank = m - n + len(comps)
    ranks = _ranks(n, preds)
    height = max(ranks) if ranks else 0
    layer_widths: Dict[int, int] = defaultdict(int)
    for r in ranks:
        layer_widths[r] += 1
    max_width = max(layer_widths.values()) if layer_widths else 0
    max_out = max((len(s) for s in succs), default=0)
    max_undeg = max((len(a) for a in adj), default=0)

    det_fwd = _ordered_determinism(labels, preds)
    det_rev = _reverse_determinism(labels, preds, succs, ranks, n)
    arity_est = _estimate_arity(labels, preds)

    obj = _object_features(labels, preds, adj, ranks, n)

    # pre-registered dimension decision list
    if cycle_rank == 0 and max_out >= 2:
        dim_est = "branching"
    elif len(comps) > 1 and max_undeg <= 2:
        dim_est = "0+1"
    elif det_fwd < 0.5:
        dim_est = "none"
    else:
        dim_est = "1+1"

    # pre-registered arrow decision list
    if det_fwd >= 0.95:
        arrow_est = "ambiguous" if det_rev >= 0.95 else "directional"
    elif det_rev >= 0.95:
        arrow_est = "reversed"
    else:
        arrow_est = "none"

    return {
        "features": {
            "n_events": n,
            "n_edges": m,
            "n_components": len(comps),
            "cycle_rank": cycle_rank,
            "height": height,
            "max_layer_width": max_width,
            "max_out_degree": max_out,
            "max_undirected_degree": max_undeg,
            "determinism_forward": round(det_fwd, 4),
            "determinism_reverse": round(det_rev, 4),
            "minority_fraction": obj["minority_fraction"],
            "largest_minority_component": obj["largest_minority_component"],
            "minority_rank_span": obj["minority_rank_span"],
        },
        "predictions": {
            "effective_arity": arity_est,
            "object_present": obj["object_present_est"],
            "dimension": dim_est,
            "arrow": arrow_est,
        },
    }
