"""Independent toy machines, sensors/actuators/memory extraction and identifiability
witnesses for adversarial replication of the Round-9 object-theory lane.

Fresh implementation; no target lane module is imported.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import frames as fr
from . import mealy as ml


# ---------------------------------------------------------------------------
# Toy transducers
# ---------------------------------------------------------------------------

def feedthrough_machine() -> ml.Mealy:
    """One state, y = a: pure input-to-output feedthrough."""
    return ml.Mealy(1, ("a",), ("y",), [[0, 0]], [[0, 1]], (0,))


def hidden_tracker_machine() -> ml.Mealy:
    """Two states, state' = a, y = a: inert internal state tracks the input."""
    return ml.Mealy(2, ("a",), ("y",), [[0, 1], [0, 1]], [[0, 1], [0, 1]], (0, 1))


def latch_accumulator_machine() -> ml.Mealy:
    """Two states, y = s, s' = s OR a."""
    return ml.Mealy(2, ("a",), ("y",), [[0, 1], [1, 1]], [[0, 0], [1, 1]], (0, 1))


def delay2_memory_machine() -> ml.Mealy:
    """Four states (v, h), y = v, (v', h') = (h, a)."""
    delta = []
    lam = []
    for s in range(4):
        v = s & 1
        h = (s >> 1) & 1
        delta.append([h | (0 << 1), h | (1 << 1)])
        lam.append([v, v])
    return ml.Mealy(4, ("a",), ("y",), delta, lam, (0, 1, 2, 3))


def geometric_delay_machine(length: int) -> ml.Mealy:
    """``length``-bit shift register with the oldest bit as readout."""
    if length < 1:
        raise ValueError("length >= 1 required")
    n = 1 << length
    mask = n - 1
    delta = []
    lam = []
    for s in range(n):
        delta.append([((s >> 1) | (a << (length - 1))) & mask for a in (0, 1)])
        lam.append([s & 1, s & 1])
    return ml.Mealy(n, ("a",), ("y",), delta, lam, tuple(range(n)))


def gauge_expansion(T: ml.Mealy, copies: int) -> ml.Mealy:
    """Product of T with an inert cyclic counter (representation gauge)."""
    if copies < 1:
        raise ValueError("copies >= 1 required")
    n = T.n_states * copies
    delta = []
    lam = []
    for q in range(T.n_states):
        for c in range(copies):
            drow = []
            lrow = []
            for u in range(T.n_inputs):
                q2 = T.delta[q][u]
                c2 = (c + 1) % copies
                drow.append(q2 * copies + c2)
                lrow.append(T.lam[q][u])
            delta.append(drow)
            lam.append(lrow)
    init = tuple(sorted(q * copies + c for q in T.initial for c in range(copies)))
    return ml.Mealy(n, T.input_ports, T.output_ports, delta, lam, init)


def relabel_machine(T: ml.Mealy, perm: Sequence[int]) -> ml.Mealy:
    if sorted(perm) != list(range(T.n_states)):
        raise ValueError("perm must be a permutation of states")
    inv = [0] * T.n_states
    for q, p in enumerate(perm):
        inv[p] = q
    delta = []
    lam = []
    for new_q in range(T.n_states):
        old_q = inv[new_q]
        delta.append([perm[T.delta[old_q][u]] for u in range(T.n_inputs)])
        lam.append([T.lam[old_q][u] for u in range(T.n_inputs)])
    init = tuple(perm[q] for q in T.initial)
    return ml.Mealy(T.n_states, T.input_ports, T.output_ports, delta, lam, init)


def machine_summary(T: ml.Mealy) -> Dict[str, Any]:
    prof = ml.cost_profile(T)
    part, _ = ml.eventual_partition(T)
    return {
        "n_states_raw": T.n_states,
        "n_states_minimal": prof["q"],
        "profile": prof,
        "eventual_partition": list(part),
    }


# ---------------------------------------------------------------------------
# Extraction reports
# ---------------------------------------------------------------------------

def toy_extraction_report() -> Dict[str, Any]:
    machines = {
        "feedthrough": feedthrough_machine(),
        "hidden_tracker": hidden_tracker_machine(),
        "latch_accumulator": latch_accumulator_machine(),
        "delay2_memory": delay2_memory_machine(),
    }
    out: Dict[str, Any] = {}
    for name, T in machines.items():
        out[name] = {
            "summary": machine_summary(T),
            "sensors": ml.sensor_channels(T),
            "actuators": ml.actuator_channels(T),
            "memory": ml.memory_report(T),
            "persistent": ml.persistent_report(T, background_input=0, zero_output=0),
        }
    return out


