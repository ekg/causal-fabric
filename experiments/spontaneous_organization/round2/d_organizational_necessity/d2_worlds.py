#!/usr/bin/env python3
"""D2 exact finite witness worlds for minimal self-maintaining organizations.

Every world is a finite local-event world in the sense of ``d2_model.World``:
one-site writes, deterministic partial local rules, no clock or scheduler.
All sites are role sites (value 0 raw/inactive; 1 role-active; C in the
self-guard world is also active at lifetime value 2).  Worlds are calibration
and separator witnesses, not blind discovery worlds.
"""
from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence, Tuple

from d2_model import Event, World


def rule_inactive_to_active(old: int) -> Optional[int]:
    return 1 if old == 0 else None


def rule_active_to_inactive(old: int) -> Optional[int]:
    return 0 if old == 1 else None


def decay(site: int, name: str) -> Event:
    return Event(f"decay_{name}", (site,), site, lambda vals: 0 if vals[0] == 1 else None)


def make(target: int, source: int, tname: str, sname: str) -> Event:
    """Guarded production: target becomes 1 iff target raw and source active."""

    def r(vals: Tuple[int, ...]) -> Optional[int]:
        return 1 if vals[0] == 0 and vals[1] == 1 else None

    return Event(f"make_{tname}_from_{sname}", (target, source), target, r)


# ---------------------------------------------------------------------------
# W1 — minimal two-role mutual maintenance core
# ---------------------------------------------------------------------------

def build_mutual_two_role() -> World:
    events = [
        make(1, 0, "B", "A"),
        make(0, 1, "A", "B"),
        decay(0, "A"),
        decay(1, "B"),
    ]
    return World(
        name="mutual_two_role",
        site_names=("A", "B"),
        alphabets=((0, 1), (0, 1)),
        active_values=({1}, {1}),
        events=events,
        x0=(1, 0),
        description=(
            "Two distinct role types A,B; guarded mutual production; single-site decay. "
            "x0 seeds A; all-inactive state is dead."
        ),
    )


# ---------------------------------------------------------------------------
# W2 — three copies of a single role type (multiple minimal occurrence-cores)
# ---------------------------------------------------------------------------

def build_same_type_three_tokens() -> World:
    names = ("R0", "R1", "R2")
    events: List[Event] = []
    for i in range(3):
        for j in range(3):
            if i != j:
                events.append(make(i, j, names[i], names[j]))
    for i in range(3):
        events.append(decay(i, names[i]))
    return World(
        name="same_type_three_tokens",
        site_names=names,
        alphabets=((0, 1), (0, 1), (0, 1)),
        active_values=({1}, {1}, {1}),
        events=events,
        x0=(1, 0, 0),
        description=(
            "Three interchangeable copies of one role type; symmetric copy from any active "
            "site to any inactive site plus decay. Role-type closure is one type; "
            "occurrence cores have size two."
        ),
    )


# ---------------------------------------------------------------------------
# W3 — bootstrap marker M (formation gateway, not in any minimal core)
# ---------------------------------------------------------------------------

def build_bootstrap_marker() -> World:
    def bootstrap(vals: Tuple[int, ...]) -> Optional[int]:
        # footprint (A, M): A=0, M=1 -> A=1
        return 1 if vals[0] == 0 and vals[1] == 1 else None

    def drop_m(vals: Tuple[int, ...]) -> Optional[int]:
        # footprint (M, A, B): M=1, A=1, B=1 -> M=0
        return 0 if vals[0] == 1 and vals[1] == 1 and vals[2] == 1 else None

    events = [
        Event("bootstrap_A_from_M", (1, 0), 1, bootstrap),
        make(2, 1, "B", "A"),   # make_B_from_A
        make(1, 2, "A", "B"),   # make_A_from_B
        Event("drop_M_after_AB", (0, 1, 2), 0, drop_m),
        decay(1, "A"),
        decay(2, "B"),
    ]
    return World(
        name="bootstrap_marker",
        site_names=("M", "A", "B"),
        alphabets=((0, 1), (0, 1), (0, 1)),
        active_values=({1}, {1}, {1}),
        events=events,
        x0=(1, 0, 0),
        description=(
            "M is an initial scaffold/seed enabling the first A; A,B then form a guarded "
            "mutual cycle. M can be released after A,B exist and has no producer."
        ),
    )


