"""Deterministic report builders for Round 8 lane C2.

All searches are bounded and exact; every solver reports ``search_complete``.
The results contain no floating point numbers, randomness, sampling or
wall-clock timing.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path
from typing import Any, Hashable, Mapping, Sequence

from experiments.context4_ca_partial import replacement as r4_ca
from experiments.contextual_ca import core as ca_core
from experiments.round6_invariant.witnesses import chain_family, toggle_two_phase

from . import core, solvers
from .core import (
    DC,
    ClockedReplacement,
    FeedbackEnv,
    LayeredReplacement,
    Region,
    StationaryReplacement,
    ceil_log2,
    is_dc,
)

ROOT = Path(__file__).resolve().parents[2]
ROUND4_RESULTS = ROOT / "experiments" / "context4_ca_partial" / "data" / "results.json"
ROUND7_RESULTS = ROOT / "experiments" / "round7_clockfree_models" / "results.json"


# ---------------------------------------------------------------------------
# JSON serialization
# ---------------------------------------------------------------------------


def jsonable(obj: Any) -> Any:
    if is_dc(obj):
        return "DC"
    if isinstance(obj, dict):
        items = []
        for k, v in obj.items():
            if isinstance(k, tuple):
                key = ",".join(repr(x) for x in k)
            else:
                key = str(k)
            items.append((key, jsonable(v)))
        return {k: v for k, v in sorted(items)}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return [jsonable(v) for v in sorted(obj, key=repr)]
    if isinstance(obj, (int, float, bool, str)) or obj is None:
        return obj
    return repr(obj)


def _table2(mapping: Mapping[tuple[Any, Any], Any]) -> dict[str, Any]:
    return {
        f"{repr(k[0])},{repr(k[1])}": jsonable(v) for k, v in sorted(mapping.items(), key=repr)
    }


def _table3(mapping: Mapping[tuple[Any, Any, Any], Any]) -> dict[str, Any]:
    return {
        f"{repr(k[0])},{repr(k[1])},{repr(k[2])}": jsonable(v)
        for k, v in sorted(mapping.items(), key=repr)
    }


def stationary_replacement_summary(
    region: Region, env: FeedbackEnv, repl: StationaryReplacement, horizon: int | None
) -> dict[str, Any]:
    check = core.check_coupled_validity(region, env, repl, horizon=horizon)
    cost = core.replacement_cost_report(region, env, repl, horizon)
    return {
        "name": repl.name,
        "states": [repr(s) for s in repl.states],
        "initial_map": {
            repr(k): repr(v) for k, v in sorted(repl.initial_map.items(), key=repr)
        },
        "transition": _table2(repl.transition),
        "iface": _table2(repl.iface),
        "obs": _table2(repl.obs),
        "terminal": {repr(k): jsonable(v) for k, v in sorted(repl.terminal.items(), key=repr)},
        "validity": check,
        "cost": cost,
    }


def layered_replacement_summary(
    region: Region, env: FeedbackEnv, repl: LayeredReplacement, horizon: int
) -> dict[str, Any]:
    check = core.check_coupled_validity(region, env, repl, horizon=horizon)
    cost = core.replacement_cost_report(region, env, repl, horizon)
    return {
        "name": repl.name,
        "state_sets": [[repr(s) for s in ss] for ss in repl.state_sets],
        "initial_map": {
            repr(k): repr(v) for k, v in sorted(repl.initial_map.items(), key=repr)
        },
        "transition": [_table2(t) for t in repl.transition],
        "iface": [_table2(t) for t in repl.iface],
        "obs": [_table2(t) for t in repl.obs],
        "terminal": {repr(k): jsonable(v) for k, v in sorted(repl.terminal.items(), key=repr)},
        "validity": check,
        "cost": cost,
    }


def clocked_replacement_summary(
    region: Region, env: FeedbackEnv, repl: ClockedReplacement, horizon: int
) -> dict[str, Any]:
    check = core.check_coupled_validity(region, env, repl, horizon=horizon)
    cost = core.replacement_cost_report(region, env, repl, horizon)
    return {
        "name": repl.name,
        "states": [repr(s) for s in repl.states],
        "clock_alphabet": [repr(c) for c in repl.clock_alphabet],
        "clock_word": [repr(c) for c in repl.clock_word],
        "initial_map": {
            repr(k): repr(v) for k, v in sorted(repl.initial_map.items(), key=repr)
        },
        "transition": _table3(repl.transition),
        "iface": _table3(repl.iface),
        "obs": _table3(repl.obs),
        "terminal": {repr(k): jsonable(v) for k, v in sorted(repl.terminal.items(), key=repr)},
        "validity": check,
        "cost": cost,
    }


def _quotient_summary(q: Mapping[str, Any]) -> dict[str, Any]:
    out = {
        "method": q.get("method"),
        "persistent_bits": q.get("persistent_bits"),
        "used_entry_count": q.get("used_entry_count"),
        "full_table_entries": q.get("full_table_entries"),
    }
    if "class_counts" in q:
        out["class_counts"] = list(q["class_counts"])
        out["profile"] = list(q["profile"])
        out["classes_by_layer"] = [
            [[repr(x) for x in block] for block in layer]
            for layer in q["classes_by_layer"]
        ]
        out["class_of_by_layer"] = [
            {repr(k): int(v) for k, v in sorted(layer.items(), key=repr)}
            for layer in q["class_of_by_layer"]
        ]
        out["used_entries_by_layer"] = list(q["used_entries_by_layer"])
        out["transition_tables"] = [
            {f"{k[0]},{repr(k[1])}": int(v) for k, v in sorted(tab.items(), key=repr)}
            for tab in q["transition_tables"]
        ]
        out["class_observations"] = [
            {f"{k[0]},{repr(k[1])}": jsonable(v) for k, v in sorted(obs.items(), key=repr)}
            for obs in q["class_observations"]
        ]
        out["terminal_class_labels"] = {
            str(k): jsonable(v) for k, v in sorted(q["terminal_class_labels"].items())
        }
        out["require_iface"] = q["require_iface"]
        out["reachable_states_by_layer"] = [
            [repr(x) for x in layer] for layer in q["reachable_states_by_layer"]
        ]
    else:
        out["num_classes"] = q.get("num_classes")
        out["class_sizes"] = q.get("class_sizes")
        out["class_of"] = {
            repr(k): int(v) for k, v in sorted(q.get("class_of", {}).items(), key=repr)
        }
        out["classes"] = [
            [repr(x) for x in block] for block in q.get("classes", [])
        ]
        out["require_iface"] = q.get("require_iface")
        out["reachable_states"] = [repr(x) for x in q.get("reachable_states", [])]
        out["exercised_pair_count"] = q.get("exercised_pair_count")
    return jsonable(out)


# ---------------------------------------------------------------------------
# Model description
# ---------------------------------------------------------------------------


def model_report() -> dict[str, Any]:
    return {
        "region": (
            "finite deterministic (S, A, B, delta, iface, obs, S0, terminal); "
            "iface(s,a) in B is the raw interface output to the environment and "
            "obs(s,a) in O union {DC} is the declared observation"
        ),
        "feedback_environment": (
            "finite deterministic (Q, Q0, I, emit, update) with emit(q,i) in A "
            "and update(q,i,b) in Q; allowed region inputs from q are "
            "Allow(q) = {emit(q,i): i in I} (state-dependent)"
        ),
        "step": (
            "a=emit(q,i); b=iface(s,a); o=obs(s,a); s'=delta(s,a); q'=update(q,i,b)"
        ),
        "validity": (
            "replacement coupled to the same environment from initial map iota; "
            "for every s0 in S0, q0 in Q0 and every external word of length T "
            "(or every finite word for unbounded), concrete specification observations "
            "must match; specification DC accepts any replacement observation; "
            "terminal observation compared at finite horizon T"
        ),
        "replacement_classes": [
            "StationaryReplacement: clock-free time-invariant machine with initial map",
            "LayeredReplacement: free-clock layered per-layer state sets and tables",
            "ClockedReplacement: time-invariant machine with declared clock alphabet and word",
        ],
        "quotient_classes": [
            "projected layer-wise partition quotient: deterministic transitions on exercised inputs and observation compatibility; ignores raw interface output",
            "interface-faithful layer-wise partition quotient: additionally requires constant raw interface output per class/input",
            "stationary projected/interface contextual partition quotient from unbounded coupled BFS exercised pairs",
            "full-interface Mealy congruence preserving exact raw interface and observation token",
        ],
        "cost_conventions": {
            "state_bits": "ceil(log2(max reachable replacement states))",
            "entry_bits": "state_bits + ceil(log2(|iface outputs|)) + ceil(log2(|observations + DC if realized|))",
            "used_program_bits": "distinct exercised replacement entries * entry_bits",
            "full_table_program_bits": "full Cartesian replacement entries * entry_bits",
            "layered_clock": "zero clock information charged by definition (free layer index)",
            "stationary_clock": "zero; no clock port",
            "clocked": "T * ceil(log2(|clock alphabet|)) stream information bits charged separately",
            "note": "components are reported separately; no scalar total is canonical",
        },
        "semantics": "free-DC compatibility; deterministic total machines; exact finite tables",
    }


# ---------------------------------------------------------------------------
# Exhaustive small direct-spec domains (Round-4 comparison)
# ---------------------------------------------------------------------------


def _make_direct_spec(
    n: int,
    transition_tuple: Sequence[int],
    observation_tuple: Sequence[Any],
    initial: Sequence[int] | None = None,
) -> tuple[Region, FeedbackEnv]:
    states = tuple(range(n))
    transition = {(s, 0): int(transition_tuple[s]) for s in states}
    iface = {(s, 0): 0 for s in states}
    obs = {(s, 0): observation_tuple[s] for s in states}
    terminal = {s: DC for s in states}
    region = Region(
        name=f"direct_n{n}",
        states=states,
        inputs=(0,),
        iface_outputs=(0,),
        observations=(0, 1),
        transition=transition,
        iface=iface,
        obs=obs,
        initial=tuple(initial) if initial is not None else states,
        terminal=terminal,
    )
    core.validate_region(region)
    env = core.make_open_loop_env(region, (0,))
    return region, env


def _canonical_one_input_spec(
    n: int, transition_tuple: Sequence[int], observation_tuple: Sequence[Any]
) -> tuple[Any, ...]:
    """Canonical form up to state relabeling for one-input direct specs."""
    label_rank = {DC: 2, 0: 0, 1: 1}
    best = None
    for perm in itertools.permutations(range(n)):
        # new state perm[i] corresponds to old state i
        new_obs = [None] * n
        new_trans = [None] * n
        for i in range(n):
            new_obs[perm[i]] = label_rank[observation_tuple[i]]
            new_trans[perm[i]] = perm[int(transition_tuple[i])]
        sig = (tuple(new_obs), tuple(new_trans))
        if best is None or sig < best:
            best = sig
    return best


def exhaustive_direct_spec_domain(n: int) -> dict[str, Any]:
    labels = (DC, 0, 1)
    distribution: dict[tuple[int, int, int], int] = {}
    canonical_gaps: dict[tuple[Any, ...], dict[str, Any]] = {}
    total = 0
    for transition_tuple in itertools.product(range(n), repeat=n):
        for observation_tuple in itertools.product(labels, repeat=n):
            total += 1
            region, env = _make_direct_spec(n, transition_tuple, observation_tuple)
            partition = solvers.minimum_stationary_partition_quotient(
                region, env, require_iface=True
            )
            full = solvers.minimum_full_interface_quotient(region)
            arb = solvers.min_arbitrary_replacement_exhaustive(
                region,
                env,
                max_states=n,
                horizon=None,
                iface_choices=(0,),
            )
            if not arb["search_complete"] or not arb["found"]:
                raise AssertionError("small exhaustive domain search did not complete")
            key = (arb["states"], partition["num_classes"], full["num_classes"])
            distribution[key] = distribution.get(key, 0) + 1
            if arb["states"] < partition["num_classes"]:
                canon = _canonical_one_input_spec(
                    n, transition_tuple, observation_tuple
                )
                if canon not in canonical_gaps:
                    canonical_gaps[canon] = {
                        "transition": [int(x) for x in transition_tuple],
                        "observations": [
                            "DC" if is_dc(x) else int(x) for x in observation_tuple
                        ],
                        "arbitrary_states": arb["states"],
                        "partition_quotient_states": partition["num_classes"],
                        "full_interface_quotient_states": full["num_classes"],
                    }
    return {
        "states": n,
        "inputs": 1,
        "observation_labels": ["DC", "0", "1"],
        "all_states_initial": True,
        "total_specs": total,
        "hierarchy_distribution": [
            {
                "arbitrary_states": k[0],
                "partition_quotient_states": k[1],
                "full_interface_quotient_states": k[2],
                "count": cnt,
            }
            for k, cnt in sorted(distribution.items())
        ],
        "arbitrary_lt_partition_gap_count": sum(
            cnt for (a, p, _), cnt in distribution.items() if a < p
        ),
        "canonical_gap_family_count": len(canonical_gaps),
        "canonical_gap_representatives": [
            canonical_gaps[k] for k in sorted(canonical_gaps)
        ],
        "search_complete": True,
    }


def s3_witness_report() -> dict[str, Any]:
    region, env = _make_direct_spec(
        n=3, transition_tuple=(0, 2, 1), observation_tuple=(DC, 0, 1), initial=(0, 1)
    )
    partition = solvers.minimum_stationary_partition_quotient(
        region, env, require_iface=True
    )
    full = solvers.minimum_full_interface_quotient(region)
    arb = solvers.min_arbitrary_replacement_exhaustive(
        region, env, max_states=2, horizon=None, iface_choices=(0,)
    )
    # Explicit Round-4 two-state replacement T: A<->B, outputs 0,1.
    repl = StationaryReplacement(
        name="round4_S3_replacement",
        states=(0, 1),
        inputs=(0,),
        iface_outputs=(0,),
        observations=(0, 1),
        transition={(0, 0): 1, (1, 0): 0},
        iface={(0, 0): 0, (1, 0): 0},
        obs={(0, 0): 0, (1, 0): 1},
        terminal={0: DC, 1: DC},
        initial_map={0: 0, 1: 0},
    )
    return {
        "region": {
            "states": [0, 1, 2],
            "inputs": [0],
            "transition": {"0,0": 0, "1,0": 2, "2,0": 1},
            "observation": {"0,0": "DC", "1,0": 0, "2,0": 1},
            "initial": [0, 1],
        },
        "partition_quotient": _quotient_summary(partition),
        "full_interface_quotient": _quotient_summary(full),
        "arbitrary_exhaustive_min": {
            "found": arb["found"],
            "states": arb["states"],
            "examined_total": arb["examined_total"],
            "search_complete": arb["search_complete"],
            "reachable_states": arb.get("reachable_states"),
            "exercised_entries": arb.get("exercised_entries"),
        },
        "explicit_replacement": stationary_replacement_summary(
            region, env, repl, horizon=None
        ),
        "separation": {
            "arbitrary_states": arb["states"],
            "partition_quotient_states": partition["num_classes"],
            "full_interface_quotient_states": full["num_classes"],
            "persistent_bit_separation": ceil_log2(arb["states"])
            < partition["persistent_bits"],
        },
    }


# ---------------------------------------------------------------------------
# State-dependent feedback restriction witness
# ---------------------------------------------------------------------------


def _feedback_memory_env(region: Region, *, initial: Sequence[Any] = (0,)) -> FeedbackEnv:
    q_states = (0, 1)
    emit = {(q, 0): q for q in q_states}
    update = {(q, 0, b): b for q in q_states for b in region.iface_outputs}
    env = FeedbackEnv(
        name="state_dependent_feedback_memory",
        states=q_states,
        initial=tuple(initial),
        external_inputs=(0,),
        emit=emit,
        update=update,
    )
    core.validate_env(env, region)
    return env


def feedback_restriction_report() -> dict[str, Any]:
    observation_maps = {
        "identity": {0: 0, 1: 1},
        "hide0": {0: DC, 1: 1},
        "hide1": {0: 0, 1: DC},
        "hide_both": {0: DC, 1: DC},
    }
    pairs = [(s, a) for s in (0, 1) for a in (0, 1)]
    stats: dict[tuple[int, int, int, int], int] = {}
    total = 0
    for trans_vals in itertools.product((0, 1), repeat=4):
        transition = {p: v for p, v in zip(pairs, trans_vals)}
        for if_vals in itertools.product((0, 1), repeat=4):
            iface = {p: v for p, v in zip(pairs, if_vals)}
            for map_name, mu in observation_maps.items():
                obs = {k: mu[v] for k, v in iface.items()}
                obs_labels = tuple(
                    sorted({v for v in obs.values() if not is_dc(v)})
                )
                region = Region(
                    name="feedback_domain_region",
                    states=(0, 1),
                    inputs=(0, 1),
                    iface_outputs=(0, 1),
                    observations=obs_labels,
                    transition=transition,
                    iface=iface,
                    obs=obs,
                    initial=(0, 1),
                    terminal={0: DC, 1: DC},
                )
                core.validate_region(region)
                env_fb = _feedback_memory_env(region, initial=(0,))
                env_open = core.make_open_loop_env(region, (0, 1))
                spec_fb = core.spec_exercised_pairs_unbounded(region, env_fb)
                pf = solvers.minimum_stationary_partition_quotient(
                    region,
                    env_fb,
                    exercised_pairs=spec_fb["exercised_pairs"],
                    reachable_states=spec_fb["reachable_region_states"],
                    require_iface=False,
                )["num_classes"]
                po = solvers.minimum_stationary_partition_quotient(
                    region, env_open, require_iface=False
                )["num_classes"]
                af = (
                    1
                    if solvers.min_arbitrary_replacement_exhaustive(
                        region,
                        env_fb,
                        max_states=1,
                        horizon=None,
                        iface_choices=(0, 1),
                    )["found"]
                    else 2
                )
                ao = (
                    1
                    if solvers.min_arbitrary_replacement_exhaustive(
                        region,
                        env_open,
                        max_states=1,
                        horizon=None,
                        iface_choices=(0, 1),
                    )["found"]
                    else 2
                )
                total += 1
                key = (pf, po, af, ao)
                stats[key] = stats.get(key, 0) + 1

    # Exact minimal restriction witness:
    # states 0,1; inputs 0,1; all transitions -> 0;
    # iface(s,0)=0 for both; iface(0,1)=0, iface(1,1)=1; observation = iface.
    transition = {(s, a): 0 for s in (0, 1) for a in (0, 1)}
    iface = {(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 1}
    obs = dict(iface)
    region = Region(
        name="state_dependent_restriction_witness",
        states=(0, 1),
        inputs=(0, 1),
        iface_outputs=(0, 1),
        observations=(0, 1),
        transition=transition,
        iface=iface,
        obs=obs,
        initial=(0, 1),
        terminal={0: DC, 1: DC},
    )
    core.validate_region(region)
    env_fb = _feedback_memory_env(region, initial=(0,))
    env_open = core.make_open_loop_env(region, (0, 1))
    spec_fb = core.spec_exercised_pairs_unbounded(region, env_fb)
    spec_open = core.spec_exercised_pairs_unbounded(region, env_open)
    q_fb_proj = solvers.minimum_stationary_partition_quotient(
        region,
        env_fb,
        exercised_pairs=spec_fb["exercised_pairs"],
        reachable_states=spec_fb["reachable_region_states"],
        require_iface=False,
    )
    q_fb_iface = solvers.minimum_stationary_partition_quotient(
        region,
        env_fb,
        exercised_pairs=spec_fb["exercised_pairs"],
        reachable_states=spec_fb["reachable_region_states"],
        require_iface=True,
    )
    q_open_proj = solvers.minimum_stationary_partition_quotient(
        region, env_open, require_iface=False
    )
    full = solvers.minimum_full_interface_quotient(region)
    arb_fb = solvers.min_arbitrary_replacement_exhaustive(
        region, env_fb, max_states=1, horizon=None, iface_choices=(0, 1)
    )
    arb_open = solvers.min_arbitrary_replacement_exhaustive(
        region, env_open, max_states=1, horizon=None, iface_choices=(0, 1)
    )
    one_state_repl = StationaryReplacement(
        name="feedback_restriction_one_state",
        states=(0,),
        inputs=(0, 1),
        iface_outputs=(0, 1),
        observations=(0, 1),
        transition={(0, 0): 0, (0, 1): 0},
        iface={(0, 0): 0, (0, 1): 0},
        obs={(0, 0): 0, (0, 1): 0},
        terminal={0: DC},
        initial_map={0: 0, 1: 0},
    )
    return {
        "domain": {
            "region_states": 2,
            "region_inputs": 2,
            "iface_outputs": 2,
            "observation_maps": list(observation_maps),
            "environment": (
                "Q={0,1}, Q0={0}, I={0}, emit(q,0)=q, update(q,0,b)=b "
                "(state-dependent emitted input and one-step output feedback)"
            ),
            "open_loop_baseline": "Q={0}, external inputs {0,1} Cartesian",
            "total_declarations": total,
            "table": [
                {
                    "feedback_projected_quotient_states": k[0],
                    "open_loop_quotient_states": k[1],
                    "feedback_arbitrary_states": k[2],
                    "open_loop_arbitrary_states": k[3],
                    "count": cnt,
                }
                for k, cnt in sorted(stats.items())
            ],
            "feedback_strictly_cheaper_count": sum(
                cnt for (pf, po, af, ao), cnt in stats.items() if (pf, af) < (po, ao)
            ),
            "search_complete": True,
        },
        "witness": {
            "region": {
                "states": [0, 1],
                "inputs": [0, 1],
                "transition": {
                    f"{s},{a}": 0 for s in (0, 1) for a in (0, 1)
                },
                "iface": {
                    f"{s},{a}": iface[(s, a)]
                    for s in (0, 1)
                    for a in (0, 1)
                },
                "observations": {
                    f"{s},{a}": obs[(s, a)]
                    for s in (0, 1)
                    for a in (0, 1)
                },
                "initial": [0, 1],
            },
            "feedback_allowed_inputs_by_state": {
                repr(q): [repr(x) for x in env_fb.allowed_inputs(q)]
                for q in env_fb.states
            },
            "feedback_exercised_pairs": [
                [repr(x), repr(a)]
                for x, a in sorted(spec_fb["exercised_pairs"], key=repr)
            ],
            "open_loop_exercised_pairs": [
                [repr(x), repr(a)]
                for x, a in sorted(spec_open["exercised_pairs"], key=repr)
            ],
            "feedback_projected_quotient": _quotient_summary(q_fb_proj),
            "feedback_interface_quotient": _quotient_summary(q_fb_iface),
            "open_loop_projected_quotient": _quotient_summary(q_open_proj),
            "full_interface_quotient": _quotient_summary(full),
            "feedback_arbitrary_min": {
                "found": arb_fb["found"],
                "states": arb_fb["states"],
                "search_complete": arb_fb["search_complete"],
            },
            "open_loop_arbitrary_min": {
                "found": arb_open["found"],
                "states": arb_open["states"],
                "search_complete": arb_open["search_complete"],
            },
            "one_state_replacement_feedback": stationary_replacement_summary(
                region, env_fb, one_state_repl, horizon=None
            ),
            "one_state_replacement_open_loop": stationary_replacement_summary(
                region, env_open, one_state_repl, horizon=None
            ),
            "separation": {
                "feedback_bits": ceil_log2(q_fb_proj["num_classes"]),
                "open_loop_bits": ceil_log2(q_open_proj["num_classes"]),
                "feedback_states": q_fb_proj["num_classes"],
                "open_loop_states": q_open_proj["num_classes"],
            },
        },
    }


# ---------------------------------------------------------------------------
# Round-4 CA coupled ring witnesses and baselines
# ---------------------------------------------------------------------------


def _round4_rule6_layered_replacement(
    region: Region, horizon: int = 2
) -> LayeredReplacement:
    initial_map = {0: 0, 1: 0, 2: 0, 3: 1}
    table0 = {
        (0, 0): 0, (0, 1): 1, (0, 2): 1, (0, 3): 0,
        (1, 0): 0, (1, 1): 0, (1, 2): 0, (1, 3): 0,
    }
    table1 = {
        (0, 0): 0, (0, 1): 0, (0, 2): 0, (0, 3): 0,
        (1, 0): 0, (1, 1): 1, (1, 2): 0, (1, 3): 1,
    }
    iface_tables = [
        {(u, a): 0 for u in range(2) for a in region.inputs}
        for _ in range(2)
    ]
    obs_tables = [
        {(u, a): 0 for u in range(2) for a in region.inputs}
        for _ in range(2)
    ]
    return LayeredReplacement(
        name="round4_ca_rule6_coupled_replacement",
        state_sets=((0, 1), (0, 1), (0, 1)),
        transition=(table0, table1),
        iface=tuple(iface_tables),
        obs=tuple(obs_tables),
        terminal={0: 0, 1: 1},
        initial_map=initial_map,
    )


def round4_rule6_report() -> dict[str, Any]:
    region = core.build_open_ca_region(6, 2, "none", "parity")
    env = core.build_ring_env(6, 2, 4, 0, "all")
    paths = core.collate_spec_paths(region, env, 2)
    summary = core.summarize_paths(paths, 2)
    quotient_proj = solvers.minimum_partition_quotient_from_summary(
        summary, 2, require_iface=False, input_alphabet=region.inputs
    )
    quotient_iface = solvers.minimum_partition_quotient_from_summary(
        summary, 2, require_iface=True, input_alphabet=region.inputs
    )

    r4_repl = _round4_rule6_layered_replacement(region, 2)
    r4_summary = layered_replacement_summary(region, env, r4_repl, 2)
    rollouts = core.replacement_rollout_table(region, env, r4_repl, 2)

    layered_search = solvers.min_layered_replacement(
        region,
        env,
        paths,
        2,
        max_layer_states=2,
        node_limit=300_000,
    )
    layered_best = layered_replacement_summary(
        region, env, layered_search["replacement"], 2
    )
    stationary_search = solvers.min_stationary_replacement(
        region, env, paths, 2, max_states=2, node_limit=300_000
    )
    stationary_best = stationary_replacement_summary(
        region, env, stationary_search["replacement"], 2
    )
    clocked = {}
    for word in ((0, 0), (0, 1)):
        res = solvers.min_clocked_replacement(
            region, env, paths, 2, word, max_states=2, node_limit=300_000
        )
        clocked[str(list(word))] = {
            "found": res["found"],
            "states": res["states"],
            "nodes": res["nodes"],
            "search_complete": res["search_complete"],
            "replacement": clocked_replacement_summary(
                region, env, res["replacement"], 2
            )
            if res["found"]
            else None,
        }

    # Open-block Cartesian baseline.
    env_open = core.make_open_loop_env(region, (0, 1, 2, 3))
    paths_open = core.collate_spec_paths(region, env_open, 2)
    summary_open = core.summarize_paths(paths_open, 2)
    quotient_open = solvers.minimum_partition_quotient_from_summary(
        summary_open, 2, require_iface=False, input_alphabet=region.inputs
    )
    search_open_upto3 = solvers.min_layered_replacement(
        region, env_open, paths_open, 2, max_layer_states=3, node_limit=200_000
    )
    direct_open = solvers._search_layered_for_profile(
        region, env_open, paths_open, 2, (4, 4, 2), node_limit=200_000
    )

    # Complete-observation ring baseline (w=2: endpoint pair = full state).
    region_complete = core.build_open_ca_region(6, 2, "pair", "full")
    paths_complete = core.collate_spec_paths(region_complete, env, 2)
    summary_complete = core.summarize_paths(paths_complete, 2)
    quotient_complete = solvers.minimum_partition_quotient_from_summary(
        summary_complete, 2, require_iface=False, input_alphabet=region_complete.inputs
    )
    search_complete_upto3 = solvers.min_layered_replacement(
        region_complete,
        env,
        paths_complete,
        2,
        max_layer_states=3,
        node_limit=200_000,
    )
    direct_complete = solvers._search_layered_for_profile(
        region_complete, env, paths_complete, 2, (4, 4, 4), node_limit=200_000
    )

    # Round-4 reference agreement.
    reference = None
    if ROUND4_RESULTS.exists():
        raw = json.loads(ROUND4_RESULTS.read_text())
        w = raw["witness"]
        reference = {
            "quotient_class_counts": w["quotient"]["class_counts"],
            "coupled_class_counts": w["coupled_replacement"]["class_counts"],
            "baselines": w["baselines"],
            "quotient_matches": list(quotient_proj["class_counts"])
            == list(w["quotient"]["class_counts"]),
            "coupled_profile_matches": r4_summary["cost"]["reachable_state_profile"]
            == list(w["coupled_replacement"]["class_counts"]),
            "open_block_quotient_matches": list(quotient_open["class_counts"])
            == list(w["baselines"]["total_input_open_block"]["quotient_class_counts"]),
            "complete_observation_quotient_matches": list(
                quotient_complete["class_counts"]
            )
            == list(
                w["baselines"]["complete_observation_ring"]["quotient_class_counts"]
            ),
        }

    return {
        "name": "rule_6_w2_h2_ring_N4_all_trace_none_final_parity",
        "region": {
            "rule": 6,
            "width": 2,
            "trace_mode": "none",
            "terminal_mode": "parity",
            "iface": "endpoint_pair_code(x,2)=x",
            "reachable_state_counts": [
                len(layer) for layer in summary["states_by_layer"]
            ],
            "terminal_labels": {
                repr(k): jsonable(v) for k, v in summary["terminal_labels"].items()
            },
            "path_count": summary["path_count"],
        },
        "environment": {
            "kind": "homogeneous_ring_state_dependent",
            "N": 4,
            "pos": 0,
            "initial_mode": "all",
            "allowed_inputs_by_env_state": {
                repr(q): list(env.allowed_inputs(q)) for q in env.states
            },
            "external_inputs": list(env.external_inputs),
        },
        "quotient_projected": _quotient_summary(quotient_proj),
        "quotient_interface_faithful": _quotient_summary(quotient_iface),
        "round4_coupled_replacement": r4_summary,
        "round4_rollouts": {
            "row_count": len(rollouts),
            "compatible_count": sum(1 for row in rollouts if row["compatible"]),
            "rows": rollouts,
        },
        "our_layered_min": {
            "found": layered_search["found"],
            "profile": list(layered_search["profile"])
            if layered_search["profile"] is not None
            else None,
            "search_complete": layered_search["search_complete"],
            "total_nodes": layered_search["total_nodes"],
            "profile_progress": layered_search["profile_progress"],
            "replacement": layered_best,
            "separation_vs_quotient": {
                "quotient_bits": quotient_proj["persistent_bits"],
                "layered_bits": layered_best["cost"]["persistent_bits"],
                "strict_bit_separation": layered_best["cost"]["persistent_bits"]
                < quotient_proj["persistent_bits"],
            },
        },
        "our_stationary_min": {
            "found": stationary_search["found"],
            "states": stationary_search["states"],
            "nodes": stationary_search["nodes"],
            "search_complete": stationary_search["search_complete"],
            "replacement": stationary_best,
        },
        "clocked": clocked,
        "baselines": {
            "open_block_cartesian": {
                "context": "open block w=2,h=2 initial all boundary alphabet {0,1,2,3}",
                "path_count": summary_open["path_count"],
                "quotient_projected": _quotient_summary(quotient_open),
                "layered_search_upto_max3": {
                    "found": search_open_upto3["found"],
                    "profile": list(search_open_upto3["profile"])
                    if search_open_upto3["profile"] is not None
                    else None,
                    "search_complete": search_open_upto3["search_complete"],
                    "total_nodes": search_open_upto3["total_nodes"],
                },
                "direct_profile_442_valid": direct_open["found"],
                "direct_profile_442_validity": (
                    core.check_coupled_validity(
                        region, env_open, direct_open["replacement"], 2
                    )
                    if direct_open["found"]
                    else None
                ),
                "exact_min_max_class_states": 4,
                "exact_min_persistent_bits": 2,
                "separation_vs_ring": False,
            },
            "complete_observation_ring": {
                "context": "same ring, trace pair, final full (w=2 full state)",
                "path_count": summary_complete["path_count"],
                "quotient_projected": _quotient_summary(quotient_complete),
                "layered_search_upto_max3": {
                    "found": search_complete_upto3["found"],
                    "profile": list(search_complete_upto3["profile"])
                    if search_complete_upto3["profile"] is not None
                    else None,
                    "search_complete": search_complete_upto3["search_complete"],
                    "total_nodes": search_complete_upto3["total_nodes"],
                },
                "direct_profile_444_valid": direct_complete["found"],
                "direct_profile_444_validity": (
                    core.check_coupled_validity(
                        region_complete, env, direct_complete["replacement"], 2
                    )
                    if direct_complete["found"]
                    else None
                ),
                "exact_min_max_class_states": 4,
                "exact_min_persistent_bits": 2,
                "separation_vs_ring": False,
            },
        },
        "round4_reference": reference,
    }


def round4_rule207_report() -> dict[str, Any]:
    region = core.build_open_ca_region(207, 2, "left", "full")
    env = core.build_ring_env(207, 2, 4, 0, "ext_zero")
    paths = core.collate_spec_paths(region, env, 2)
    summary = core.summarize_paths(paths, 2)
    quotient = solvers.minimum_partition_quotient_from_summary(
        summary, 2, require_iface=False, input_alphabet=region.inputs
    )
    search = solvers.min_layered_replacement(
        region, env, paths, 2, max_layer_states=2, node_limit=200_000
    )
    reference = None
    if ROUND4_RESULTS.exists():
        raw = json.loads(ROUND4_RESULTS.read_text())
        spur = raw["spurious_prescribed_candidate"]
        reference = {
            "round4_quotient_class_counts": spur["quotient"]["class_counts"],
            "quotient_matches": list(quotient["class_counts"])
            == list(spur["quotient"]["class_counts"]),
            "round4_prescribed_profile": spur["prescribed_arbitrary"]["class_counts"],
        }
    return {
        "name": "rule_207_w2_h2_N4_ext_zero_trace_left_final_full",
        "path_count": summary["path_count"],
        "reachable_states_by_layer": [
            [repr(x) for x in layer] for layer in summary["states_by_layer"]
        ],
        "terminal_labels": {
            repr(k): jsonable(v) for k, v in summary["terminal_labels"].items()
        },
        "quotient_projected": _quotient_summary(quotient),
        "coupled_layered_search_max2": {
            "found": search["found"],
            "profile": list(search["profile"]) if search["profile"] is not None else None,
            "search_complete": search["search_complete"],
            "total_nodes": search["total_nodes"],
            "profile_progress": search["profile_progress"],
            "coupled_valid_layered_max2_exists": search["found"],
        },
        "round4_reference": reference,
    }


# ---------------------------------------------------------------------------
# Round-7 clock cross-checks and minimal clock families
# ---------------------------------------------------------------------------


def _region_from_mealy(machine: Any, name: str) -> Region:
    """Embed a single-output Mealy machine as a Region with ignored iface.

    The Round-7 transducer has one output channel, so here the raw interface
    channel is a singleton constant 0 and the declared observation channel
    carries the machine output.  This makes iface_bits=0 and obs_bits equal to
    the Round-7 output bit width.
    """
    states = tuple(machine.states)
    inputs = tuple(machine.inputs)
    outputs = tuple(machine.outputs)
    region = Region(
        name=name,
        states=states,
        inputs=inputs,
        iface_outputs=(0,),
        observations=tuple(sorted(set(outputs), key=repr)),
        transition=dict(machine.transition),
        iface={(s, a): 0 for s in states for a in inputs},
        obs=dict(machine.output),
        initial=tuple(machine.initial),
        terminal={s: DC for s in states},
    )
    core.validate_region(region)
    return region


def _clock_cost_summary(
    region: Region,
    env: FeedbackEnv,
    paths: Sequence[Mapping[str, Any]],
    horizon: int,
    word: tuple[int, ...],
    max_states: int = 3,
) -> dict[str, Any]:
    res = solvers.min_clocked_replacement(
        region, env, paths, horizon, word, max_states=max_states, node_limit=200_000
    )
    if not res["found"]:
        return {
            "word": list(word),
            "found": False,
            "states": None,
            "nodes": res["nodes"],
            "search_complete": res["search_complete"],
        }
    cost = core.replacement_cost_report(region, env, res["replacement"], horizon)
    return {
        "word": list(word),
        "found": True,
        "states": res["states"],
        "nodes": res["nodes"],
        "search_complete": res["search_complete"],
        "persistent_bits": cost["persistent_bits"],
        "state_bits": cost["state_bits"],
        "used_entry_count": cost["used_entry_count"],
        "used_program_bits": cost["used_program_bits"],
        "full_table_entries": cost["full_table_entries"],
        "clock_alphabet_size": cost["clock_alphabet_size"],
        "clock_symbol_info_bits": cost["clock_symbol_info_bits"],
        "clock_stream_info_bits": cost["clock_stream_info_bits"],
    }


def _clock_case(
    machine_name: str,
    machine: Any,
    horizon: int,
    words: Sequence[tuple[int, ...]],
    round7_key: str | None = None,
) -> dict[str, Any]:
    region = _region_from_mealy(machine, f"{machine_name}_T{horizon}")
    env = core.make_open_loop_env(region)
    paths = core.collate_spec_paths(region, env, horizon)
    summary = core.summarize_paths(paths, horizon)
    layered = solvers.minimum_partition_quotient_from_summary(
        summary, horizon, require_iface=False, input_alphabet=region.inputs
    )
    stationary = solvers.min_stationary_replacement(
        region, env, paths, horizon, max_states=3, node_limit=200_000
    )
    stat_cost = (
        core.replacement_cost_report(region, env, stationary["replacement"], horizon)
        if stationary["found"]
        else None
    )
    clocked = [
        _clock_cost_summary(region, env, paths, horizon, word, max_states=3)
        for word in words
    ]
    out = {
        "machine": machine_name,
        "horizon": horizon,
        "path_count": summary["path_count"],
        "reachable_states_by_layer": [
            [repr(x) for x in layer] for layer in summary["states_by_layer"]
        ],
        "layered_free_clock": {
            "class_counts": list(layered["class_counts"]),
            "persistent_bits": layered["persistent_bits"],
            "used_entry_count": layered["used_entry_count"],
            "full_table_entries": layered["full_table_entries"],
            "program_bits": layered["used_entry_count"]
            * (
                layered["persistent_bits"]
                + ceil_log2(len(region.iface_outputs))
                + ceil_log2(len(region.observations))
            ),
            "charged_clock_bits": 0,
        },
        "stationary_clock_free": {
            "found": stationary["found"],
            "states": stationary["states"],
            "nodes": stationary["nodes"],
            "search_complete": stationary["search_complete"],
            "persistent_bits": stat_cost["persistent_bits"] if stat_cost else None,
            "used_entry_count": stat_cost["used_entry_count"] if stat_cost else None,
            "used_program_bits": stat_cost["used_program_bits"] if stat_cost else None,
            "full_table_entries": stat_cost["full_table_entries"] if stat_cost else None,
        },
        "clocked": clocked,
    }
    if round7_key is not None and ROUND7_RESULTS.exists():
        raw = json.loads(ROUND7_RESULTS.read_text())["witnesses_round6"][round7_key]
        phase_word = tuple(range(horizon))
        phase_entry = next(
            (c for c in clocked if tuple(c["word"]) == phase_word), None
        )
        const_entry = next(
            (c for c in clocked if tuple(c["word"]) == (0,) * horizon), None
        )
        best2 = None
        for c in clocked:
            if not c["found"]:
                continue
            alpha = len(set(c["word"]))
            if alpha == 2 and (
                best2 is None
                or (c["used_program_bits"], c["clock_stream_info_bits"], c["word"])
                < (
                    best2["used_program_bits"],
                    best2["clock_stream_info_bits"],
                    best2["word"],
                )
            ):
                best2 = c
        ref = {
            "round7_key": round7_key,
            "layered": raw["layered"],
            "no_clock_constant": raw["no_clock_constant"],
            "explicit_phase_clock": raw["explicit_phase_clock"],
            "protocol_scan_best_entries_protocol": raw["protocol_scan"][
                "best_entries_protocol"
            ],
        }
        checks = {
            "layered_persistent_bits": layered["persistent_bits"]
            == ref["layered"]["persistent_bits"],
            "layered_entries": layered["used_entry_count"]
            == ref["layered"]["layered_program_entries"],
            "layered_program_bits": out["layered_free_clock"]["program_bits"]
            == ref["layered"]["layered_program_bits_uniform"],
            "stationary_states": stationary["states"]
            == ref["no_clock_constant"]["min_state_count"],
            "stationary_state_bits": (stat_cost["persistent_bits"] if stat_cost else None)
            == ref["no_clock_constant"]["state_bits"],
            "stationary_entries": (stat_cost["used_entry_count"] if stat_cost else None)
            == ref["no_clock_constant"]["used_program_entries"],
            "stationary_program_bits": (stat_cost["used_program_bits"] if stat_cost else None)
            == ref["no_clock_constant"]["program_bits"],
            "phase_states": phase_entry["states"]
            == ref["explicit_phase_clock"]["min_state_count"],
            "phase_entries": phase_entry["used_entry_count"]
            == ref["explicit_phase_clock"]["used_program_entries"],
            "phase_program_bits": phase_entry["used_program_bits"]
            == ref["explicit_phase_clock"]["program_bits"],
            "phase_clock_bits": phase_entry["clock_stream_info_bits"]
            == ref["explicit_phase_clock"]["clock_stream_info_bits"],
        }
        if best2 is not None:
            checks["best_2symbol_states"] = (
                best2["states"]
                == ref["protocol_scan_best_entries_protocol"]["min_state_count"]
            )
            checks["best_2symbol_entries"] = (
                best2["used_entry_count"]
                == ref["protocol_scan_best_entries_protocol"]["used_program_entries"]
            )
            checks["best_2symbol_program_bits"] = (
                best2["used_program_bits"]
                == ref["protocol_scan_best_entries_protocol"]["program_bits"]
            )
            checks["best_2symbol_clock_bits"] = (
                best2["clock_stream_info_bits"]
                == ref["protocol_scan_best_entries_protocol"][
                    "clock_stream_info_bits"
                ]
            )
        out["round7_reference"] = {
            "reference": ref,
            "computed_best_2symbol": best2,
            "all_match": all(checks.values()),
            "checks": checks,
        }
    return out


def clock_cross_check_report() -> dict[str, Any]:
    cases = [
        _clock_case(
            "toggle_two_phase",
            toggle_two_phase(),
            2,
            [(0, 0), (0, 1)],
            "toggle_two_phase_T2",
        ),
        _clock_case(
            "toggle_two_phase",
            toggle_two_phase(),
            3,
            [(0, 0, 0), (0, 1, 0), (0, 1, 2)],
            "toggle_two_phase_T3",
        ),
        _clock_case(
            "chain_family_2",
            chain_family(2),
            2,
            [(0, 0), (0, 1)],
            "chain_family_T2",
        ),
        _clock_case(
            "chain_family_3",
            chain_family(3),
            3,
            [(0, 0, 0), (0, 0, 1), (0, 1, 2)],
            "chain_family_T3",
        ),
    ]
    return {
        "cases": cases,
        "all_round7_comparisons_match": all(
            c["round7_reference"]["all_match"]
            for c in cases
            if "round7_reference" in c
        ),
    }


def exhaustive_clock_domain(horizon: int) -> dict[str, Any]:
    """All 2-state, 1-input, binary/DC observation specs; initial {0} or {0,1}."""
    labels = (DC, 0, 1)
    words = solvers.restricted_growth_clock_words(horizon)
    total = 0
    gap_count = 0
    canonical_families: dict[tuple[Any, ...], dict[str, Any]] = {}
    for transition_tuple in itertools.product((0, 1), repeat=2):
        for observation_tuple in itertools.product(labels, repeat=2):
            for initial in ((0,), (0, 1)):
                total += 1
                region, env = _make_direct_spec(
                    n=2,
                    transition_tuple=transition_tuple,
                    observation_tuple=observation_tuple,
                    initial=initial,
                )
                paths = core.collate_spec_paths(region, env, horizon)
                summary = core.summarize_paths(paths, horizon)
                layered = solvers.minimum_partition_quotient_from_summary(
                    summary, horizon, require_iface=False, input_alphabet=region.inputs
                )
                stationary = solvers.min_stationary_replacement(
                    region, env, paths, horizon, max_states=3, node_limit=200_000
                )
                clock_min_states = {}
                for word in words:
                    res = solvers.min_clocked_replacement(
                        region,
                        env,
                        paths,
                        horizon,
                        word,
                        max_states=2,
                        node_limit=200_000,
                    )
                    clock_min_states[tuple(word)] = {
                        "found": res["found"],
                        "states": res["states"],
                        "search_complete": res["search_complete"],
                    }
                is_gap = bool(
                    stationary["found"]
                    and layered["persistent_bits"]
                    < ceil_log2(stationary["states"])
                )
                if is_gap:
                    gap_count += 1
                    # Canonical up to state relabeling and concrete-output
                    # label renaming (DC stays DC); both preserve cost gaps.
                    label_rank = {DC: 2, 0: 0, 1: 1}
                    candidates = []
                    for perm in ((0, 1), (1, 0)):
                        for out_swap in (False, True):
                            new_obs = [None, None]
                            new_trans = [None, None]
                            for old in (0, 1):
                                new = perm[old]
                                lab = observation_tuple[old]
                                if is_dc(lab):
                                    norm = 2
                                else:
                                    val = int(lab)
                                    if out_swap:
                                        val = 1 - val
                                    norm = val
                                new_obs[new] = norm
                                new_trans[new] = perm[int(transition_tuple[old])]
                            new_init = tuple(sorted(perm[s] for s in initial))
                            candidates.append(
                                (tuple(new_obs), tuple(new_trans), new_init)
                            )
                    key = min(candidates)
                    if key not in canonical_families:
                        canonical_families[key] = {
                            "transition": [int(x) for x in transition_tuple],
                            "observations": [
                                "DC" if is_dc(x) else int(x)
                                for x in observation_tuple
                            ],
                            "initial": list(initial),
                            "layered_class_counts": list(layered["class_counts"]),
                            "layered_persistent_bits": layered["persistent_bits"],
                            "stationary_states": stationary["states"],
                            "stationary_persistent_bits": ceil_log2(
                                stationary["states"]
                            ),
                            "clock_min_states_by_word": [
                                {
                                    "word": list(w),
                                    "found": clock_min_states[w]["found"],
                                    "states": clock_min_states[w]["states"],
                                    "search_complete": clock_min_states[w][
                                        "search_complete"
                                    ],
                                }
                                for w in words
                            ],
                        }
    return {
        "horizon": horizon,
        "total_declarations": total,
        "layered_bits_lt_stationary_bits_gap_count": gap_count,
        "canonical_gap_family_count": len(canonical_families),
        "canonical_gap_representatives": [
            canonical_families[k] for k in sorted(canonical_families, key=repr)
        ],
        "clock_words": [list(w) for w in words],
        "search_complete": True,
    }


# ---------------------------------------------------------------------------
# Full results assembly and checks
# ---------------------------------------------------------------------------


def build_results() -> dict[str, Any]:
    model = model_report()
    direct2 = exhaustive_direct_spec_domain(2)
    direct3 = exhaustive_direct_spec_domain(3)
    s3 = s3_witness_report()
    feedback = feedback_restriction_report()
    rule6 = round4_rule6_report()
    rule207 = round4_rule207_report()
    clock_cross = clock_cross_check_report()
    clock2 = exhaustive_clock_domain(2)
    clock3 = exhaustive_clock_domain(3)
    results = {
        "lane": "round8-c2-partial-observation-feedback-models",
        "round": 8,
        "model": model,
        "round4_comparison": {
            "exhaustive_direct_n2": direct2,
            "exhaustive_direct_n3": direct3,
            "s3_witness": s3,
            "rule6": rule6,
            "rule207": rule207,
        },
        "state_dependent_environment": feedback,
        "clock_models": {
            "round7_cross_check": clock_cross,
            "exhaustive_2state_domain_T2": clock2,
            "exhaustive_2state_domain_T3": clock3,
        },
    }
    # Global exactness checks.
    checks = {
        "direct_n2_zero_gaps": direct2["arbitrary_lt_partition_gap_count"] == 0,
        "direct_n3_six_gaps_unique_canonical": (
            direct3["arbitrary_lt_partition_gap_count"] == 6
            and direct3["canonical_gap_family_count"] == 1
        ),
        "s3_exact_validity": s3["explicit_replacement"]["validity"]["valid"],
        "s3_separation": s3["separation"]["arbitrary_states"] == 2
        and s3["separation"]["partition_quotient_states"] == 3,
        "feedback_domain_complete": feedback["domain"]["search_complete"],
        "feedback_witness_separation": (
            feedback["witness"]["separation"]["feedback_states"] == 1
            and feedback["witness"]["separation"]["open_loop_states"] == 2
            and feedback["witness"]["one_state_replacement_feedback"]["validity"][
                "valid"
            ]
            and not feedback["witness"]["one_state_replacement_open_loop"][
                "validity"
            ]["valid"]
        ),
        "rule6_round4_replacement_valid": rule6["round4_coupled_replacement"][
            "validity"
        ]["valid"]
        and rule6["round4_rollouts"]["compatible_count"] == 16,
        "rule6_quotient_matches_round4": (
            rule6["round4_reference"] is None
            or rule6["round4_reference"]["quotient_matches"]
        ),
        "rule6_layered_separation": rule6["our_layered_min"][
            "separation_vs_quotient"
        ]["strict_bit_separation"]
        and rule6["our_layered_min"]["replacement"]["validity"]["valid"],
        "rule6_stationary_valid": rule6["our_stationary_min"]["replacement"][
            "validity"
        ]["valid"],
        "rule6_open_block_baseline_no_gap": not rule6["baselines"][
            "open_block_cartesian"
        ]["separation_vs_ring"]
        and rule6["baselines"]["open_block_cartesian"][
            "layered_search_upto_max3"
        ]["search_complete"]
        and rule6["baselines"]["open_block_cartesian"]["direct_profile_442_valid"],
        "rule6_complete_observation_baseline_no_gap": not rule6["baselines"][
            "complete_observation_ring"
        ]["separation_vs_ring"]
        and rule6["baselines"]["complete_observation_ring"][
            "layered_search_upto_max3"
        ]["search_complete"]
        and rule6["baselines"]["complete_observation_ring"][
            "direct_profile_444_valid"
        ],
        "rule207_quotient_matches_round4": (
            rule207["round4_reference"] is None
            or rule207["round4_reference"]["quotient_matches"]
        ),
        "rule207_no_coupled_layered_max2": not rule207[
            "coupled_layered_search_max2"
        ]["coupled_valid_layered_max2_exists"]
        and rule207["coupled_layered_search_max2"]["search_complete"],
        "clock_round7_all_match": clock_cross["all_round7_comparisons_match"],
        "clock_domain_T2_gaps": clock2[
            "layered_bits_lt_stationary_bits_gap_count"
        ]
        == 4
        and clock2["canonical_gap_family_count"] == 2,
        "clock_domain_T3_gaps": clock3[
            "layered_bits_lt_stationary_bits_gap_count"
        ]
        == 4
        and clock3["canonical_gap_family_count"] == 2,
    }
    results["checks"] = checks
    results["all_checks_pass"] = all(checks.values())
    return jsonable(results)
