"""Stdlib-only observer for the Lane C diverse-rule discovery lab.

Reads ONLY public transition tables (no generator module, no rule/fabric names,
no evaluation labels) and discovers persistent organizations from exact finite
terminal strongly connected components.  Commits predictions before reveal.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _terminal_sccs(n_states: int, transitions: List[List[Any]], action_count: int) -> List[List[int]]:
    adj: List[List[int]] = [[] for _ in range(n_states)]
    for i in range(n_states):
        for a in range(action_count):
            j = transitions[i][a]
            if j is not None:
                adj[i].append(int(j))
    # Tarjan SCC (iterative-friendly recursion small n_states <= 64 here)
    index = 0
    indices = [-1] * n_states
    low = [0] * n_states
    stack: List[int] = []
    on = [False] * n_states
    comps: List[List[int]] = []

    def strongconnect(v: int) -> None:
        nonlocal index
        indices[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on[v] = True
        for w in adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                if low[w] < low[v]:
                    low[v] = low[w]
            elif on[w] and indices[w] < low[v]:
                low[v] = indices[w]
        if low[v] == indices[v]:
            comp: List[int] = []
            while True:
                w = stack.pop()
                on[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in range(n_states):
        if indices[v] == -1:
            strongconnect(v)
    comp_of = {}
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    terminal = []
    for ci, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if comp_of[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(comp)
    terminal.sort()
    return terminal


def discover_world(public_world: Dict[str, Any]) -> Dict[str, Any]:
    """Discover recurrent organizational structure from public transitions only."""
    states = [tuple(s) for s in public_world["states"]]
    transitions = public_world["transitions"]
    action_count = int(public_world["action_count"])
    init_idx = int(public_world["initial_index"])
    n_sites = len(states[0]) if states else 0
    initial_active = sum(int(v) for v in states[init_idx])
    terminal = _terminal_sccs(len(states), transitions, action_count)
    records = []
    for comp in terminal:
        comp_states = [states[i] for i in comp]
        core_sites = [s for s in range(n_sites) if all(int(st[s]) == 1 for st in comp_states)]
        union_sites = [s for s in range(n_sites) if any(int(st[s]) == 1 for st in comp_states)]
        counts = [sum(int(v) for v in st) for st in comp_states]
        records.append({
            "size": len(comp),
            "core_sites": core_sites,
            "union_sites": union_sites,
            "core_size": len(core_sites),
            "union_size": len(union_sites),
            "min_active": min(counts) if counts else 0,
            "max_active": max(counts) if counts else 0,
            "states": [list(st) for st in comp_states],
        })
    records.sort(key=lambda r: (-r["max_active"], -r["core_size"], -r["size"], r["states"]))
    persistent = any(r["core_size"] > 0 for r in records)
    generative = any(r["core_size"] > 0 and r["max_active"] > initial_active for r in records)
    witness = records[0] if records else None
    return {
        "terminal_scc_count": len(terminal),
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "initial_active": initial_active,
        "max_terminal_active": max((r["max_active"] for r in records), default=0),
        "max_terminal_core_size": max((r["core_size"] for r in records), default=0),
        "witness_terminal_scc": witness,
        "all_terminal_sccs": records,
    }


def observer_commit(public_dir: Path, out_dir: Path) -> Dict[str, Any]:
    """Read only public train/queries; commit discovery predictions before reveal."""
    out_dir.mkdir(parents=True, exist_ok=True)
    train = json.loads((public_dir / "train.json").read_text())
    queries = json.loads((public_dir / "queries.json").read_text())
    train_discovered = []
    for w in train["worlds"]:
        d = discover_world(w)
        train_discovered.append({"id": w["id"], **{k: d[k] for k in ("terminal_scc_count", "persistent_org", "generative", "max_terminal_active", "max_terminal_core_size")}})
    predictions = []
    for w in queries["worlds"]:
        d = discover_world(w)
        predictions.append({
            "id": w["id"],
            "persistent_org": d["persistent_org"],
            "generative": d["generative"],
            "terminal_scc_count": d["terminal_scc_count"],
            "max_terminal_active": d["max_terminal_active"],
            "max_terminal_core_size": d["max_terminal_core_size"],
            "witness_terminal_scc": d["witness_terminal_scc"],
        })
    commitment = {
        "protocol": "exact SCC/support discovery from public transitions only; terminal SCC core/max roles; no rule or fabric names supplied",
        "observer_module": "lab_observer_discovery.py",
        "train_world_count": len(train["worlds"]),
        "train_discovered": train_discovered,
    }
    (out_dir / "commitment.json").write_text(json.dumps(commitment, indent=2, sort_keys=True) + "\n")
    (out_dir / "predictions.json").write_text(json.dumps({"predictions": predictions}, indent=2, sort_keys=True) + "\n")
    return {
        "commitment_file": "commitment.json",
        "predictions_file": "predictions.json",
        "train_world_count": len(train["worlds"]),
        "query_world_count": len(predictions),
        "discovered_train_summary": {
            "persistent_count": sum(1 for p in train_discovered if p["persistent_org"]),
            "generative_count": sum(1 for p in train_discovered if p["generative"]),
        },
    }
