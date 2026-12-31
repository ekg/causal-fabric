"""Stage-2 policy-class characterization on exact finite local-event worlds.

Compares common open-loop repair words, deterministic state-feedback policies
depending only on the damaged state, observer-interface policies depending on
declared observations, and hidden-original-label policies.  Common-word
existence is exact by finite product-state BFS over all finite words.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

STAGE1 = Path(__file__).resolve().parent.parent
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))
from core import Event, World, apply_action, run_actions  # noqa: E402

State = Tuple[int, int]


def _lock():
    return lambda reads, old: old


def _const(v):
    return lambda reads, old: v


def policy_world(kind: str) -> World:
    if kind == "common_repair":
        events = {
            "noop": Event("noop", (), 0, _lock()),
            "scramble1": Event("scramble1", (0,), 1, lambda reads, old: reads[0]),
            "clear1": Event("clear1", (), 1, _const(0)),
            "erase0": Event("erase0", (), 0, _const(0)),
            "set0": Event("set0", (), 0, _const(1)),
        }
        return World(n=2, initial=(1, 0), events=events,
                     description="common-repair control (scramble1/clear1)")
    if kind == "noncollapsing":
        events = {
            "noop": Event("noop", (), 0, _lock()),
            "toggle0": Event("toggle0", (0,), 0, lambda reads, old: 1 - old),
            "toggle1": Event("toggle1", (1,), 1, lambda reads, old: 1 - old),
            "set0": Event("set0", (), 0, _const(1)),
            "clear0": Event("clear0", (), 0, _const(0)),
            "set1": Event("set1", (), 1, _const(1)),
            "clear1": Event("clear1", (), 1, _const(0)),
        }
        return World(n=2, initial=(0, 0), events=events,
                     description="noncollapsing damage pair: distinct damaged states, no common repair word")
    if kind == "collapsing":
        events = {
            "noop": Event("noop", (), 0, _lock()),
            "scramble1": Event("scramble1", (0,), 1, lambda reads, old: reads[0]),
            "clear1": Event("clear1", (), 1, _const(0)),
            "erase0": Event("erase0", (), 0, _const(0)),
            "set0": Event("set0", (), 0, _const(1)),
        }
        return World(n=2, initial=(1, 0), events=events,
                     description="collapsing damage pair: erase0 maps both distinguishable states to (0,0)")
    raise ValueError(kind)


def _damage_map(kind: str) -> Callable[[State], State]:
    if kind == "common_repair":
        return lambda s: (s[0], s[0])  # scramble1
    if kind == "noncollapsing":
        def d(s: State) -> State:
            if s == (0, 0):
                return (0, 1)  # D(s0) = (0,1)
            if s == (1, 1):
                return (1, 1)  # D(s1) = (1,1) = s1 (already restored)
            return s
        return d
    if kind == "collapsing":
        return lambda s: (0, s[1])  # erase0 maps (0,0),(1,0) -> (0,0)
    raise ValueError(kind)


def _states(kind: str) -> List[State]:
    if kind == "common_repair":
        return [(0, 0), (1, 0)]
    if kind == "noncollapsing":
        return [(0, 0), (1, 1)]
    if kind == "collapsing":
        return [(0, 0), (1, 0)]
    raise ValueError(kind)


def common_repair_word(
    world: World, damaged: Sequence[State], targets: Sequence[State]
) -> Optional[Tuple[str, ...]]:
    """Exact existence/uniqueness search over ALL finite common action words.

    Product-state BFS: state is a tuple of current world states, one per
    member of the group; an action must be enabled in all members and applies
    simultaneously.  Finite state space guarantees exact completeness.
    """
    start = tuple(damaged)
    goal = tuple(targets)
    if start == goal:
        return ()
    q = deque([start])
    parent: Dict[Tuple[State, ...], Tuple[Optional[Tuple[State, ...]], Optional[str]]] = {start: (None, None)}
    actions = world.actions()
    while q:
        cur = q.popleft()
        for a in actions:
            nxt_list = []
            ok = True
            for st in cur:
                ns = apply_action(world, st, a)
                if ns is None:
                    ok = False
                    break
                nxt_list.append(ns)
            if not ok:
                continue
            nxt = tuple(nxt_list)
            if nxt in parent:
                continue
            parent[nxt] = (cur, a)
            if nxt == goal:
                word: List[str] = []
                node = nxt
                while parent[node][0] is not None:
                    prev, act = parent[node]
                    word.append(act)  # type: ignore[arg-type]
                    node = prev  # type: ignore[assignment]
                return tuple(reversed(word))
            q.append(nxt)
    return None


def _group_policy(
    world: World,
    states: Sequence[State],
    damage: Callable[[State], State],
    key_fn: Callable[[State, State], Any],
) -> Dict[str, Any]:
    groups: Dict[Any, List[State]] = {}
    for s in states:
        d = damage(s)
        groups.setdefault(key_fn(s, d), []).append(s)
    witnesses = {}
    all_ok = True
    for key, group in sorted(groups.items(), key=lambda kv: repr(kv[0])):
        damaged = [damage(s) for s in group]
        word = common_repair_word(world, damaged, group)
        if word is None:
            all_ok = False
        witnesses[repr(key)] = {
            "group": [list(s) for s in group],
            "damaged": [list(d) for d in damaged],
            "repair_word": None if word is None else list(word),
            "possible": word is not None,
        }
    return {"possible": all_ok, "group_count": len(groups), "witnesses": witnesses}


def classify_world(kind: str) -> Dict[str, Any]:
    world = policy_world(kind)
    states = _states(kind)
    damage = _damage_map(kind)
    damaged_states = [damage(s) for s in states]
    # Common open-loop: one word for all S (group key constant).
    common_word = common_repair_word(world, damaged_states, states)
    common = {
        "possible": common_word is not None,
        "repair_word": None if common_word is None else list(common_word),
    }
    # Deterministic state-feedback policy: key is exact damaged state.
    feedback = _group_policy(world, states, damage, key_fn=lambda s, d: d)
    # Observer-interface policies.
    observer_full = _group_policy(world, states, damage,
                                  key_fn=lambda s, d: ("full", d))
    observer_site0 = _group_policy(world, states, damage,
                                   key_fn=lambda s, d: ("site0", d[0]))
    observer_coarse = _group_policy(world, states, damage,
                                    key_fn=lambda s, d: ("coarse",))
    # Hidden-label policy: key includes original-class label.
    hidden_label = _group_policy(world, states, damage,
                                 key_fn=lambda s, d: ("label", d, s))
    return {
        "world": kind,
        "description": world.description,
        "n_sites": world.n,
        "initial_state": list(world.initial),
        "action_count": len(world.actions()),
        "states": [list(s) for s in states],
        "damaged_states": [list(s) for s in damaged_states],
        "distinguishable_by_identity_observation": all(states[i] != states[j] for i in range(len(states)) for j in range(len(states)) if i != j),
        "common_open_loop": common,
        "state_feedback_policy": feedback,
        "observer_policy_full": observer_full,
        "observer_policy_site0": observer_site0,
        "observer_policy_coarse": observer_coarse,
        "hidden_label_policy": hidden_label,
        "comparison": {
            "common_word_possible": common["possible"],
            "state_feedback_possible": feedback["possible"],
            "observer_full_possible": observer_full["possible"],
            "observer_site0_possible": observer_site0["possible"],
            "observer_coarse_possible": observer_coarse["possible"],
            "hidden_label_possible": hidden_label["possible"],
        },
    }


def build_study() -> Dict[str, Any]:
    worlds = {kind: classify_world(kind) for kind in ("common_repair", "noncollapsing", "collapsing")}
    return {
        "study": "policy_class_characterization",
        "worlds": worlds,
        "policy_class_summary": {
            k: v["comparison"] for k, v in worlds.items()
        },
        "condition_lesson": (
            "Common-word retention injectivity extends to deterministic state-feedback policies "
            "depending only on the damaged state; a hidden original-class label evades collapsed-state "
            "impossibility; coarse observation interfaces fail where no common repair word exists; "
            "full observation/state feedback succeeds on noncollapsing damage."
        ),
        "lean_theorem": "state_feedback_policy_retains_distinction",
        "scope": "finite exact worlds; common-word existence exact via finite product-state BFS over all finite words",
    }