def ca_object_report(
    rule: int,
    width: int,
    speed: int,
    accepting_state: Optional[int] = None,
    background_input: int = 0,
) -> Dict[str, Any]:
    T = fr.moving_region_transducer(rule, width, speed)
    prof = ml.cost_profile(T)
    part, rounds = ml.eventual_partition(T)
    Tq = ml.quotient_machine(T, part)
    persistent = ml.persistent_report(T, background_input=background_input)
    if accepting_state is None:
        accepting_classes = sorted(set(persistent["periodic_classes"]))
    else:
        accepting_classes = [part[accepting_state]]
    env = ml.environment_dependency_report(
        Tq, accepting_classes, background_input=background_input
    )
    return {
        "rule": rule,
        "width": width,
        "speed": speed,
        "input_ports": list(T.input_ports),
        "output_ports": list(T.output_ports),
        "profile": prof,
        "eventual_partition": list(part),
        "refinement_rounds": rounds,
        "sensors": ml.sensor_channels(T),
        "actuators": ml.actuator_channels(T),
        "memory": ml.memory_report(T),
        "persistent": persistent,
        "accepting_classes": accepting_classes,
        "environment": env,
    }


def width3_edge_memory_witness() -> Dict[str, Any]:
    T = fr.moving_region_transducer(184, 3, 1)
    q_a, q_b = 1, 3
    d = ml.distinguishing_word(T, q_a, q_b)
    return {
        "rule": 184,
        "width": 3,
        "speed": 1,
        "states": {"q_a": q_a, "pattern_a": "100", "q_b": q_b, "pattern_b": "110"},
        "current_edges_symbol_a": T.lam[q_a][0],
        "current_edges_symbol_b": T.lam[q_b][0],
        "same_current_edges": T.lam[q_a][0] == T.lam[q_b][0],
        "distinguishing": d,
    }


# ---------------------------------------------------------------------------
# Negative controls and identifiability witnesses
# ---------------------------------------------------------------------------

def trivial_vs_object_pair() -> Dict[str, Any]:
    obj = fr.moving_region_transducer(184, 1, 1)
    triv = fr.moving_region_transducer(184, 1, 0)
    p_obj = ml.cost_profile(obj)
    p_triv = ml.cost_profile(triv)
    per_obj = ml.persistent_report(obj, background_input=0, zero_output=0)
    per_triv = ml.persistent_report(triv, background_input=0, zero_output=0)
    return {
        "object": {
            "frame": {"rule": 184, "width": 1, "speed": 1},
            "profile": p_obj,
            "persistent": per_obj,
        },
        "trivial": {
            "frame": {"rule": 184, "width": 1, "speed": 0},
            "profile": p_triv,
            "persistent": per_triv,
        },
        "profiles_equal": ml.compare_profiles(p_obj, p_triv) == "equal",
        "persistence_status_differs": (
            per_obj["nontrivial_persistent_mode"]
            != per_triv["nontrivial_persistent_mode"]
        ),
    }


