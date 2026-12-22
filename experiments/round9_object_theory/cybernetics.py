"""Sensors, actuators, memory, environmental dependencies, and identifiability.

All extraction procedures are exact functions of finite deterministic Mealy
boundary transducers (see ``transducers.py``) and use only the declared
interface, declared initial-state set and declared readout.  No floating point
or numerical tolerance appears anywhere.

Definitions used here (formal statements and proofs in notes.md)
----------------------------------------------------------------
- sensor channel p: some declared initial state q and inputs u, u' differing
  only at port p admit a finite continuation w with different output traces.
- actuator / state-controlled output port p: some q, q' in the declared initial
  set and input u give different output bit p.  A port depending on the input
  but never on the state is a feedthrough port; one depending on neither is
  constant.
- memory beyond immediate I/O: the eventual behavioral partition strictly
  refines the ~_1 partition (equal one-step input->output signature), with a
  finite distinguishing continuation witness.
- environmental dependency of a declared persistent mode A under background
  input b: A is not invariant under b (or under a boundary perturbation of
  minimum Hamming weight d from b), reported exactly with witness.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import transducers as tr
from .objects import moving_region_transducer


# ---------------------------------------------------------------------------
# Toy transducers
# ---------------------------------------------------------------------------

def feedthrough_machine() -> tr.Mealy:
    """One state, y = a: pure input-to-output feedthrough, no memory."""
    return tr.make_mealy(
        n_states=1,
        input_ports=("a",),
        output_ports=("y",),
        delta=[[0, 0]],
        lam=[[0, 1]],
        initial=(0,),
    )


def hidden_tracker_machine() -> tr.Mealy:
    """Two states, state' = a, y = a: inert internal state tracks the input.

    Behaviorally identical to feedthrough_machine on every input word from all
    initial states, but the raw realization contains a reachable internal state
    variable that stores the input history without affecting the output.
    """
    return tr.make_mealy(
        n_states=2,
        input_ports=("a",),
        output_ports=("y",),
        delta=[[0, 1], [0, 1]],
        lam=[[0, 1], [0, 1]],
        initial=(0, 1),
    )


def latch_accumulator_machine() -> tr.Mealy:
    """Two states, y = s, s' = s OR a: visible one-bit memory."""
    return tr.make_mealy(
        n_states=2,
        input_ports=("a",),
        output_ports=("y",),
        delta=[[0, 1], [1, 1]],
        lam=[[0, 0], [1, 1]],
        initial=(0, 1),
    )


def delay2_memory_machine() -> tr.Mealy:
    """Four states (v,h), y = v, (v',h') = (h, a): hidden state beyond readout."""
    delta = []
    lam = []
    for s in range(4):
        v = s & 1
        h = (s >> 1) & 1
        delta.append([h | (0 << 1), h | (1 << 1)])
        lam.append([v, v])
    return tr.make_mealy(
        n_states=4,
        input_ports=("a",),
        output_ports=("y",),
        delta=delta,
        lam=lam,
        initial=(0, 1, 2, 3),
    )


def geometric_delay_machine(length: int) -> tr.Mealy:
    """length-bit shift register whose first delayed bit is the current readout.

    State = last ``length`` inputs (bit 0 oldest/next output); input shifts in
    at the top bit; output bit 0 = state bit 0.  Minimal eventual state count
    is 2**length and state bits are length; memory beyond immediate I/O is
    length - 1 bits.
    """
    if length < 1:
        raise ValueError("length >= 1 required")
    n = 1 << length
    mask = n - 1
    delta = []
    for s in range(n):
        delta.append([((s >> 1) | (a << (length - 1))) & mask for a in (0, 1)])
    lam = [[s & 1, s & 1] for s in range(n)]
    return tr.make_mealy(
        n_states=n,
        input_ports=("a",),
        output_ports=("y",),
        delta=delta,
        lam=lam,
        initial=tuple(range(n)),
    )


def gauge_expansion(T: tr.Mealy, copies: int) -> tr.Mealy:
    """Product of T with an inert cyclic counter (pure representation gauge)."""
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
    return tr.make_mealy(n, T.input_ports, T.output_ports, delta, lam, init)