# ---------------------------------------------------------------------------
# W4 — two independent minimal two-role cycles (empty core intersection)
# ---------------------------------------------------------------------------

def build_two_independent_cycles() -> World:
    events = [
        make(1, 0, "B", "A"),
        make(0, 1, "A", "B"),
        make(3, 2, "D", "C"),
        make(2, 3, "C", "D"),
        decay(0, "A"),
        decay(1, "B"),
        decay(2, "C"),
        decay(3, "D"),
    ]
    return World(
        name="two_independent_cycles",
        site_names=("A", "B", "C", "D"),
        alphabets=((0, 1),) * 4,
        active_values=({1},) * 4,
        events=events,
        x0=(1, 0, 1, 0),
        description=(
            "Two disconnected guarded two-role cycles AB and CD, both seeded. "
            "O=(A&B) or (C&D). Minimal regenerative cores are the two cycles."
        ),
    )


# ---------------------------------------------------------------------------
# W5 — self-guarded refresh-only C (static closure passes; repair fails)
# ---------------------------------------------------------------------------

def build_selfguard_refresh_only() -> World:
    def renew_c(vals: Tuple[int, ...]) -> Optional[int]:
        # footprint (C, A, B): C=1, A=1, B=1 -> C=2
        return 2 if vals[0] == 1 and vals[1] == 1 and vals[2] == 1 else None

    def decay_c(vals: Tuple[int, ...]) -> Optional[int]:
        return vals[0] - 1 if vals[0] > 0 else None

    events = [
        make(0, 1, "A", "B"),
        make(1, 0, "B", "A"),
        decay(0, "A"),
        decay(1, "B"),
        Event("renew_C_from_ABC", (2, 0, 1), 2, renew_c),
        Event("decay_C", (2,), 2, decay_c),
    ]
    return World(
        name="selfguard_refresh_only",
        site_names=("A", "B", "C"),
        alphabets=((0, 1), (0, 1), (0, 1, 2)),
        active_values=({1}, {1}, {1, 2}),
        events=events,
        x0=(1, 1, 1),
        description=(
            "AB is a guarded mutual pair. C can be refreshed 1->2 while active and decays "
            "2->1->0, but no event creates C from 0. C passes type closure yet cannot repair loss."
        ),
    )


# ---------------------------------------------------------------------------
# W6 — unguarded external setters (repair/closure without self-enabling guard)
# ---------------------------------------------------------------------------

def build_unguarded_setter() -> World:
    events = [
        decay(0, "A"),
        decay(1, "B"),
        Event("set_A", (0,), 0, lambda vals: 1 if vals[0] == 0 else None),
        Event("set_B", (1,), 1, lambda vals: 1 if vals[0] == 0 else None),
    ]
    return World(
        name="unguarded_setter",
        site_names=("A", "B"),
        alphabets=((0, 1), (0, 1)),
        active_values=({1}, {1}),
        events=events,
        x0=(1, 0),
        description=(
            "A,B decay; unconditional setters set_A/set_B recreate them from raw. "
            "Regenerative closure and repair hold, but creation reads no held role."
        ),
    )


# ---------------------------------------------------------------------------
# W7 — static identity renewal (no damage; closure but no regeneration)
# ---------------------------------------------------------------------------

def build_static_identity() -> World:
    events = [
        Event("renew_A", (0,), 0, lambda vals: 1 if vals[0] == 1 else None),
    ]
    return World(
        name="static_identity",
        site_names=("A",),
        alphabets=((0, 1),),
        active_values=({1},),
        events=events,
        x0=(1,),
        description=(
            "Single role with an enabled identity no-op renew_A (1->1) and no decay. "
            "State never changes; type closure passes; regeneration/repair from raw fail."
        ),
    )


# ---------------------------------------------------------------------------
# W8 — maintenance and extension gateway together
# ---------------------------------------------------------------------------

