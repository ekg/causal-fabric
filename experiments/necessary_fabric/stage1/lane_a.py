"""Lane A: persistence, repair, closure and generativity operational profiles.

The concepts are operational descendants of Round 14/15 (organizational closure,
perturbation recovery, repair, recruitment/reproduction) but restated in the
finite asynchronous local-event framework of `core.py`, without a global clock.
"""
from __future__ import annotations
from fractions import Fraction
from typing import Any, Dict

from core import (
    Event, World, organizational_profile, periodic_persistence_profile,
    accumulation_profile, functional_replacement_profile,
)


def _const_rule(value: Any):
    return lambda reads, old: value


def _identity_rule():
    return lambda reads, old: old


def _flip_rule():
    return lambda reads, old: 1 - old


def dying_world() -> World:
    return World(
        n=2,
        initial=(1, 1),
        events={
            "noop": Event("noop", (), 0, _identity_rule()),
            "die0": Event("die0", (), 0, _const_rule(0)),
            "die1": Event("die1", (), 1, _const_rule(0)),
        },
        description="dying control: any single damage is unrecoverable and both sites can die",
    )


def static_world() -> World:
    return World(
        n=2,
        initial=(1, 1),
        events={
            "hold0": Event("hold0", (), 0, _identity_rule()),
            "hold1": Event("hold1", (), 1, _identity_rule()),
        },
        description="static control: preserves active sites by doing nothing",
    )


def noisy_non_generative_world() -> World:
    return World(
        n=2,
        initial=(1, 0),
        events={
            "hold0": Event("hold0", (), 0, _identity_rule()),
            "noise1": Event("noise1", (), 1, _flip_rule()),
        },
        description="noisy non-generative control: site 1 endlessly toggles without new organizational role",
    )


def repair_world() -> World:
    return World(
        n=2,
        initial=(1, 1),
        events={
            "noop": Event("noop", (), 0, _identity_rule()),
            "damage0": Event("damage0", (), 0, _const_rule(0)),
            "damage1": Event("damage1", (), 1, _const_rule(0)),
            "repair0": Event("repair0", (1,), 0, lambda reads, old: 1 if reads[0] == 1 else None),
            "repair1": Event("repair1", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else None),
        },
        description="single-site-damage recoverable organization with local copy repair",
    )


def reproductive_repair_world() -> World:
    return World(
        n=3,
        initial=(1, 0, 0),
        events={
            "noop": Event("noop", (), 0, _identity_rule()),
            "reproduce1": Event("reproduce1", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else None),
            "reproduce2": Event("reproduce2", (1,), 2, lambda reads, old: 1 if reads[0] == 1 else None),
            "damage1": Event("damage1", (), 1, _const_rule(0)),
            "damage2": Event("damage2", (), 2, _const_rule(0)),
            "repair1": Event("repair1", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else None),
            "repair2": Event("repair2", (1,), 2, lambda reads, old: 1 if reads[0] == 1 else None),
        },
        description="generative control: local copy creates new active roles that can be repaired",
    )



def oscillator_world() -> World:
    return World(
        n=2,
        initial=(1, 1),
        events={
            "toggle0": Event("toggle0", (0,), 0, lambda reads, old: 1 - old),
            "hold1": Event("hold1", (), 1, lambda reads, old: old),
        },
        description="periodic persistence control: marker site1 held while site0 oscillates",
    )


def replacement_world() -> World:
    return World(
        n=2,
        initial=(1, 0),
        events={
            "noop": Event("noop", (), 0, _identity_rule()),
            "set1": Event("set1", (0,), 1, lambda reads, old: 1 if reads[0] == 1 else None),
            "clear0": Event("clear0", (), 0, _const_rule(0)),
        },
        description="representation replacement: active role marker moves from site0 encoding to site1 encoding",
    )