def relabel_machine(T: tr.Mealy, perm: Sequence[int]) -> tr.Mealy:
    """Relabel states by a permutation perm (old state q -> new perm[q])."""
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
    return tr.make_mealy(
        T.n_states, T.input_ports, T.output_ports, delta, lam, init
    )


def machine_summary(T: tr.Mealy) -> Dict[str, Any]:
    prof = tr.cost_profile(T)
    part, _ = tr.eventual_partition(T)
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
            "sensors": tr.sensor_channels(T),
            "actuators": tr.actuator_channels(T),
            "memory": tr.memory_report(T),
            "persistent": tr.persistent_report(T, background_input=0, zero_output=0),
        }
    return out


def ca_object_report(
    rule: int,
    width: int,
    speed: int,
    accepting_state: Optional[int] = None,
    background_input: int = 0,
) -> Dict[str, Any]:
    """Full extraction report for an open-boundary moving-frame transducer."""
    T = moving_region_transducer(rule, width, speed)
    prof = tr.cost_profile(T)
    part, rounds = tr.eventual_partition(T)
    Tq = tr.quotient_machine(T, part)
    sensors = tr.sensor_channels(T)
    actuators = tr.actuator_channels(T)
    memory = tr.memory_report(T)
    persistent = tr.persistent_report(T, background_input=background_input)
    classes_by_state = list(part)
    if accepting_state is None:
        accepting_classes = sorted(set(persistent["periodic_classes"]))
    else:
        accepting_classes = [part[accepting_state]]
    env = tr.environment_dependency_report(
        Tq, accepting_classes, background_input=background_input
    )
    return {
        "rule": rule,
        "width": width,
        "speed": speed,
        "input_ports": list(T.input_ports),
        "output_ports": list(T.output_ports),
        "profile": prof,
        "eventual_partition": classes_by_state,
        "refinement_rounds": rounds,
        "sensors": sensors,
        "actuators": actuators,
        "memory": memory,
        "persistent": persistent,
        "accepting_classes": accepting_classes,
        "environment": env,
    }


# ---------------------------------------------------------------------------
# Negative controls and identifiability witnesses
# ---------------------------------------------------------------------------

def trivial_vs_object_pair() -> Dict[str, Any]:
    """Negative control: identical economy profile, opposite persistence status.

    Rule 184, width 1:
      - moving frame speed +1: nontrivial persistent particle mode under empty
        background 00 (state 1 maps to 1);
      - fixed laboratory frame speed 0: every state maps to 0 under background
        00; no nontrivial persistent mode.
    Both transducers have exactly the same declared economy profile tuple.
    """
    obj = moving_region_transducer(184, 1, 1)
    triv = moving_region_transducer(184, 1, 0)
    p_obj = tr.cost_profile(obj)
    p_triv = tr.cost_profile(triv)
    per_obj = tr.persistent_report(obj, background_input=0, zero_output=0)
    per_triv = tr.persistent_report(triv, background_input=0, zero_output=0)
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
        "profiles_equal": tr.compare_profiles(p_obj, p_triv) == "equal",
        "persistence_status_differs": (
            per_obj["nontrivial_persistent_mode"]
            != per_triv["nontrivial_persistent_mode"]
        ),
    }


def profile_collision_scan(widths: Sequence[int] = (1, 2, 3)) -> Dict[str, Any]:
    """Exact scan: economy-profile collisions with differing persistence status.

    Family: rules 0..255, declared widths, speeds -1, 0, +1.  Persistence
    status is ``persistent_report(..., background_input=0, zero_output=0)``'s
    ``nontrivial_persistent_mode`` (existence of a periodic quotient class with
    nonzero readout under the all-zero boundary background).
    """
    records: List[Dict[str, Any]] = []
    groups: Dict[Tuple[int, ...], List[Dict[str, Any]]] = {}
    width_list = list(widths)
    for rule in range(256):
        for width in width_list:
            for speed in (-1, 0, 1):
                T = moving_region_transducer(rule, width, speed)
                prof = tr.cost_profile(T)
                per = tr.persistent_report(T, background_input=0, zero_output=0)
                key = tuple(prof[k] for k in tr.PROFILE_COMPONENTS)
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
                    "member_sample": g[:6],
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
        "differing_groups_summary": [
            {k: v for k, v in g.items() if k != "member_sample"}
            for g in differing_groups
        ],
        "differing_groups_sample": differing_groups[:5],
        "rule184_pair_members": rule184_members,
    }


