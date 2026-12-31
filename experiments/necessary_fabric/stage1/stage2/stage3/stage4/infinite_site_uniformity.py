"""Stage-4 infinite-site nonuniformity boundary: line repair budget grows with n."""
from __future__ import annotations
from collections import deque
from typing import Any, Dict, List, Tuple


def line_repair_world_min_cost(n: int) -> Dict[str, Any]:
    # n sites bits; events prop_i propagate active bit i -> i+1.
    # Initial (1,0,...,0) represents source preserved and target role damaged/off.
    start = 1  # bitmask site0
    target_bit = n - 1
    actions = [(i, i + 1) for i in range(n - 1)]
    dist = {start: 0}
    parent = {start: (None, None)}
    q = deque([start])
    while q:
        sig = q.popleft()
        d = dist[sig]
        if (sig >> target_bit) & 1:
            word = []
            cur = sig
            while parent[cur][0] is not None:
                prev, act = parent[cur]
                word.append(act)
                cur = prev
            word = list(reversed(word))
            return {
                "n": n,
                "target_role_site": target_bit,
                "min_repair_events": d,
                "min_repair_word": word,
                "formula_n_minus_1": d == n - 1,
            }
        for a, (src, dst) in enumerate(actions):
            if (sig >> src) & 1 and not ((sig >> dst) & 1):
                ns = sig | (1 << dst)
                if ns not in dist:
                    dist[ns] = d + 1
                    parent[ns] = (sig, a)
                    q.append(ns)
    raise RuntimeError("target unreachable")


def build_study() -> Dict[str, Any]:
    rows = [line_repair_world_min_cost(n) for n in range(2, 13)]
    return {
        "study": "infinite_site_uniform_repair_budget_nonuniformity",
        "line_repair_rows": rows,
        "formula": "minimum repair events = n-1 for line n sites (local propagation from preserved source site0 to damaged far role site n-1)",
        "no_uniform_budget_statement": "For every finite budget B, choose n=B+2; then min repair events = B+1 > B. Each finite-n world is recoverable, but there is no single finite uniform repair budget across the unbounded site family.",
        "all_n_resource_scope": "Stage-1 Lean one-site-write resource lower bounds quantify over arbitrary finite n and site value type Q (including unbounded local values); infinite/unbounded site sets do not admit those finite-state guarantees without extra uniformity assumptions.",
        "disposition": "Partial resolution/scoped: finite-n exact line costs and per-n recoverability; infinite-site uniform organization/resource theory remains open and requires explicit uniformity/finiteness assumptions.",
        "scope": "Exact finite line worlds n=2..12; parametric statement follows from local propagation length n-1; no claim about all infinite networks.",
    }
