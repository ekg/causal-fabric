"""Public observer for the Wave-4 R4 blinded reconstruction experiment (no port order).

Receives ONLY the serialized public fabric
(`format`, `events` with anonymous `id`, binary `label`, and `preds` as an
anonymous unordered set serialized as a list whose order carries no meaning).
The observer has no access to the generator, ground truth, rule/family names,
coordinates, timestamps, ranks or port roles.  Every key it forms sorts its
predecessor/successor labels first, so outputs are invariant under id
permutation, event-list reordering and independent preds-list shuffling.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# graph utilities (order-free)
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


def _conflict_free_fraction(groups: Dict[tuple, tuple]) -> float:
    total = 0
    clean = 0
    for key, (cnt, outs) in groups.items():
        total += cnt
        if len(outs) == 1:
            clean += cnt
    return (clean / total if total else 0.0)


def _multiset_determinism(labels: List[int], preds: List[List[int]]) -> float:
    """Fraction of non-initial events whose output is a single-valued function
    of (predecessor count, sorted predecessor labels).  Order-free."""
    groups: Dict[tuple, list] = {}
    for v, ps in enumerate(preds):
        if not ps:
            continue
        key = (len(ps),) + tuple(sorted(labels[p] for p in ps))
        if key not in groups:
            groups[key] = [0, set()]
        groups[key][0] += 1
        groups[key][1].add(labels[v])
    return _conflict_free_fraction({k: (v[0], v[1]) for k, v in groups.items()})


def _multiset_reverse_determinism(labels: List[int], succs: List[List[int]]) -> float:
    """Fraction of events whose label is a single-valued function of
    (successor count, sorted successor labels).  Order-free; no supplied
    successor ordering exists under anonymous ports."""
    groups: Dict[tuple, list] = {}
    any_rev = False
    for u, ss in enumerate(succs):
        if not ss:
            continue
        any_rev = True
        key = (len(ss),) + tuple(sorted(labels[w] for w in ss))
        if key not in groups:
            groups[key] = [0, set()]
        groups[key][0] += 1
        groups[key][1].add(labels[u])
    if not any_rev:
        return 0.0
    return _conflict_free_fraction({k: (v[0], v[1]) for k, v in groups.items()})


# ---------------------------------------------------------------------------
# symmetric-function arity estimator
# ---------------------------------------------------------------------------

def _symmetric_function_consistent(observed: Dict[int, int], k: int) -> bool:
    """True iff some symmetric Boolean function on k anonymous bits agrees with
    every realized (count of 1s -> output) pair."""
    for table in range(1 << (k + 1)):
        if all(((table >> cnt) & 1) == out for cnt, out in observed.items()):
            # non-constant requirement handled by caller (constant => arity 0)
            return True
    return False


def _estimate_arity(labels: List[int], preds: List[List[int]]) -> Optional[int]:
    """Minimal k in {1,2,3} admitting a consistent symmetric function of the
    anonymous predecessor multiset.  Returns None if no symmetric function is
    consistent (unresolved: encoding cannot represent a deterministic
    anonymous-port rule for the realized transitions)."""
    non_initial = [v for v in range(len(preds)) if preds[v]]
    if not non_initial:
        return None
    if len({labels[v] for v in non_initial}) == 1:
        return 0
    for k in (1, 2, 3):
        eligible = [v for v in non_initial if len(preds[v]) == k]
        if len(eligible) < 8:
            continue
        # require that all non-initial events with this degree are considered,
        # and that the realized orbit visits >= 2 distinct count classes
        if sum(1 for v in non_initial if len(preds[v]) == k) != len(eligible):
            continue
        observed: Dict[int, int] = {}
        conflict = False
        for v in eligible:
            cnt = sum(labels[p] for p in preds[v])
            if cnt in observed and observed[cnt] != labels[v]:
                conflict = True
                break
            observed[cnt] = labels[v]
        if conflict or len(observed) < 2:
            continue
        if _symmetric_function_consistent(observed, k):
            return k
    return None


def _object_features(labels: List[int], adj: List[set], ranks: List[int], n: int):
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

    det_fwd = _multiset_determinism(labels, preds)
    det_rev = _multiset_reverse_determinism(labels, succs)
    arity_est = _estimate_arity(labels, preds)
    obj = _object_features(labels, adj, ranks, n)

    # pre-registered dimension decision list (unchanged from R2)
    if cycle_rank == 0 and max_out >= 2:
        dim_est = "branching"
    elif len(comps) > 1 and max_undeg <= 2:
        dim_est = "0+1"
    elif det_fwd < 0.5:
        dim_est = "none"
    else:
        dim_est = "1+1"

    # pre-registered arrow decision list (unchanged thresholds)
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