def build_lane() -> Dict[str, Any]:
    profiles = {}
    dying = dying_world()
    profiles["dying"] = organizational_profile(
        dying, dying.initial, (0, 1),
        org_predicate=lambda s: s[0] == 1 and s[1] == 1,
        damage_events=("die0", "die1"),
        repair_actions=("noop",),
        repair_budget=Fraction(4),
        internal_actions=("noop",),
    )
    static = static_world()
    profiles["static"] = organizational_profile(
        static, static.initial, (0, 1),
        org_predicate=lambda s: s[0] == 1 and s[1] == 1,
        damage_events=(),
        repair_actions=("hold0", "hold1"),
        repair_budget=Fraction(4),
        internal_actions=("hold0", "hold1"),
    )
    noisy = noisy_non_generative_world()
    profiles["noisy_non_generative"] = organizational_profile(
        noisy, noisy.initial, (0,),
        org_predicate=lambda s: s[0] == 1,
        damage_events=("hold0",),
        repair_actions=("hold0",),
        repair_budget=Fraction(4),
        internal_actions=("hold0", "noise1"),
    )
    repair = repair_world()
    profiles["repair"] = organizational_profile(
        repair, repair.initial, (0, 1),
        org_predicate=lambda s: s[0] == 1 and s[1] == 1,
        damage_events=("damage0", "damage1"),
        repair_actions=("noop", "repair0", "repair1"),
        repair_budget=Fraction(4),
        internal_actions=("noop", "repair0", "repair1"),
    )
    repro = reproductive_repair_world()
    profiles["reproductive_repair"] = organizational_profile(
        repro, repro.initial, (0, 1, 2),
        org_predicate=lambda s: s[0] == 1,
        damage_events=("damage1", "damage2"),
        repair_actions=("noop", "repair1", "repair2"),
        repair_budget=Fraction(4),
        internal_actions=("noop", "reproduce1", "reproduce2", "repair1", "repair2"),
    )
    osc = oscillator_world()
    periodic = periodic_persistence_profile(
        osc, osc.initial, org_predicate=lambda st: st[1] == 1,
        internal_actions=("toggle0", "hold1"),
    )
    repl = replacement_world()
    replacement = functional_replacement_profile(
        repl, repl.initial,
        org_predicate=lambda st: any(st),
        role_readout=lambda st: 1 if any(st) else 0,
        replacement_actions=("noop", "set1", "clear0"),
    )
    accumulation = accumulation_profile(
        repro, repro.initial, active_sites=(0, 1, 2),
        internal_actions=("noop", "reproduce1", "reproduce2", "repair1", "repair2"),
    )
    summary = {
        name: {
            "closed_internal": p["closed_internal"],
            "recoverable_from_each_single_damage": p["recoverable_from_each_single_damage"],
            "max_repair_cost": p["max_repair_cost"],
            "new_structure_reachable": p["new_structure_reachable"],
            "generative": p["generative"],
            "reachable_state_count": p["reachable_state_count"],
        }
        for name, p in profiles.items()
    }
    return {
        "lane": "A_persistence_generativity_repair",
        "lineage": "Round 14 organizational closure/repair/recruitment and Round 15 endogenous repair/restoration, recast without global time.",
        "profiles": profiles,
        "summary": summary,
        "expected_summary": {
            "dying": {"closed_internal": True, "recoverable_from_each_single_damage": False, "generative": False},
            "static": {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": False},
            "noisy_non_generative": {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": False},
            "repair": {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": False},
            "reproductive_repair": {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": True},
        },
        "richer_profiles": {
            "periodic": periodic,
            "functional_replacement": replacement,
            "accumulation": accumulation,
        },
        "formalization_note": (
            "Definitions now include periodic recurrence, functional replacement under a role readout, "
            "strictly expanding accumulation chains, and adaptive causal network topology registers."
        ),
        "negative_control_lesson": (
            "Reachable activity/state count alone is not generativity: the noisy control has two reachable states "
            "but no new active organizational role; the static control is closed and damage-vacuously recoverable "
            "but creates nothing."
        ),
    }
