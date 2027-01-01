"""Measurement sensitivity analysis for the Round 2 C2 pipeline.

Post-reveal measurement-side analysis: holds the public query transition tables
fixed and varies the operational definitions used to summarize them.  Reports
exact label-flip counts against the pre-registered primary definition so that
definitional choices are not mistaken for discovered properties.
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple

import evaluator


def _terminal_components(
    state_count: int, edges: List[List[int]]
) -> List[List[int]]:
    """Terminal SCCs using evaluator's Kosaraju implementation."""
    sccs = evaluator._scc_kosaraju(state_count, edges)
    comp_id = {}
    for ci, comp in enumerate(sccs):
        for v in comp:
            comp_id[v] = ci
    out = []
    for ci, comp in enumerate(sccs):
        closed = True
        for v in comp:
            for w in edges[v]:
                if comp_id[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            out.append(comp)
    return out


def _profile_at_horizon(world: Dict[str, Any], horizon: int) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    init_idx = int(world["initial_index"])
    m = len(states)
    depth = {init_idx: 0}
    q = deque([init_idx])
    while q:
        i = q.popleft()
        d = depth[i]
        if d >= horizon:
            continue
        for dest in transitions[i]:
            if dest not in depth:
                depth[dest] = d + 1
                q.append(dest)
    kept = sorted(depth)
    local = {old: new for new, old in enumerate(kept)}
    sub_states = [list(states[old]) for old in kept]
    sub_trans = []
    for old in kept:
        row = []
        for dest in transitions[old]:
            if dest in local:
                row.append(local[dest])
        sub_trans.append(row)
    fake_world = {
        "id": world["id"],
        "site_count": len(states[0]),
        "action_count": len(transitions[0]),
        "initial_index": local[init_idx],
        "states": sub_states,
        "transitions": sub_trans,
    }
    prof = evaluator.independent_profile(fake_world)
    prof["horizon"] = horizon
    prof["states_retained"] = len(kept)
    return prof


def _weight_projection(world: Dict[str, Any]) -> Dict[str, Any]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = world["transitions"]
    weights = [sum(s) for s in states]
    reachable_weights = sorted(set(weights))
    widx = {w: i for i, w in enumerate(reachable_weights)}
    edges_sets = [set() for _ in reachable_weights]
    for i, s in enumerate(states):
        wfrom = widx[weights[i]]
        for a in range(len(transitions[i])):
            dest = transitions[i][a]
            edges_sets[wfrom].add(widx[weights[dest]])
    edges = [sorted(s) for s in edges_sets]
    terms = _terminal_components(len(reachable_weights), edges)
    term_weights = sorted({reachable_weights[v] for comp in terms for v in comp})
    return {
        "reachable_weights": reachable_weights,
        "terminal_weight_components": [
            sorted(reachable_weights[v] for v in comp) for comp in terms
        ],
        "terminal_weights": term_weights,
        "lumped_activity": any(w > 0 for w in term_weights),
        "lumped_terminal_has_positive": any(w > 0 for w in term_weights),
        "lumped_terminal_only_positive": bool(term_weights)
        and all(w > 0 for w in term_weights),
        "lumped_absorbing_zero": any(w == 0 for w in term_weights),
    }


def _flip_summary(
    base: List[bool], variant: List[bool], ids: List[str], names: List[str] | None = None
) -> Dict[str, Any]:
    flips = []
    for i, (b, v) in enumerate(zip(base, variant)):
        if b != v:
            entry = {"id": ids[i], "base": b, "variant": v}
            if names is not None:
                entry["name"] = names[i]
            flips.append(entry)
    return {
        "agreement_count": sum(1 for b, v in zip(base, variant) if b == v),
        "total": len(base),
        "flip_count": len(flips),
        "false_to_true": sum(1 for f in flips if not f["base"] and f["variant"]),
        "true_to_false": sum(1 for f in flips if f["base"] and not f["variant"]),
        "examples": flips[:8],
    }


def run_sensitivity(data_dir: Path) -> Dict[str, Any]:
    public_dir = data_dir / "public"
    query_doc = json.loads((public_dir / "queries.json").read_text())
    private = json.loads((data_dir / "private" / "truth.json").read_text())
    truth_rows = private["provenance"]["truth_records"]
    query_truth = {r["id"]: r for r in truth_rows if r["split"] == "query"}

    worlds = query_doc["worlds"]
    ids = [w["id"] for w in worlds]
    base_profiles = [evaluator.independent_profile(w) for w in worlds]
    for i, w in enumerate(worlds):
        stored = query_truth[w["id"]]["truth"]
        common = set(base_profiles[i]) & set(stored)
        if any(base_profiles[i][k] != stored[k] for k in common):
            raise RuntimeError("base profile mismatch with stored truth")

    terminal_records = [
        query_truth[w["id"]]["truth_terminal_records"] for w in worlds
    ]

    # Persistence definition variants.
    n_sites = [p["n_sites"] for p in base_profiles]
    persistence_variants: Dict[str, List[bool]] = {
        "core_any": [p["persistent_org"] for p in base_profiles],
        "core_at_least_2": [p["max_terminal_core_size"] >= 2 for p in base_profiles],
        "core_at_least_half": [
            p["max_terminal_core_size"] * 2 >= n
            for p, n in zip(base_profiles, n_sites)
        ],
        "union_support_any": [p["max_terminal_union_support"] >= 1 for p in base_profiles],
        "recurrent_activity_any": [p["recurrent_activity"] for p in base_profiles],
        "singleton_terminal_active": [
            any(r["size"] == 1 and r["max_active"] > 0 for r in recs)
            for recs in terminal_records
        ],
        "multistate_terminal_active": [
            any(r["size"] > 1 and r["max_active"] > 0 for r in recs)
            for recs in terminal_records
        ],
        "core_singleton_terminal": [
            any(r["size"] == 1 and r["core_size"] > 0 for r in recs)
            for recs in terminal_records
        ],
        "core_multistate_terminal": [
            any(r["size"] > 1 and r["core_size"] > 0 for r in recs)
            for recs in terminal_records
        ],
    }
    base_persist = persistence_variants["core_any"]
    persistence_flips = {
        name: _flip_summary(base_persist, vals, ids)
        for name, vals in persistence_variants.items()
    }

    # Generativity definition variants.
    generative_variants: Dict[str, List[bool]] = {
        "core_plus_extension_gt_initial": [p["generative"] for p in base_profiles],
        "union_plus_extension_gt_initial": [
            any(
                r["union_size"] > 0 and r["max_active"] > p["initial_active"]
                for r in recs
            )
            for p, recs in zip(base_profiles, terminal_records)
        ],
        "activity_gt_initial": [
            p["max_terminal_active"] > p["initial_active"] for p in base_profiles
        ],
        "core_gt_initial": [
            p["max_terminal_core_size"] > p["initial_active"] for p in base_profiles
        ],
        "core_plus_extension_ge_initial_2": [
            any(
                r["core_size"] > 0 and r["max_active"] >= p["initial_active"] + 2
                for r in recs
            )
            for p, recs in zip(base_profiles, terminal_records)
        ],
        "activity_ge_initial_2": [
            p["max_terminal_active"] >= p["initial_active"] + 2 for p in base_profiles
        ],
        "union_plus_extension_ge_initial_2": [
            any(
                r["union_size"] > 0
                and r["max_active"] >= p["initial_active"] + 2
                for r in recs
            )
            for p, recs in zip(base_profiles, terminal_records)
        ],
    }
    base_gen = generative_variants["core_plus_extension_gt_initial"]
    generative_flips = {
        name: _flip_summary(base_gen, vals, ids)
        for name, vals in generative_variants.items()
    }

    # Horizon sensitivity (truncated observation window; edges leaving window dropped).
    horizon_report: Dict[str, Any] = {}
    max_states_full = [p["reachable_state_count"] for p in base_profiles]
    for h in (0, 1, 2, 3):
        h_profiles = [_profile_at_horizon(w, h) for w in worlds]
        truncated = sum(
            1
            for hp, full in zip(h_profiles, max_states_full)
            if hp["states_retained"] < full
        )
        h_persist = [hp["persistent_org"] for hp in h_profiles]
        h_gen = [hp["generative"] for hp in h_profiles]
        h_act = [hp["recurrent_activity"] for hp in h_profiles]
        h_class = [hp["organization_class"] for hp in h_profiles]
        horizon_report[str(h)] = {
            "worlds_truncated": truncated,
            "sum_states_retained": sum(hp["states_retained"] for hp in h_profiles),
            "mean_states_retained_exact": str(
                Fraction(sum(hp["states_retained"] for hp in h_profiles), len(h_profiles))
            ),
            "persistent_org": _flip_summary(
                [p["persistent_org"] for p in base_profiles], h_persist, ids
            ),
            "generative": _flip_summary(
                [p["generative"] for p in base_profiles], h_gen, ids
            ),
            "recurrent_activity": _flip_summary(
                [p["recurrent_activity"] for p in base_profiles], h_act, ids
            ),
            "organization_class_change_count": sum(
                1 for i, c in enumerate(h_class) if c != base_profiles[i]["organization_class"]
            ),
            "organization_class_agreement_count": sum(
                1 for i, c in enumerate(h_class) if c == base_profiles[i]["organization_class"]
            ),
        }

    # Coarse-graining: project states to active count.
    weight_profiles = [_weight_projection(w) for w in worlds]
    base_activity = [p["recurrent_activity"] for p in base_profiles]
    base_persist_flags = [p["persistent_org"] for p in base_profiles]
    lumped_activity = [wp["lumped_activity"] for wp in weight_profiles]
    lumped_positive = [wp["lumped_terminal_has_positive"] for wp in weight_profiles]
    coarse_graining = {
        "definition": (
            "project each state to its active count; induce reachable weight graph "
            "with edges for every action transition; compute terminal weight classes"
        ),
        "activity_mismatch_vs_recurrent_activity": _flip_summary(
            base_activity, lumped_activity, ids
        ),
        "persistent_mismatch_vs_lumped_activity": _flip_summary(
            base_persist_flags, lumped_positive, ids
        ),
        "worlds_with_lumped_absorbing_zero": sum(
            1 for wp in weight_profiles if wp["lumped_absorbing_zero"]
        ),
        "worlds_with_lumped_activity": sum(1 for wp in weight_profiles if wp["lumped_activity"]),
        "base_recurrent_activity_worlds": sum(1 for b in base_activity if b),
        "base_persistent_worlds": sum(1 for b in base_persist_flags if b),
    }

    # Initial-condition sensitivity: pair all0/all1 worlds with same fabric/rule/n.
    pair_index: Dict[Tuple[str, str, int], Dict[str, int]] = {}
    for i, row in enumerate([query_truth[i] for i in ids]):
        key = (row["fabric"], row["rule_family"], row["n_sites"])
        pair_index.setdefault(key, {})[row["initial_kind"]] = i
    pair_changes = {
        "pairs": 0,
        "persistent_org_changed": 0,
        "generative_changed": 0,
        "organization_class_changed": 0,
        "max_core_size_changed": 0,
        "examples": [],
        "by_rule": {},
    }
    for key, pair in sorted(pair_index.items()):
        if "init_all0" not in pair or "init_all1" not in pair:
            continue
        i0 = pair["init_all0"]
        i1 = pair["init_all1"]
        p0 = base_profiles[i0]
        p1 = base_profiles[i1]
        pair_changes["pairs"] += 1
        changed = {
            "persistent_org": p0["persistent_org"] != p1["persistent_org"],
            "generative": p0["generative"] != p1["generative"],
            "organization_class": p0["organization_class"] != p1["organization_class"],
            "max_core_size": p0["max_terminal_core_size"] != p1["max_terminal_core_size"],
        }
        for name, flag in changed.items():
            if name == "max_core_size":
                pair_changes["max_core_size_changed"] += int(flag)
            else:
                pair_changes[f"{name}_changed"] += int(flag)
        rule = key[1]
        bucket = pair_changes["by_rule"].setdefault(rule, {k: 0 for k in changed})
        for name, flag in changed.items():
            bucket[name] += int(flag)
        if any(changed.values()) and len(pair_changes["examples"]) < 8:
            pair_changes["examples"].append(
                {
                    "fabric": key[0],
                    "rule_family": rule,
                    "n_sites": key[2],
                    "all0": {
                        "persistent_org": p0["persistent_org"],
                        "generative": p0["generative"],
                        "class": p0["organization_class"],
                        "max_core_size": p0["max_terminal_core_size"],
                    },
                    "all1": {
                        "persistent_org": p1["persistent_org"],
                        "generative": p1["generative"],
                        "class": p1["organization_class"],
                        "max_core_size": p1["max_terminal_core_size"],
                    },
                }
            )

    # Core-size threshold sweep.
    threshold_sweep = {}
    max_core_size_max = max((p["max_terminal_core_size"] for p in base_profiles), default=0)
    for t in range(0, max(8, max_core_size_max) + 1):
        vals = [p["max_terminal_core_size"] >= t for p in base_profiles]
        threshold_sweep[str(t)] = {
            "true_count": sum(1 for v in vals if v),
            "flip_count_vs_threshold_1": sum(
                1 for v, b in zip(vals, base_persist_flags) if v != b
            ),
        }

    base_class_distribution: Dict[str, int] = {}
    for p in base_profiles:
        base_class_distribution[p["organization_class"]] = (
            base_class_distribution.get(p["organization_class"], 0) + 1
        )

    return {
        "protocol": "r2c2_measurement_sensitivity_v1",
        "query_count": len(worlds),
        "primary_definition": {
            "persistent_org": "some terminal class has at least one core site (active in every state of the class)",
            "generative": "some terminal class has a core site and a state with active count > initial_active",
            "recurrent_activity": "some state in a terminal class has positive active count",
        },
        "base_class_distribution": dict(sorted(base_class_distribution.items())),
        "persistence_variant_flip_counts": persistence_flips,
        "generativity_variant_flip_counts": generative_flips,
        "horizon_truncation": horizon_report,
        "coarse_graining": coarse_graining,
        "initial_condition_sensitivity": pair_changes,
        "core_threshold_sweep": threshold_sweep,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Round 2 C2 measurement sensitivity analysis.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = run_sensitivity(Path(args.data_dir))
    Path(args.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "persistence_variants": len(result["persistence_variant_flip_counts"]),
                "generativity_variants": len(result["generativity_variant_flip_counts"]),
                "horizon_levels": len(result["horizon_truncation"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
