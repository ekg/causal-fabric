#!/usr/bin/env python3
"""Build the exact finite D2 results table and write data/d2_results.json.

Run:
    python3 experiments/spontaneous_organization/round2/d_organizational_necessity/d2_study.py
    python3 .../d2_study.py --check

All arithmetic is exact integer/boolean/path enumeration.  No sampling,
floating point, probability, asymptotic or physical lift is used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from d2_exhaustive import run_exhaustive  # noqa: E402
from d2_model import (  # noqa: E402
    World,
    all_nonempty_subsets,
    d_closure_analysis,
    gateway_analysis,
    guarded_global,
    guarded_local,
    leak_free,
    minimize_family,
    minimal_cores,
    minimal_repair_cores,
    minimal_rule_ablation_core_cuts,
    minimal_state_ablation_cuts,
    one_shot_repair_core,
    regenerative_closure,
    repair_analysis,
    reset_sites,
    rule_ablation,
    subset_table,
    type_closure,
)
from d2_worlds import (  # noqa: E402
    WORLD_ORDER,
    build_worlds,
    formation_checks,
    gateway_tests,
    target_predicates,
)

DATA_PATH = HERE / "data" / "d2_results.json"


def names_of(W: World, K: Iterable[int]) -> List[str]:
    return [W.site_names[i] for i in sorted(int(i) for i in K)]


def sorted_core_sets(sets: Iterable[frozenset]) -> List[frozenset]:
    return sorted((frozenset(s) for s in sets), key=lambda s: (len(s), sorted(s)))


def core_block(W: World, sets: Iterable[frozenset]) -> Dict[str, object]:
    cores = sorted_core_sets(sets)
    if not cores:
        return {
            "count": 0,
            "cores": [],
            "intersection": [],
            "union": [],
        }
    inter = set(cores[0])
    union: Set[int] = set()
    for s in cores:
        inter &= set(s)
        union |= set(s)
    return {
        "count": len(cores),
        "cores": [names_of(W, s) for s in cores],
        "intersection": names_of(W, inter),
        "union": names_of(W, union),
    }


def _reachable_target_states(W: World, x0: Sequence[int], fn) -> List[Tuple[int, ...]]:
    reach = W.reachable_from(tuple(x0))
    return sorted(s for s in reach if fn(s))


def build_results() -> Dict[str, object]:
    worlds = build_worlds()
    targets_by_world = target_predicates()
    target_fns: Dict[Tuple[str, str], object] = {}
    for wname, entries in targets_by_world.items():
        for entry in entries:
            target_fns[(wname, str(entry["name"]))] = entry["_fn"]

    out: Dict[str, object] = {
        "model_version": "d2-1",
        "scope": (
            "exact finite local-event worlds; deterministic partial one-site-write events; "
            "no clock, probability, asymptotic, or physical claim"
        ),
        "predicate_legends": {
            "type_closure": "every role has a K-local producer/refresher (static; ignores loss/order)",
            "leak_free": "no enabled event from an exact-K state activates a site outside K",
            "regenerative_closure": "every single lost K-role regenerates from K\\{r} inside K",
            "guarded_local": "no K-local blank assignment creates a K-role (maintenance-local guard)",
            "guarded_global": "no assignment with zero active K-roles creates a K-role",
            "repair_core_ok": "one-shot single-active-site reset repair to exact Collect(K)",
            "d_closure_closed": "Attr(K) closed under resetting any single active site",
            "minimal_cores": "inclusion-minimal nonempty K satisfying the named predicate",
            "state_ablation_cut": "minimal K whose reset from reference state makes target unreachable",
            "rule_ablation_core_cut": "minimal K whose production-rule deletion leaves no regenerative core",
        },
        "worlds": {},
        "gateway_tests": [],
        "formation_checks": [],
        "special_checks": {},
        "exhaustive_family": run_exhaustive((2, 3)),
    }

    # ---- per-world exact analysis -----------------------------------------
    for wname in WORLD_ORDER:
        W = worlds[wname]
        universe = list(range(W.n))
        states = list(W.states)
        reach_x0 = W.reachable_from(W.x0)
        table = subset_table(W, universe)

        type_cores = minimal_cores(W, type_closure, universe)
        leak_cores = minimal_cores(W, leak_free, universe)
        regen_cores = minimal_cores(W, regenerative_closure, universe)
        guard_cores = minimal_cores(W, guarded_local, universe)
        regen_guard_cores = minimal_cores(
            W,
            lambda W_, K: regenerative_closure(W_, K) and guarded_local(W_, K),
            universe,
        )
        regen_leak_cores = minimal_cores(
            W,
            lambda W_, K: regenerative_closure(W_, K) and leak_free(W_, K),
            universe,
        )
        repair_cores = minimal_repair_cores(W, universe, require_guard=False)
        repair_guard_cores = minimal_repair_cores(W, universe, require_guard=True)

        # D-closure / repair detail for every minimal regenerative core
        core_details = []
        for K in regen_cores:
            dc = d_closure_analysis(W, K)
            rep = one_shot_repair_core(W, K)
            core_details.append(
                {
                    "core": names_of(W, K),
                    "one_shot_repair_core": rep,
                    "d_closure": dc,
                }
            )

        # Target predicates: exact repair and state-ablation cuts
        target_records = []
        for entry in targets_by_world.get(wname, []):
            fn = entry["_fn"]
            target_states = [s for s in states if fn(s)]
            rep_target = repair_analysis(W, target_states, universe)
            ref_records = []
            for xref in entry["reference_states"]:
                xref_t = tuple(int(v) for v in xref)
                cuts = minimal_state_ablation_cuts(W, xref_t, fn)
                ref_records.append(
                    {
                        "reference_state": list(xref_t),
                        "reachable_from_x0": xref_t in reach_x0,
                        "minimal_state_ablation_cuts": [names_of(W, K) for K in cuts],
                    }
                )
            target_records.append(
                {
                    "name": entry["name"],
                    "description": entry["description"],
                    "n_states": len(target_states),
                    "states": [list(s) for s in target_states],
                    "one_shot_repair_all_sites": rep_target,
                    "state_ablation_by_reference": ref_records,
                }
            )

        # Rule-ablation core cuts (only applicable if a core exists)
        if regen_cores:
            cuts = minimal_rule_ablation_core_cuts(W, universe)
            single = {
                W.site_names[i]: len(
                    minimal_cores(rule_ablation(W, {i}), regenerative_closure, universe)
                )
                == 0
                for i in universe
            }
            rule_cut_block = {
                "applicable": True,
                "minimal_cuts": [names_of(W, K) for K in cuts],
                "single_site_kills_all_cores": single,
            }
        else:
            rule_cut_block = {
                "applicable": False,
                "reason": "no initial regenerative core",
                "minimal_cuts": [],
                "single_site_kills_all_cores": {},
            }

        out["worlds"][wname] = {  # type: ignore[index]
            "name": wname,
            "description": W.description,
            "site_names": list(W.site_names),
            "alphabets": [list(a) for a in W.alphabets],
            "active_values": [sorted(av) for av in W.active_values],
            "x0": list(W.x0),
            "n_states": len(states),
            "n_reachable_from_x0": len(reach_x0),
            "reachable_from_x0": [list(s) for s in sorted(reach_x0)],
            "events": [
                {
                    "name": e.name,
                    "footprint": [W.site_names[i] for i in e.footprint],
                    "write": W.site_names[e.write],
                }
                for e in W.events
            ],
            "subset_table": table,
            "minimal_type_closure": core_block(W, type_cores),
            "minimal_leak_free": core_block(W, leak_cores),
            "minimal_guarded_local": core_block(W, guard_cores),
            "minimal_regenerative_closure": core_block(W, regen_cores),
            "minimal_regenerative_and_guarded_local": core_block(W, regen_guard_cores),
            "minimal_regenerative_and_leak_free": core_block(W, regen_leak_cores),
            "minimal_repair_core": core_block(W, repair_cores),
            "minimal_repair_and_guarded_local": core_block(W, repair_guard_cores),
            "core_details": core_details,
            "targets": target_records,
            "rule_ablation_core_cuts": rule_cut_block,
        }

    # ---- declared gateway tests -------------------------------------------
    for g in gateway_tests():
        W = worlds[str(g["world"])]
        ga = gateway_analysis(W, g["K"], int(g["capability_site"]))
        out["gateway_tests"].append(  # type: ignore[index]
            {
                "label": g["label"],
                "world": g["world"],
                "K": names_of(W, g["K"]),
                "capability_site": g["capability_site"],
                **ga,
            }
        )

    # ---- declared formation / initial-condition checks --------------------
    for fc in formation_checks():
        W = worlds[str(fc["world"])]
        target_world = str(fc["target_world"])
        target_name = str(fc["target_name"])
        if target_name == "C_active":
            fn = lambda s: s[1] == 1
        else:
            fn = target_fns[(target_world, target_name)]
        x0o = tuple(int(v) for v in fc["x0_override"])
        hits = _reachable_target_states(W, x0o, fn)
        out["formation_checks"].append(  # type: ignore[index]
            {
                "label": fc["label"],
                "world": fc["world"],
                "x0_override": list(x0o),
                "target": target_name,
                "target_reachable": len(hits) > 0,
                "n_target_states_reached": len(hits),
                "example_target_states": [list(s) for s in hits[:3]],
            }
        )

    # ---- special exact witness checks -------------------------------------
    zero_of = {wname: tuple([0] * worlds[wname].n) for wname in WORLD_ORDER}
    mut = worlds["mutual_two_role"]
    mut_zero = zero_of["mutual_two_role"]
    mut_target = target_fns[("mutual_two_role", "both_active")]
    stat = worlds["static_identity"]
    stat_enabled = [e.name for e, _s in stat.enabled_events(stat.x0)]
    boot = worlds["bootstrap_marker"]
    boot_reach = boot.reachable_from(boot.x0)
    boot_ab_fn = target_fns[("bootstrap_marker", "AB")]
    # States reachable from x0 while avoiding any AB state (first formation).
    boot_pre = set()
    queue = [boot.x0]
    while queue:
        x = queue.pop()
        if boot_ab_fn(x):
            continue
        boot_pre.add(x)
        for y in boot.successors(x):
            if y not in boot_pre and not boot_ab_fn(y):
                queue.append(y)
    ungu = worlds["unguarded_setter"]
    ungu_zero = zero_of["unguarded_setter"]
    ungu_target = target_fns[("unguarded_setter", "AB")]
    out["special_checks"] = {
        "all_events_one_site_write": all(
            e.write in e.footprint for w in worlds.values() for e in w.events
        ),
        "mutual_two_role": {
            "all_inactive_state": list(mut_zero),
            "all_inactive_enabled_events": [
                e.name for e, _s in mut.enabled_events(mut_zero)
            ],
            "both_active_reachable_from_all_inactive": any(
                mut_target(s) for s in mut.reachable_from(mut_zero)
            ),
            "both_active_states_reachable_from_x0": [
                list(s) for s in sorted(mut.reachable_from(mut.x0)) if mut_target(s)
            ],
        },
        "static_identity": {
            "x0_enabled_events": stat_enabled,
            "x0_non_identity_successors": [
                list(s) for s in sorted(stat.successors(stat.x0))
            ],
            "reachable_states": [list(s) for s in sorted(stat.reachable_from(stat.x0))],
        },
        "bootstrap_marker": {
            "drop_M_state_reachable_from_x0": (0, 1, 1) in boot_reach,
            "AB_with_M_state_reachable_from_x0": (1, 1, 1) in boot_reach,
            "AB_without_M_state_reachable_from_x0": (0, 1, 1) in boot_reach,
            "pre_first_AB_states": [list(s) for s in sorted(boot_pre)],
            "all_pre_first_AB_states_have_M_active": all(s[0] == 1 for s in boot_pre),
        },
        "unguarded_setter": {
            "AB_reachable_from_all_inactive": any(
                ungu_target(s) for s in ungu.reachable_from(ungu_zero)
            ),
        },
        "toggle_noise": {
            "all_events_enabled_at_every_state": all(
                len(worlds["toggle_noise"].enabled_events(s)) == 2
                for s in worlds["toggle_noise"].states
            )
        },
    }

    # ---- compact summary table --------------------------------------------
    summary: Dict[str, object] = {}
    for wname in WORLD_ORDER:
        rec = out["worlds"][wname]  # type: ignore[index]
        summary[wname] = {
            "n_states": rec["n_states"],
            "min_type_closure": rec["minimal_type_closure"]["cores"],
            "min_regenerative": rec["minimal_regenerative_closure"]["cores"],
            "min_regen_guarded": rec["minimal_regenerative_and_guarded_local"]["cores"],
            "min_repair": rec["minimal_repair_core"]["cores"],
            "rule_cuts": rec["rule_ablation_core_cuts"]["minimal_cuts"],
            "state_cuts": {
                t["name"]: {
                    str(tuple(r["reference_state"])): r["minimal_state_ablation_cuts"]
                    for r in t["state_ablation_by_reference"]
                }
                for t in rec["targets"]
            },
        }
    out["summary"] = summary
    return out


def _sha256_of_results(results: Dict[str, object]) -> str:
    payload = json.dumps(results, sort_keys=True, indent=2).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    results = build_results()
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    if args.check:
        if not DATA_PATH.exists():
            raise SystemExit(f"missing {DATA_PATH}")
        current = DATA_PATH.read_text(encoding="utf-8")
        if current != payload:
            raise SystemExit("data/d2_results.json is stale; rerun without --check")
        print("d2_study --check PASS")
        print("sha256:", hashlib.sha256(payload.encode()).hexdigest())
        return
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(payload, encoding="utf-8")
    print("wrote", DATA_PATH)
    print("sha256:", hashlib.sha256(payload.encode()).hexdigest())


if __name__ == "__main__":
    main()