def profile_collision_scan(widths: Sequence[int] = (1, 2, 3)) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = []
    groups: Dict[Tuple[int, ...], List[Dict[str, Any]]] = {}
    width_list = list(widths)
    for rule in range(256):
        for width in width_list:
            for speed in (-1, 0, 1):
                T = fr.moving_region_transducer(rule, width, speed)
                prof = ml.cost_profile(T)
                per = ml.persistent_report(T, background_input=0, zero_output=0)
                key = tuple(prof[k] for k in ml.PROFILE_COMPONENTS)
                rec = {
                    "rule": rule,
                    "width": width,
                    "speed": speed,
                    "nontrivial_persistent": per["nontrivial_persistent_mode"],
                    "periodic_classes": per["periodic_classes"],
                    "profile_key": list(key),
                }
                records.append(rec)
                groups.setdefault(key, []).append(rec)
    multi_groups = [g for g in groups.values() if len(g) > 1]
    pairs_total = sum(len(g) * (len(g) - 1) // 2 for g in multi_groups)
    differing_groups = []
    for g in multi_groups:
        n_true = sum(1 for r in g if r["nontrivial_persistent"])
        n_false = len(g) - n_true
        if n_true and n_false:
            differing_groups.append(
                {
                    "profile_key": g[0]["profile_key"],
                    "group_size": len(g),
                    "n_persistent_true": n_true,
                    "n_persistent_false": n_false,
                    "differing_unordered_pairs": n_true * n_false,
                    "member_sample_truncated": len(g) > 6,
                }
            )
    differing_groups.sort(
        key=lambda d: (-d["differing_unordered_pairs"], -d["group_size"])
    )
    differing_pairs = sum(g["differing_unordered_pairs"] for g in differing_groups)
    rule184_members = [
        r
        for r in records
        if r["rule"] == 184 and r["width"] == 1 and r["speed"] in (0, 1)
    ]
    return {
        "family": {
            "rules": "0..255",
            "widths": width_list,
            "speeds": [-1, 0, 1],
            "background_input": 0,
            "zero_output": 0,
        },
        "transducers_scanned": len(records),
        "distinct_profiles": len(groups),
        "profile_groups_with_multiple_members": len(multi_groups),
        "equal_profile_unordered_pairs": pairs_total,
        "profile_groups_with_differing_persistence": len(differing_groups),
        "equal_profile_pairs_differing_persistence": differing_pairs,
        "differing_groups_summary": differing_groups,
        "rule184_pair_members": rule184_members,
    }


def identifiability_report() -> Dict[str, Any]:
    latch = latch_accumulator_machine()
    latch_x2 = gauge_expansion(latch, 2)
    latch_rel = relabel_machine(latch, [1, 0])
    gauge_set_equal = ml.behavioral_equivalent(latch, latch_x2, mode="set")
    relabel_indexed_equal = ml.behavioral_equivalent(latch, latch_rel, mode="indexed")
    g_latch = machine_summary(latch)
    g_x2 = machine_summary(latch_x2)
    g_rel = machine_summary(latch_rel)

    feed = feedthrough_machine()
    tracker = hidden_tracker_machine()
    agency_behavior_equal = ml.behavioral_equivalent(feed, tracker, mode="set")
    feed_verdicts = {
        "sensors": ml.sensor_channels(feed),
        "actuators": ml.actuator_channels(feed),
        "memory": ml.memory_report(feed),
    }
    tracker_verdicts = {
        "sensors": ml.sensor_channels(tracker),
        "actuators": ml.actuator_channels(tracker),
        "memory": ml.memory_report(tracker),
    }
    agency_verdicts_equal = (
        feed_verdicts["sensors"]["a"]["is_sensor"]
        == tracker_verdicts["sensors"]["a"]["is_sensor"]
        and feed_verdicts["actuators"]["y"]["classification"]
        == tracker_verdicts["actuators"]["y"]["classification"]
        and feed_verdicts["memory"]["memory_beyond_io"]
        == tracker_verdicts["memory"]["memory_beyond_io"]
    )

    def reachable_states(T: ml.Mealy) -> List[int]:
        seen = set(T.initial)
        queue = list(T.initial)
        while queue:
            q = queue.pop(0)
            for u in range(T.n_inputs):
                nxt = T.delta[q][u]
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return sorted(seen)

    shift = geometric_delay_machine(3)
    shift_rep = {
        "summary": machine_summary(shift),
        "sensors": ml.sensor_channels(shift),
        "actuators": ml.actuator_channels(shift),
        "memory": ml.memory_report(shift),
    }
    return {
        "gauge": {
            "latch_raw_states": latch.n_states,
            "gauge_expansion_raw_states": latch_x2.n_states,
            "relabel_raw_states": latch_rel.n_states,
            "behavioral_equal_set_latch_vs_expansion": gauge_set_equal,
            "behavioral_equal_indexed_latch_vs_relabel": relabel_indexed_equal,
            "minimal_profile_latch": g_latch["profile"],
            "minimal_profile_expansion": g_x2["profile"],
            "minimal_profile_relabel": g_rel["profile"],
            "minimal_profiles_all_equal": (
                ml.compare_profiles(g_latch["profile"], g_x2["profile"]) == "equal"
                and ml.compare_profiles(g_latch["profile"], g_rel["profile"]) == "equal"
            ),
        },
        "agency_limit": {
            "behavioral_equal_feedthrough_vs_hidden_tracker": agency_behavior_equal,
            "behavioral_verdicts_equal": agency_verdicts_equal,
            "feedthrough_raw_states": feed.n_states,
            "hidden_tracker_raw_states": tracker.n_states,
            "feedthrough_reachable_raw_states": len(reachable_states(feed)),
            "hidden_tracker_reachable_raw_states": len(reachable_states(tracker)),
            "feedthrough_verdicts": feed_verdicts,
            "hidden_tracker_verdicts": tracker_verdicts,
            "structural_property_raw_state_tracks_input": {
                "feedthrough": any(
                    len(set(feed.delta[q])) > 1 for q in range(feed.n_states)
                ),
                "hidden_tracker": any(
                    len(set(tracker.delta[q])) > 1 for q in range(tracker.n_states)
                ),
            },
        },
        "hidden_memory_positive_control": shift_rep,
        "trivial_vs_object_identical_cost": trivial_vs_object_pair(),
    }