def build_mutual_two_role_extension() -> World:
    def make_c(vals: Tuple[int, ...]) -> Optional[int]:
        # footprint (C, A, B)
        return 1 if vals[0] == 0 and vals[1] == 1 and vals[2] == 1 else None

    events = [
        make(1, 0, "B", "A"),
        make(0, 1, "A", "B"),
        decay(0, "A"),
        decay(1, "B"),
        Event("make_C_from_AB", (2, 0, 1), 2, make_c),
        decay(2, "C"),
    ]
    return World(
        name="mutual_two_role_extension",
        site_names=("A", "B", "C"),
        alphabets=((0, 1), (0, 1), (0, 1)),
        active_values=({1}, {1}, {1}),
        events=events,
        x0=(1, 0, 0),
        description=(
            "Mutual core AB plus a derivative capability C whose production reads both A and B; "
            "C decays and can be recreated by AB."
        ),
    )


# ---------------------------------------------------------------------------
# W9 — extension without maintenance
# ---------------------------------------------------------------------------

def build_extension_only() -> World:
    def unlock(vals: Tuple[int, ...]) -> Optional[int]:
        # footprint (C, R)
        return 1 if vals[0] == 0 and vals[1] == 1 else None

    events = [
        decay(0, "R"),
        Event("unlock_C_from_R", (1, 0), 1, unlock),
        decay(1, "C"),
    ]
    return World(
        name="extension_only",
        site_names=("R", "C"),
        alphabets=((0, 1), (0, 1)),
        active_values=({1}, {1}),
        events=events,
        x0=(1, 0),
        description=(
            "R decays and has no producer; while present R enables capability C. "
            "Extension gateway holds; regenerative maintenance of R fails."
        ),
    )


# ---------------------------------------------------------------------------
# W10 — toggle-noise control (D-closure without self-enabling guard)
# ---------------------------------------------------------------------------

def build_toggle_noise() -> World:
    def toggle(vals: Tuple[int, ...]) -> int:
        return 1 if vals[0] == 0 else 0

    events = [
        Event("toggle_N0", (0,), 0, toggle),
        Event("toggle_N1", (1,), 1, toggle),
    ]
    return World(
        name="toggle_noise",
        site_names=("N0", "N1"),
        alphabets=((0, 1), (0, 1)),
        active_values=({1}, {1}),
        events=events,
        x0=(0, 0),
        description=(
            "Two sites toggle 0<->1 independently; every site is enabled always. "
            "Active noise only; no guard; used as a noisy control."
        ),
    )


def build_worlds() -> Dict[str, World]:
    worlds = [
        build_mutual_two_role(),
        build_same_type_three_tokens(),
        build_bootstrap_marker(),
        build_two_independent_cycles(),
        build_selfguard_refresh_only(),
        build_unguarded_setter(),
        build_static_identity(),
        build_mutual_two_role_extension(),
        build_extension_only(),
        build_toggle_noise(),
    ]
    return {w.name: w for w in worlds}


WORLD_ORDER: Tuple[str, ...] = (
    "mutual_two_role",
    "same_type_three_tokens",
    "bootstrap_marker",
    "two_independent_cycles",
    "selfguard_refresh_only",
    "unguarded_setter",
    "static_identity",
    "mutual_two_role_extension",
    "extension_only",
    "toggle_noise",
)


# ---------------------------------------------------------------------------
# Declared target predicates, reference states, gateway and formation checks
# ---------------------------------------------------------------------------

def _s(world: World, state: Sequence[int]) -> Tuple[int, ...]:
    return tuple(int(v) for v in state)


