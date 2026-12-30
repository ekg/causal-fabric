"""Lane B: necessary organization, observer access, and resource tradeoffs.

The load-bearing result is a conditional retention theorem over finite
deterministic local-event worlds:

  If a common repair protocol restores two behaviorally distinguishable states
  after a damage action, then the damaged states must remain distinct.

Equivalently, a single common repair word cannot undo damage that collapses
distinguishable behavioral classes.  The theorem is formalized in Lean in
`NecessaryFabricStage1.lean` and paired here with exact witnesses, a collapse
boundary counterexample, and an observer-equivalence pair showing that causal
realization distance is not observable from behavior alone.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from core import (
    Event, World, apply_action, apply_event, interface_bisimulation,
    observation_projection, realization_cost, run_actions,
)


def _const(v: Any):
    return lambda reads, old: v


def _toggle():
    return lambda reads, old: 1 - old


def _id():
    return lambda reads, old: old


def _set_from_read(reads: Tuple[Any, ...], old: Any) -> Any:
    return reads[0]


def retention_positive_world() -> World:
    return World(
        n=2,
        initial=(1, 0),
        events={
            "noop": Event("noop", (), 0, _id()),
            "scramble1": Event("scramble1", (0,), 1, _set_from_read),
            "clear1": Event("clear1", (), 1, _const(0)),
            "erase0": Event("erase0", (), 0, _const(0)),
        },
        description="retention witness: scramble1 maps (0,0)->(0,0) and (1,0)->(1,1); clear1 repairs both",
    )


def collapse_boundary_world() -> World:
    return World(
        n=2,
        initial=(1, 0),
        events={
            "noop": Event("noop", (), 0, _id()),
            "scramble1": Event("scramble1", (0,), 1, _set_from_read),
            "clear1": Event("clear1", (), 1, _const(0)),
            "erase0": Event("erase0", (), 0, _const(0)),
            "set0": Event("set0", (), 0, _const(1)),
        },
        description="collapse boundary: erase0 maps (0,0) and (1,0) to the same damaged state (0,0)",
    )


def direct_realization() -> World:
    return World(
        n=2,
        initial=(1, 0),
        events={
            "copy_direct": Event("copy_direct", (0,), 1, _set_from_read),
            "clear1": Event("clear1", (), 1, _const(0)),
            "toggle0": Event("toggle0", (0,), 0, lambda reads, old: 1 - reads[0]),
        },
        protocols={
            "pulse": ("copy_direct",),
            "reset1": ("clear1",),
            "toggle": ("toggle0",),
        },
        description="two-site direct realization: pulse is one local event",
    )


def relay_realization() -> World:
    return World(
        n=3,
        initial=(1, 0, 0),
        events={
            "copy_to_h": Event("copy_to_h", (0,), 1, _set_from_read),
            "copy_h_to_out": Event("copy_h_to_out", (1,), 2, _set_from_read),
            "clear1": Event("clear1", (), 2, _const(0)),
            "toggle0": Event("toggle0", (0,), 0, lambda reads, old: 1 - reads[0]),
        },
        protocols={
            "pulse": ("copy_to_h", "copy_h_to_out"),
            "reset1": ("clear1",),
            "toggle": ("toggle0",),
        },
        description="three-site relay realization: pulse is two local events through hidden site h",
    )


def _find_universal_repair(
    world: World,
    states: Sequence[Tuple[int, int]],
    damage: str,
    max_len: int,
) -> Optional[Tuple[str, ...]]:
    """Brute-force all action words up to max_len for a common repair word."""
    actions = world.actions()
    for length in range(max_len + 1):
        for word in product(actions, repeat=length):
            ok = True
            for s in states:
                d = apply_action(world, s, damage)
                if d is None:
                    ok = False
                    break
                r = run_actions(world, d, word)
                if r != s:
                    ok = False
                    break
            if ok:
                return tuple(word)
    return None


def _enumerate_local_retention() -> Dict[str, Any]:
    """Exact finite check on unary bit worlds.

    Enumerate all 4 unary bit update maps (each specified by outputs on old 0,1),
    all damage maps (4), and all length-2 repair-map compositions
    (4 x 4 = 16), giving 4 x 4 x 4 = 64 combinations, and check the retention
    implication for the two distinct bit states.  This is a concrete finite
    replication check, not a proof for all state spaces.
    """
    maps: List[Tuple[int, int]] = list(product((0, 1), repeat=2))  # rule outputs on old 0,1
    checked = 0
    universal_pairs = 0
    collapse_counterexamples = 0
    for dm in maps:
        for rm1 in maps:
            for rm2 in maps:
                # events: damage event maps old->dm[old]; repair event 1/2 maps old->rm[old]
                # states are 0,1; observation reads the bit, so empty word distinguishes.
                d = lambda s, m=dm: m[s]
                r = lambda s, e1=rm1, e2=rm2: e2[e1[s]]
                checked += 1
                restores_both = (r(d(0)) == 0 and r(d(1)) == 1)
                if restores_both:
                    universal_pairs += 1
                    if d(0) == d(1):
                        collapse_counterexamples += 1
    return {
        "scope": "all unary-bit damage maps and length-2 repair maps (64 combinations)",
        "checked": checked,
        "universal_restore_pairs": universal_pairs,
        "universal_restore_with_collapsed_damage": collapse_counterexamples,
        "implication_holds": collapse_counterexamples == 0,
    }


def build_lane() -> Dict[str, Any]:
    pos = retention_positive_world()
    states = [(0, 0), (1, 0)]
    damage_pos = "scramble1"
    repaired = {str(s): list(run_actions(pos, apply_action(pos, s, damage_pos), ("clear1",))) for s in states}
    damaged = {str(s): list(apply_action(pos, s, damage_pos)) for s in states}
    universal = _find_universal_repair(pos, states, damage_pos, max_len=3)
    assert universal == ("clear1",), universal
    assert damaged[str(states[0])] != damaged[str(states[1])]

    col = collapse_boundary_world()
    collapse_damaged = {str(s): list(apply_action(col, s, "erase0")) for s in states}
    universal_after_collapse = _find_universal_repair(col, states, "erase0", max_len=3)
    assert collapse_damaged[str(states[0])] == collapse_damaged[str(states[1])]
    assert universal_after_collapse is None

    direct = direct_realization()
    relay = relay_realization()
    # A direct bisimulation compares the same read-site indices.  Use a 3-site
    # copy of the direct world with an inert hidden site h=0 so the observable
    # read set {0,2} is matched exactly.
    direct3 = World(
        n=3,
        initial=(1, 0, 0),
        events={
            "copy_direct": Event("copy_direct", (0,), 2, _set_from_read),
            "clear1": Event("clear1", (), 2, _const(0)),
            "toggle0": Event("toggle0", (0,), 0, lambda reads, old: 1 - reads[0]),
            "noop_h": Event("noop_h", (), 1, _id()),
        },
        protocols={"pulse": ("copy_direct",), "reset1": ("clear1",), "toggle": ("toggle0",)},
        description="three-site direct realization with inert hidden site h=0",
    )
    hidden_equiv = interface_bisimulation(direct3, direct3.initial, relay, relay.initial, read_sites=(0, 2), actions=("pulse", "reset1", "toggle"))
    assert hidden_equiv.equivalent, hidden_equiv
    pulse_cost_direct = realization_cost(direct3, ("pulse",))
    pulse_cost_relay = realization_cost(relay, ("pulse",))
    assert pulse_cost_direct == 1 and pulse_cost_relay == 2
    # The minimum over all enabled one-step interface actions is 1 in both
    # worlds (reset1/toggle are 1-event actions); the load-bearing contrast is
    # specifically the pulse protocol realization cost (1 vs 2).
    min_action_cost_direct = hidden_equiv.min_realization_cost_1
    min_action_cost_relay = hidden_equiv.min_realization_cost_2

    # Access tradeoff: reading h distinguishes the two hidden realizations.
    access_witness = observation_projection(relay.initial, (0, 2)) == observation_projection(direct3.initial, (0, 2))
    after_pulse_relay = apply_action(relay, relay.initial, "pulse")
    after_pulse_direct = apply_action(direct3, direct3.initial, "pulse")
    h_visible_diff = (
        after_pulse_relay[1] != after_pulse_direct[1]
        and observation_projection(after_pulse_relay, (0, 2)) == observation_projection(after_pulse_direct, (0, 2))
    )
    assert access_witness and h_visible_diff

    return {
        "lane": "B_necessary_organization_observer_resource",
        "theorem_statement": (
            "In a finite deterministic local-event world, if a single common repair action word r restores "
            "the behavior of every state in S after a fixed damage action d, then d must be injective on S: "
            "for distinct behaviorally distinguishable s,t in S, d(s) != d(t)."
        ),
        "theorem_id": "B_RETENTION_INJECTION",
        "positive_witness": {
            "world_description": pos.description,
            "states": [list(s) for s in states],
            "damage_event": damage_pos,
            "damaged_states": damaged,
            "common_repair_word": list(universal),
            "repaired_states": repaired,
            "distinct_damaged_states": damaged[str(states[0])] != damaged[str(states[1])],
        },
        "boundary_counterexample": {
            "world_description": col.description,
            "states": [list(s) for s in states],
            "damage_event": "erase0",
            "damaged_states": collapse_damaged,
            "collapsed": collapse_damaged[str(states[0])] == collapse_damaged[str(states[1])],
            "universal_repair_word_up_to_length_3": None if universal_after_collapse is None else list(universal_after_collapse),
            "lesson": "Without a common observer-accessible repair policy or retained distinction, damage can erase recoverable behavioral information.",
        },
        "finite_enumeration": _enumerate_local_retention(),
        "observer_equivalence_pair": {
            "direct_world": direct3.description,
            "relay_world": relay.description,
            "read_sites": [0, 2],
            "actions": ["pulse", "reset1", "toggle"],
            "bisimulation": {
                "equivalent": hidden_equiv.equivalent,
                "relation_size": hidden_equiv.relation_size,
                "pulse_cost_direct": str(pulse_cost_direct),
                "pulse_cost_relay": str(pulse_cost_relay),
                "min_enabled_action_cost_direct": str(min_action_cost_direct),
                "min_enabled_action_cost_relay": str(min_action_cost_relay),
            },
            "causal_path_difference": "direct pulse is 1 local event; relay pulse is 2 local events through hidden site h",
            "hidden_state_after_pulse": {
                "direct_h": after_pulse_direct[1],
                "relay_h": after_pulse_relay[1],
            },
            "reading_h_distinguishes": h_visible_diff,
            "lesson": (
                "Same observable behavior for every action word admits different causal realization distances; "
                "causal distance is a realization layer, not identifiable from this observer interface alone."
            ),
        },
        "cost_model": "event-count cost with protocol expansion; observer equivalence is independent of event count",
        "proof_lean_theorem": "recovery_preserves_distinct_damaged_states",
        "proof_lean_exact_state_theorem": "state_repair_preserves_distinct_damaged_states",
    }
