"""Run the Lane-E cumulative-organization study and write exact artifacts."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.spontaneous_organization.lanes.e_cumulative import model  # noqa: E402
from experiments.spontaneous_organization.lanes.e_cumulative.build_study import build_study  # noqa: E402


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _event_dict(ev: model.Event) -> Dict[str, object]:
    return {
        "kind": ev.kind,
        "target": ev.target,
        "written": ev.written,
        "neighbor": ev.neighbor,
        "source_type": ev.source_type,
        "next_state": list(ev.state),
    }


def _trajectory(
    name: str,
    n: int,
    K: int,
    mode: str,
    start: tuple,
    goal_predicate,
    note: str,
) -> Dict[str, object]:
    dist, goal, path = model.shortest_to_predicate(start, goal_predicate, n, K, mode)
    states = [list(start)]
    for ev in path:
        states.append(list(ev.state))
    return {
        "name": name,
        "n": n,
        "K": K,
        "mode": mode,
        "note": note,
        "start": list(start),
        "goal": list(goal) if goal is not None else None,
        "distance": dist,
        "events": [_event_dict(ev) for ev in path],
        "states": states,
    }


def build_trajectories() -> Dict[str, object]:
    n, K = 6, 5
    s0 = (model.RAW,) * n
    chain3 = model.chain_state(3, n)
    trajectories: List[Dict[str, object]] = []

    trajectories.append(
        _trajectory(
            "cumulative_build_chain_3",
            n, K, "cumulative", s0,
            lambda s: s == chain3,
            "seed type 1 then lift along path to accumulate types 1,2,3",
        )
    )
    trajectories.append(
        _trajectory(
            "cumulative_build_chain_4",
            n, K, "cumulative", s0,
            lambda s: s == model.chain_state(4, n),
            "extend accumulated chain with one more lift",
        )
    )
    trajectories.append(
        _trajectory(
            "cumulative_workspace_dead_end_all_type1",
            n, K, "cumulative", s0,
            lambda s: s == (1,) * n,
            "seeding every site fills the workspace; no constructive event remains",
        )
    )
    trajectories.append(
        _trajectory(
            "replication_copies_3",
            n, K, "replication", s0,
            lambda s: s == model.copies_state(3, n),
            "copy type 1; multiplicity grows but type repertoire stays {1}",
        )
    )
    trajectories.append(
        _trajectory(
            "differentiation_three_independent_types",
            n, K, "differentiation", s0,
            lambda s: s == (1, 2, 3, 0, 0, 0),
            "independent seeding of three distinct types with no cross-type enabling",
        )
    )
    ret_state = (4, 0, 0, 0, 0, 0)
    trajectories.append(
        _trajectory(
            "retention_ablation_single_type_4",
            n, K, "retention_ablation", s0,
            lambda s: s == ret_state,
            "burn-lift walk leaves a single retained type 4; catalysts consumed",
        )
    )
    ret_breadth_state = (1, 0, 4, 2, 0, 3)
    trajectories.append(
        _trajectory(
            "retention_ablation_breadth_1_to_4",
            n, K, "retention_ablation", s0,
            lambda s: s == ret_breadth_state,
            "minimum-event retention-ablation state containing types 1,2,3,4 (cost 10)",
        )
    )
    # Damage and exact repair on the canonical cumulative chain.
    dis = list(chain3)
    dis[1] = model.RAW
    disrupted = tuple(dis)
    repair_dist, repair_goal, repair_path = model.shortest_to_predicate(
        disrupted, lambda s: s == chain3, n, K, "cumulative"
    )
    trajectories.append(
        {
            "name": "cumulative_single_disruption_repair_chain_3",
            "n": n,
            "K": K,
            "mode": "cumulative",
            "note": "disrupt site 1 (type 2), then one lift restores exact chain",
            "start": list(chain3),
            "disruption": {"site": 1, "lost_type": 2, "after": list(disrupted)},
            "goal": list(repair_goal) if repair_goal else None,
            "distance": repair_dist,
            "events": [_event_dict(ev) for ev in repair_path],
            "states": [list(disrupted)] + [list(ev.state) for ev in repair_path],
        }
    )
    trajectories.append(
        _trajectory(
            "open_family_d4_chain_then_novelty",
            n, K, "cumulative", s0,
            lambda s: s == (1, 2, 3, 4, 5, 0),
            "d=4 family: path passes through chain 1..4 then one lift produces type 5",
        )
    )
    return {
        "schema": "spontaneous_organization_lane_e_trajectories_v1",
        "trajectories": trajectories,
    }


def main() -> None:
    result = build_study()
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    results_blob = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    (data / "results.json").write_bytes(results_blob)

    traj = build_trajectories()
    traj_blob = (json.dumps(traj, sort_keys=True, indent=2) + "\n").encode()
    (data / "trajectories.json").write_bytes(traj_blob)

    source_files = sorted(
        p.name
        for p in HERE.iterdir()
        if p.is_file() and p.name != "manifest.json"
    )
    source_hashes = {}
    for rel in source_files:
        p = HERE / rel
        if p.exists():
            source_hashes[rel] = sha256_bytes(p.read_bytes())

    manifest = {
        "lane": "E_cumulative",
        "team": "team1",
        "program": "spontaneous_organization",
        "schema": result["schema"],
        "command": "python3 -m experiments.spontaneous_organization.lanes.e_cumulative.run_all",
        "test_command": "python3 -m pytest -q experiments/spontaneous_organization/lanes/e_cumulative",
        "verify_command": "python3 experiments/spontaneous_organization/lanes/e_cumulative/verify_e_cumulative.py",
        "visualize_command": "python3 experiments/spontaneous_organization/lanes/e_cumulative/visualize.py --check",
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(results_blob),
        "results_bytes": len(results_blob),
        "trajectories_file": "data/trajectories.json",
        "trajectories_sha256": sha256_bytes(traj_blob),
        "trajectories_bytes": len(traj_blob),
        "source_sha256": source_hashes,
        "signature_phenomena": list(result["signatures"].keys()),
        "counterexample_count": len(result["counterexamples"]),
        "claim_count": len(result["claims"]),
        "literature_anchor_count": len(result["literature_anchors"]),
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    print(
        json.dumps(
            {
                "lane": "E_cumulative",
                "results_sha256": manifest["results_sha256"],
                "signatures": manifest["signature_phenomena"],
                "counterexamples": manifest["counterexample_count"],
                "claims": manifest["claim_count"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