def identifiability_report() -> Dict[str, Any]:
    """Exact witnesses for observational equivalence / gauge and agency limits."""
    # 1. Latch minimal machine, its gauge expansion and a state relabeling.
    latch = latch_accumulator_machine()
    latch_x2 = gauge_expansion(latch, 2)
    latch_rel = relabel_machine(latch, [1, 0])
    gauge_set_equal = tr.behavioral_equivalent(latch, latch_x2, mode="set")
    relabel_indexed_equal = tr.behavioral_equivalent(latch, latch_rel, mode="indexed")
    gauge_summary = machine_summary(latch)
    gauge_x2_summary = machine_summary(latch_x2)
    relabel_summary = machine_summary(latch_rel)

    # 2. Agency / function inference from behavior alone is impossible:
    # feedthrough vs hidden tracker are behaviorally equal (set mode) with
    # identical behavioral verdicts on all extraction procedures, while the
    # raw internal realization differs (reachable state variable storing input).
    feed = feedthrough_machine()
    tracker = hidden_tracker_machine()
    agency_behavior_equal = tr.behavioral_equivalent(feed, tracker, mode="set")
    feed_verdicts = {
        "sensors": tr.sensor_channels(feed),
        "actuators": tr.actuator_channels(feed),
        "memory": tr.memory_report(feed),
    }
    tracker_verdicts = {
        "sensors": tr.sensor_channels(tracker),
        "actuators": tr.actuator_channels(tracker),
        "memory": tr.memory_report(tracker),
    }
    agency_behavioral_verdicts_equal = (
        feed_verdicts["sensors"]["a"]["is_sensor"]
        == tracker_verdicts["sensors"]["a"]["is_sensor"]
        and feed_verdicts["actuators"]["y"]["classification"]
        == tracker_verdicts["actuators"]["y"]["classification"]
        and feed_verdicts["memory"]["memory_beyond_io"]
        == tracker_verdicts["memory"]["memory_beyond_io"]
    )

    # 3. Hidden-memory positive control: shift register.
    shift = geometric_delay_machine(3)
    shift_rep = {
        "summary": machine_summary(shift),
        "sensors": tr.sensor_channels(shift),
        "actuators": tr.actuator_channels(shift),
        "memory": tr.memory_report(shift),
    }

    return {
        "gauge": {
            "latch_raw_states": latch.n_states,
            "gauge_expansion_raw_states": latch_x2.n_states,
            "relabel_raw_states": latch_rel.n_states,
            "behavioral_equal_set_latch_vs_expansion": gauge_set_equal,
            "behavioral_equal_indexed_latch_vs_relabel": relabel_indexed_equal,
            "minimal_profile_latch": gauge_summary["profile"],
            "minimal_profile_expansion": gauge_x2_summary["profile"],
            "minimal_profile_relabel": relabel_summary["profile"],
            "minimal_profiles_all_equal": (
                tr.compare_profiles(
                    gauge_summary["profile"], gauge_x2_summary["profile"]
                )
                == "equal"
                and tr.compare_profiles(
                    gauge_summary["profile"], relabel_summary["profile"]
                )
                == "equal"
            ),
        },
        "agency_limit": {
            "behavioral_equal_feedthrough_vs_hidden_tracker": agency_behavior_equal,
            "behavioral_verdicts_equal": agency_behavioral_verdicts_equal,
            "feedthrough_raw_states": feed.n_states,
            "hidden_tracker_raw_states": tracker.n_states,
            "feedthrough_reachable_raw_states": len(
                {0}
                | {
                    feed.delta[q][u]
                    for q in range(feed.n_states)
                    for u in range(feed.n_inputs)
                }
            ),
            "hidden_tracker_reachable_raw_states": len(
                {0, 1}
                | {
                    tracker.delta[q][u]
                    for q in range(tracker.n_states)
                    for u in range(tracker.n_inputs)
                }
            ),
            "feedthrough_verdicts": feed_verdicts,
            "hidden_tracker_verdicts": tracker_verdicts,
            "structural_property_raw_state_tracks_input": {
                "feedthrough": False,
                "hidden_tracker": True,
            },
        },
        "hidden_memory_positive_control": shift_rep,
        "trivial_vs_object_identical_cost": trivial_vs_object_pair(),
    }
