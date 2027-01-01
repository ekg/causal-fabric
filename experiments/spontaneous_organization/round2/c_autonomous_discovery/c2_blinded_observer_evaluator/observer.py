"""Blinded observer: public deterministic transition tables only.

This module is computed under the Round 2 C2 blinded protocol.  It reads only
three files from the public directory supplied on the command line:

    train.json
    queries.json
    measurement_schema.json

No provenance names, split factors, outcome values, or other files are read.
The observer computes generic transition-graph measurements, commits its query
predictions and a hash of those predictions, and exits.  Reveal happens only
after this commitment exists (enforced by the separate evaluator).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

PUBLIC_INPUTS = ("train.json", "queries.json", "measurement_schema.json")
PROTOCOL_VERSION = "r2c2-blinded-observer-v1"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _terminal_sccs(
    state_count: int, transitions: List[List[int]]
) -> List[List[int]]:
    """Exact terminal strongly connected components via Tarjan's algorithm."""
    adj: List[List[int]] = [sorted(set(int(j) for j in row)) for row in transitions]
    sys.setrecursionlimit(max(10000, state_count * 4 + 100))
    index = 0
    indices = [-1] * state_count
    low = [0] * state_count
    stack: List[int] = []
    on_stack = [False] * state_count
    comps: List[List[int]] = []

    def strongconnect(v: int) -> None:
        nonlocal index
        indices[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on_stack[v] = True
        for w in adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                if low[w] < low[v]:
                    low[v] = low[w]
            elif on_stack[w] and indices[w] < low[v]:
                low[v] = indices[w]
        if low[v] == indices[v]:
            comp: List[int] = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in range(state_count):
        if indices[v] == -1:
            strongconnect(v)
    comp_of: Dict[int, int] = {}
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    terminal: List[List[int]] = []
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
    terminal.sort(key=lambda c: (len(c), c))
    return terminal


def compute_generic_profile(world: Dict[str, Any]) -> Dict[str, Any]:
    """Compute all public-schema measurements from one public world table."""
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    state_count = len(states)
    if state_count == 0:
        raise ValueError("empty transition table")
    n_sites = len(states[0])
    action_count = int(world["action_count"])
    initial_index = int(world["initial_index"])
    initial_active = sum(states[initial_index])

    terminal = _terminal_sccs(state_count, transitions)
    records: List[Dict[str, Any]] = []
    for comp in terminal:
        comp_states = [states[i] for i in comp]
        core_sites = [j for j in range(n_sites) if all(s[j] == 1 for s in comp_states)]
        union_sites = [j for j in range(n_sites) if any(s[j] == 1 for s in comp_states)]
        active_counts = [sum(s) for s in comp_states]
        records.append(
            {
                "size": len(comp),
                "core_size": len(core_sites),
                "union_size": len(union_sites),
                "min_active": min(active_counts),
                "max_active": max(active_counts),
            }
        )
    records.sort(
        key=lambda r: (
            -r["max_active"],
            -r["core_size"],
            -r["size"],
            r["min_active"],
        )
    )
    max_core = max((r["core_size"] for r in records), default=0)
    max_union = max((r["union_size"] for r in records), default=0)
    max_active = max((r["max_active"] for r in records), default=0)
    min_active = min((r["min_active"] for r in records), default=0)
    persistent = any(r["core_size"] > 0 for r in records)
    generative = any(
        r["core_size"] > 0 and r["max_active"] > initial_active for r in records
    )
    recurrent_activity = any(r["max_active"] > 0 for r in records)
    if not recurrent_activity:
        org_class = "extinct"
    elif not persistent:
        org_class = "active_noncore"
    elif not generative:
        org_class = "persistent_static"
    else:
        org_class = "persistent_generative"
    signature = sorted(
        [r["size"], r["core_size"], r["union_size"], r["min_active"], r["max_active"]]
        for r in records
    )

    reachable_active = [sum(s) for s in states]
    change_counts: List[int] = []
    for a in range(action_count):
        changed = sum(1 for i in range(state_count) if transitions[i][a] != i)
        if changed > 0:
            change_counts.append(changed)
    change_counts.sort()
    distinct_successor_counts = [len(set(row)) for row in transitions]
    total_distinct = sum(distinct_successor_counts)
    diagnostic_features = {
        "n_sites": n_sites,
        "n_actions": action_count,
        "n_state_changing_actions": len(change_counts),
        "action_change_counts_sorted": change_counts,
        "max_reachable_active": max(reachable_active),
        "min_reachable_active": min(reachable_active),
        "total_distinct_successor_counts": total_distinct,
        "mean_distinct_successors": str(Fraction(total_distinct, state_count)),
    }

    return {
        "reachable_state_count": state_count,
        "terminal_scc_count": len(records),
        "max_terminal_state_count": max((r["size"] for r in records), default=0),
        "terminal_total_states": sum(r["size"] for r in records),
        "max_terminal_core_size": max_core,
        "max_terminal_union_support": max_union,
        "min_terminal_active": min_active,
        "max_terminal_active": max_active,
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "recurrent_activity": bool(recurrent_activity),
        "organization_class": org_class,
        "organization_signature": signature,
        "initial_active": initial_active,
        "diagnostic_features": diagnostic_features,
    }


def predict_query_world(world: Dict[str, Any]) -> Dict[str, Any]:
    profile = compute_generic_profile(world)
    out = {"id": world["id"]}
    out.update(profile)
    return out


def commit(public_dir: Path, out_dir: Path) -> Dict[str, Any]:
    """Read only public inputs, compute query predictions, write commitment."""
    out_dir.mkdir(parents=True, exist_ok=True)
    queries = json.loads((public_dir / "queries.json").read_text())
    schema = json.loads((public_dir / "measurement_schema.json").read_text())
    # train.json is part of the declared public input hash set; parse its count
    # only so a malformed/missing public corpus is caught without using outcomes.
    train = json.loads((public_dir / "train.json").read_text())
    if int(train.get("world_count", len(train.get("worlds", [])))) != len(
        train.get("worlds", [])
    ):
        raise ValueError("train world_count mismatch")

    target_names = [t["name"] for t in schema["targets"]]
    enum_targets = {
        t["name"]: t["values"]
        for t in schema["targets"]
        if t.get("kind") == "enum"
    }
    predictions = [predict_query_world(w) for w in queries["worlds"]]
    for pred in predictions:
        missing = [name for name in target_names if name not in pred]
        if missing:
            raise ValueError(f"missing required target fields: {missing}")
        for enum_name, allowed_values in enum_targets.items():
            if pred[enum_name] not in allowed_values:
                raise ValueError(
                    f"enum field {enum_name} got disallowed value {pred[enum_name]!r}"
                )
    predictions_doc = {
        "protocol_version": PROTOCOL_VERSION,
        "prediction_count": len(predictions),
        "predictions": predictions,
    }
    predictions_bytes = (json.dumps(predictions_doc, indent=2, sort_keys=True) + "\n").encode(
        "utf-8"
    )
    (out_dir / "predictions.json").write_bytes(predictions_bytes)
    predictions_sha256 = hashlib.sha256(predictions_bytes).hexdigest()
    public_input_hashes = {
        name: _sha256_file(public_dir / name) for name in PUBLIC_INPUTS
    }
    commitment = {
        "protocol_version": PROTOCOL_VERSION,
        "observer_module": "observer.py",
        "public_inputs_read": list(PUBLIC_INPUTS),
        "public_input_sha256": public_input_hashes,
        "prediction_count": len(predictions),
        "predictions_sha256": predictions_sha256,
        "target_names": target_names,
        "commitment_stage": "predictions written and hashed before outcome reveal",
    }
    (out_dir / "commitment.json").write_text(
        json.dumps(commitment, indent=2, sort_keys=True) + "\n"
    )
    return {
        "prediction_count": len(predictions),
        "predictions_sha256": predictions_sha256,
        "public_input_hashes": public_input_hashes,
        "commitment_file": "commitment.json",
        "predictions_file": "predictions.json",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Blinded observer for public transition tables.")
    parser.add_argument("--public-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    result = commit(Path(args.public_dir), Path(args.out_dir))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
