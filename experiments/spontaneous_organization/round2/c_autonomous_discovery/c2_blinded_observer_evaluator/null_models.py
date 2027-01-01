"""Exact symmetric-rule null models and matched resource controls (Round 2 C2).

For declared small homogeneous configurations we enumerate exhaustively the
full class of permutation-equivariant local Boolean rules depending on the
uniform site's own state and its active-neighbour count:

    f: {0,1} x {0,...,d} -> {0,1},  |class| = 2^(2(d+1))

and the neighbour-only subclass |class| = 2^(d+1).  Every null world has the
same supplied fabric, site count, degree, action count, uniform initial state
class (all-0 or all-1), binary alphabet, and one-site-write event semantics as
the named-rule worlds.  For each named rule world we report exact upper-tail
ranks and matched-state-count controls.  Enumeration is exact; no sampling.
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Tuple

import world_model as wm

NULL_CONFIGS: Tuple[Tuple[str, int], ...] = (
    ("fabric_cycle", 5),
    ("fabric_cycle", 7),
    ("fabric_complete", 5),
    ("fabric_complete", 7),
    ("fabric_circulant", 7),
)


def _fraction(num: int, den: int) -> Dict[str, Any]:
    if den == 0:
        return {"numerator": 0, "denominator": 0, "reduced": "0/0"}
    from math import gcd

    g = gcd(num, den)
    return {"numerator": num, "denominator": den, "reduced": f"{num // g}/{den // g}"}


def _simulate_table(
    n: int,
    adj: List[List[int]],
    table: List[int],
    own_dep: bool,
    init: Tuple[int, ...],
) -> Tuple[List[Tuple[int, ...]], List[List[int]]]:
    d = len(adj[0])
    states = [init]
    index = {init: 0}
    q = deque([init])
    transitions: List[List[int]] = []
    while q:
        x = q.popleft()
        row = []
        for i in range(n):
            k = 0
            for j in adj[i]:
                k += x[j]
            if own_dep:
                val = table[x[i] * (d + 1) + k]
            else:
                val = table[k]
            y = list(x)
            y[i] = val
            y = tuple(y)
            j = index.get(y)
            if j is None:
                j = len(states)
                index[y] = j
                states.append(y)
                q.append(y)
            row.append(j)
        transitions.append(row)
    return states, transitions


def _fast_profile(
    n: int,
    states: List[Tuple[int, ...]],
    transitions: List[List[int]],
    initial_index: int,
) -> Dict[str, Any]:
    m = len(states)
    initial_active = sum(states[initial_index])
    terminal = wm._terminal_sccs_bitset(m, transitions)
    recs = []
    for comp in terminal:
        cs = [states[i] for i in comp]
        core = [j for j in range(n) if all(s[j] == 1 for s in cs)]
        union = [j for j in range(n) if any(s[j] == 1 for s in cs)]
        counts = [sum(s) for s in cs]
        recs.append(
            {
                "size": len(comp),
                "core": len(core),
                "union": len(union),
                "min": min(counts),
                "max": max(counts),
            }
        )
    max_core = max((r["core"] for r in recs), default=0)
    max_active = max((r["max"] for r in recs), default=0)
    persistent = any(r["core"] > 0 for r in recs)
    generative = any(r["core"] > 0 and r["max"] > initial_active for r in recs)
    recurrent_activity = any(r["max"] > 0 for r in recs)
    if not recurrent_activity:
        org_class = "extinct"
    elif not persistent:
        org_class = "active_noncore"
    elif not generative:
        org_class = "persistent_static"
    else:
        org_class = "persistent_generative"
    return {
        "reachable_state_count": m,
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "recurrent_activity": bool(recurrent_activity),
        "organization_class": org_class,
        "max_terminal_core_size": max_core,
        "max_terminal_active": max_active,
        "initial_active": initial_active,
    }


def _enumerate_class(
    fabric: str,
    n: int,
    init_kind: str,
    own_dep: bool,
) -> List[Tuple[int, bool, bool, bool, str, int, int]]:
    """Exact enumeration; returns compact tuples per rule function.

    Tuple: (reachable_state_count, persistent, generative, recurrent, class,
            max_core_size, max_terminal_active)
    """
    adj = wm.adjacency(fabric, n)
    d = len(adj[0])
    init = (0,) * n if init_kind == "init_all0" else (1,) * n
    width = (d + 1) * (2 if own_dep else 1)
    num_funcs = 1 << width
    out = []
    for mask in range(num_funcs):
        table = [(mask >> b) & 1 for b in range(width)]
        states, transitions = _simulate_table(n, adj, table, own_dep, init)
        idx0 = 0  # initial state is always inserted first
        prof = _fast_profile(n, states, transitions, idx0)
        out.append(
            (
                prof["reachable_state_count"],
                prof["persistent_org"],
                prof["generative"],
                prof["recurrent_activity"],
                prof["organization_class"],
                prof["max_terminal_core_size"],
                prof["max_terminal_active"],
            )
        )
    return out


def _aggregate(rows: List[Tuple[int, bool, bool, bool, str, int, int]]) -> Dict[str, Any]:
    total = len(rows)
    org_classes: Dict[str, int] = {}
    core_hist: Dict[str, int] = {}
    active_hist: Dict[str, int] = {}
    for r in rows:
        org_classes[r[4]] = org_classes.get(r[4], 0) + 1
        core_hist[str(r[5])] = core_hist.get(str(r[5]), 0) + 1
        active_hist[str(r[6])] = active_hist.get(str(r[6]), 0) + 1
    return {
        "worlds": total,
        "persistent_org_true": sum(1 for r in rows if r[1]),
        "persistent_org_rate": _fraction(sum(1 for r in rows if r[1]), total),
        "generative_true": sum(1 for r in rows if r[2]),
        "generative_rate": _fraction(sum(1 for r in rows if r[2]), total),
        "recurrent_activity_true": sum(1 for r in rows if r[3]),
        "recurrent_activity_rate": _fraction(sum(1 for r in rows if r[3]), total),
        "organization_class_counts": dict(sorted(org_classes.items())),
        "max_core_size_histogram": dict(sorted(core_hist.items(), key=lambda kv: int(kv[0]))),
        "max_terminal_active_histogram": dict(sorted(active_hist.items(), key=lambda kv: int(kv[0]))),
    }


def _rank_summary(
    rows: List[Tuple[int, bool, bool, bool, str, int, int]],
    named: Dict[str, Any],
) -> Dict[str, Any]:
    total = len(rows)
    core_vals = [r[5] for r in rows]
    matching_m = [r for r in rows if r[0] == named["reachable_state_count"]]
    return {
        "null_worlds_same_initial": total,
        "max_core_size_ge_named": _fraction(sum(1 for v in core_vals if v >= named["max_terminal_core_size"]), total),
        "max_core_size_gt_named": _fraction(sum(1 for v in core_vals if v > named["max_terminal_core_size"]), total),
        "persistent_org_true_rate": _fraction(sum(1 for r in rows if r[1]), total),
        "same_persistent_label_rate": _fraction(
            sum(1 for r in rows if r[1] == named["persistent_org"]), total
        ),
        "generative_true_rate": _fraction(sum(1 for r in rows if r[2]), total),
        "same_generative_label_rate": _fraction(
            sum(1 for r in rows if r[2] == named["generative"]), total
        ),
        "matched_reachable_state_count_control": {
            "matched_worlds": len(matching_m),
            "persistent_org_true": sum(1 for r in matching_m if r[1]),
            "generative_true": sum(1 for r in matching_m if r[2]),
            "max_core_size_ge_named": sum(
                1 for r in matching_m if r[5] >= named["max_terminal_core_size"]
            ),
            "matched_persistent_rate": _fraction(
                sum(1 for r in matching_m if r[1]), len(matching_m)
            ),
            "matched_max_core_ge_rate": _fraction(
                sum(1 for r in matching_m if r[5] >= named["max_terminal_core_size"]),
                len(matching_m),
            ),
        },
    }


def run_null_models(data_dir: Path) -> Dict[str, Any]:
    configs_out: Dict[str, Any] = {}
    matched_out: List[Dict[str, Any]] = []
    for fabric, n in NULL_CONFIGS:
        adj = wm.adjacency(fabric, n)
        d = len(adj[0])
        cfg_key = f"{fabric}|n={n}"
        per_init_full: Dict[str, List[Tuple[int, bool, bool, bool, str, int, int]]] = {}
        per_init_neighbor: Dict[str, List[Tuple[int, bool, bool, bool, str, int, int]]] = {}
        for init_kind in wm.INITIAL_IDS:
            per_init_full[init_kind] = _enumerate_class(fabric, n, init_kind, True)
            per_init_neighbor[init_kind] = _enumerate_class(fabric, n, init_kind, False)
        pooled_full = per_init_full["init_all0"] + per_init_full["init_all1"]
        pooled_neighbor = per_init_neighbor["init_all0"] + per_init_neighbor["init_all1"]
        configs_out[cfg_key] = {
            "fabric": fabric,
            "n_sites": n,
            "degree": d,
            "action_count": n,
            "own_state_dependent_class": {
                "functions_per_initial": 1 << (2 * (d + 1)),
                "table_bits_per_function": 2 * (d + 1),
                "worlds_pooled": len(pooled_full),
                "aggregate_pooled": _aggregate(pooled_full),
                "by_initial": {
                    ik: _aggregate(per_init_full[ik]) for ik in wm.INITIAL_IDS
                },
            },
            "neighbor_only_class": {
                "functions_per_initial": 1 << (d + 1),
                "table_bits_per_function": d + 1,
                "worlds_pooled": len(pooled_neighbor),
                "aggregate_pooled": _aggregate(pooled_neighbor),
                "by_initial": {
                    ik: _aggregate(per_init_neighbor[ik]) for ik in wm.INITIAL_IDS
                },
            },
        }
        # Named-rule matches for this configuration.
        for rule in wm.ALL_RULE_IDS:
            own_dep = wm.USES_OWN_STATE[rule]
            for init_kind in wm.INITIAL_IDS:
                states, transitions, init_idx = wm.build_transition_table(
                    fabric, n, rule, init_kind
                )
                named_prof = _fast_profile(n, states, transitions, init_idx)
                full_rows = per_init_full[init_kind]
                neighbor_rows = per_init_neighbor[init_kind]
                full_rank = _rank_summary(full_rows, named_prof)
                neighbor_rank = (
                    None
                    if own_dep
                    else _rank_summary(neighbor_rows, named_prof)
                )
                matched_out.append(
                    {
                        "config": cfg_key,
                        "fabric": fabric,
                        "n_sites": n,
                        "degree": d,
                        "rule_family": rule,
                        "initial_kind": init_kind,
                        "rule_uses_own_state": own_dep,
                        "rule_table_bits": 2 * (d + 1) if own_dep else d + 1,
                        "named_profile": named_prof,
                        "nullable_matches": {
                            "full_own_state_dependent_class": full_rank,
                            "neighbor_only_class": neighbor_rank,
                        },
                    }
                )
    return {
        "protocol": "r2c2_exact_symmetric_rule_nulls_v1",
        "enumeration": "exhaustive, deterministic, no sampling",
        "null_class_definition": (
            "uniform enumeration of permutation-equivariant Boolean functions "
            "f(own_state, active_neighbour_count) on the same fabric, n, degree, "
            "action count, uniform initial state class, and one-site-write events"
        ),
        "matched_resource_controls": {
            "matched_factors": [
                "fabric",
                "n_sites",
                "degree",
                "action_count",
                "binary alphabet",
                "uniform initial state (all0 or all1)",
                "rule table bit length",
            ],
            "additional_control": "reachable_state_count matched subset",
            "named_rule_count": len(matched_out),
            "configurations": list(configs_out.keys()),
        },
        "configurations": configs_out,
        "named_rule_matches": matched_out,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Exact symmetric-rule null enumeration.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = run_null_models(Path(args.data_dir))
    Path(args.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "configurations": list(result["configurations"].keys()),
                "named_rule_matches": len(result["named_rule_matches"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