def target_predicates() -> Dict[str, List[Dict[str, object]]]:
    """World -> list of named target predicates with satisfying state sets."""
    W = build_worlds()

    def add(world: World, name: str, desc: str, fn: Callable[[Tuple[int, ...]], bool], xrefs: List[Tuple[int, ...]]):
        states = [s for s in world.states if fn(s)]
        return {
            "name": name,
            "description": desc,
            "states": [list(s) for s in states],
            "reference_states": [list(s) for s in xrefs],
            "_fn": fn,
        }

    out: Dict[str, List[Dict[str, object]]] = {}
    out["mutual_two_role"] = [
        add(W["mutual_two_role"], "both_active", "A and B active", lambda s: s[0] == 1 and s[1] == 1, [(1, 1)])
    ]
    out["same_type_three_tokens"] = [
        add(W["same_type_three_tokens"], "at_least_two_active", ">=2 of 3 same-type tokens active", lambda s: sum(s) >= 2, [(1, 1, 1)]),
        add(W["same_type_three_tokens"], "at_least_one_active", ">=1 token active", lambda s: sum(s) >= 1, [(1, 1, 1)]),
    ]
    out["bootstrap_marker"] = [
        add(W["bootstrap_marker"], "AB", "A and B active (M ignored)", lambda s: s[1] == 1 and s[2] == 1, [(1, 1, 1), (0, 1, 1)]),
        add(W["bootstrap_marker"], "ABM", "A, B and M active (predicate encodes M)", lambda s: s[0] == 1 and s[1] == 1 and s[2] == 1, [(1, 1, 1)]),
    ]
    out["two_independent_cycles"] = [
        add(
            W["two_independent_cycles"],
            "cycle_disjunction",
            "(A and B) or (C and D)",
            lambda s: (s[0] == 1 and s[1] == 1) or (s[2] == 1 and s[3] == 1),
            [(1, 1, 1, 1)],
        )
    ]
    out["selfguard_refresh_only"] = [
        add(
            W["selfguard_refresh_only"],
            "ABC",
            "A,B active and C active (C in {1,2})",
            lambda s: s[0] == 1 and s[1] == 1 and s[2] in (1, 2),
            [(1, 1, 1)],
        )
    ]
    out["unguarded_setter"] = [
        add(W["unguarded_setter"], "AB", "A and B active", lambda s: s[0] == 1 and s[1] == 1, [(1, 1)])
    ]
    out["static_identity"] = [
        add(W["static_identity"], "A", "A active", lambda s: s[0] == 1, [(1,)])
    ]
    out["mutual_two_role_extension"] = [
        add(
            W["mutual_two_role_extension"],
            "AB",
            "A and B active (C ignored)",
            lambda s: s[0] == 1 and s[1] == 1,
            [(1, 1, 0), (1, 1, 1)],
        )
    ]
    out["extension_only"] = [
        add(W["extension_only"], "R", "R active (maintenance target)", lambda s: s[0] == 1, [(1, 0)])
    ]
    out["toggle_noise"] = [
        add(W["toggle_noise"], "both_active", "N0 and N1 active", lambda s: s[0] == 1 and s[1] == 1, [(1, 1)])
    ]
    return out


def gateway_tests() -> List[Dict[str, object]]:
    """Declared operational gateway comparisons (K enables capability site g)."""
    return [
        {
            "world": "mutual_two_role_extension",
            "K": (0, 1),
            "capability_site": 2,
            "label": "AB enables derivative C",
        },
        {
            "world": "extension_only",
            "K": (0,),
            "capability_site": 1,
            "label": "R enables C (while R itself is not repairable)",
        },
        {
            "world": "bootstrap_marker",
            "K": (0,),
            "capability_site": 1,
            "label": "M enables first A formation",
        },
        {
            "world": "toggle_noise",
            "K": (0,),
            "capability_site": 1,
            "label": "negative control: N0 does not gate N1",
        },
    ]


def formation_checks() -> List[Dict[str, object]]:
    """Explicit initial-condition controls, notably for the bootstrap marker."""
    return [
        {
            "world": "bootstrap_marker",
            "label": "M forced raw in x0 disables AB formation",
            "x0_override": (0, 0, 0),
            "target_world": "bootstrap_marker",
            "target_name": "AB",
        },
        {
            "world": "bootstrap_marker",
            "label": "M present in x0 reaches AB (formation possible)",
            "x0_override": (1, 0, 0),
            "target_world": "bootstrap_marker",
            "target_name": "AB",
        },
        {
            "world": "extension_only",
            "label": "R forced raw in x0 disables C capability",
            "x0_override": (0, 0),
            "target_world": "extension_only",
            "target_name": "C_active",
        },
    ]
