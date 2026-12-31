"""Stage-3 exact adaptive observation-history repair-policy synthesis.

Uses finite belief-state AND-OR reachability over pairs (original state,
current hidden state) with observation histories after damage and optional
pre-damage observation memory.  Also builds an active-probe world where a
post-damage adaptive probe succeeds while one-step observation/common-word
policies fail.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
import sys
from pathlib import Path
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Sequence, Tuple

STAGE1 = Path(__file__).resolve().parents[2]
STAGE2 = Path(__file__).resolve().parent.parent
for p in (STAGE1, STAGE2):
    if str(p) not in sys.path:
        sys.path.append(str(p))
from core import Event, World, apply_action  # noqa: E402
import policy_classes  # noqa: E402

Pair = Tuple[Tuple[int, ...], Tuple[int, ...]]  # (original, current)
Belief = FrozenSet[Pair]


def active_probe_world() -> World:
    events = {
        "noop": Event("noop", (), 0, lambda reads, old: old),
        "probe": Event("probe", (0,), 2, lambda reads, old: reads[0]),
        "set0": Event("set0", (), 0, lambda reads, old: 1),
        "clear0": Event("clear0", (), 0, lambda reads, old: 0),
        "set1": Event("set1", (), 1, lambda reads, old: 1),
        "clear1": Event("clear1", (), 1, lambda reads, old: 0),
        "toggle1": Event("toggle1", (1,), 1, lambda reads, old: 1 - old),
    }
    return World(n=3, initial=(0, 0, 0), events=events,
                 description="three-site active probe: role sites0,1; sensor site2 copies site0 on probe")


def _action_list(world: World) -> Tuple[str, ...]:
    return world.actions()


def _group_action_possible(
    world: World,
    states: Sequence[Tuple[int, ...]],
    damage: Callable[[Tuple[int, ...], ...], Tuple[int, ...]],
    key_fn: Callable[[Tuple[int, ...], Tuple[int, ...]], Any],
    goal: Callable[[Tuple[int, ...], Tuple[int, ...]], bool],
) -> Tuple[bool, Dict[str, Any]]:
    groups: Dict[Any, List[Tuple[Tuple[int, ...], Tuple[int, ...]]]] = {}
    for s in states:
        d = damage(s)
        groups.setdefault(key_fn(s, d), []).append((s, d))
    ok = True
    witnesses = {}
    for key, pairs in sorted(groups.items(), key=lambda kv: repr(kv[0])):
        # Exact product BFS over current states, goal predicate per pair.
        start = tuple(cur for (_orig, cur) in pairs)
        origs = tuple(orig for (orig, _cur) in pairs)
        possible = False
        word_out = None
        if all(goal(origs[i], start[i]) for i in range(len(pairs))):
            possible, word_out = True, []
        else:
            q = deque([start])
            parent: Dict[Tuple[Tuple[int, ...], ...], Tuple[Optional[Tuple[Tuple[int, ...], ...]], Optional[str]]] = {start: (None, None)}
            while q and not possible:
                cur_tuple = q.popleft()
                for a in _action_list(world):
                    nxt = []
                    good = True
                    for st in cur_tuple:
                        ns = apply_action(world, st, a)
                        if ns is None:
                            good = False; break
                        nxt.append(ns)
                    if not good:
                        continue
                    nxt_t = tuple(nxt)
                    if nxt_t in parent:
                        continue
                    parent[nxt_t] = (cur_tuple, a)
                    if all(goal(origs[i], nxt_t[i]) for i in range(len(pairs))):
                        word = []
                        node = nxt_t
                        while parent[node][0] is not None:
                            prev, act = parent[node]
                            word.append(act); node = prev
                        word_out = list(reversed(word))
                        possible = True
                        q.clear()
                        break
                    q.append(nxt_t)
        if not possible:
            ok = False
        witnesses[repr(key)] = {
            "group": [list(o) for o in origs],
            "damaged": [list(c) for (_o, c) in pairs],
            "possible": possible,
            "repair_word": word_out,
        }
    return ok, {"possible": ok, "group_count": len(groups), "witnesses": witnesses}


def solve_adaptive_policy(
    world: World,
    states: Sequence[Tuple[int, ...]],
    damage: Callable[[Tuple[int, ...]], Tuple[int, ...]],
    obs: Callable[[Tuple[int, ...]], Any],
    goal: Callable[[Tuple[int, ...], Tuple[int, ...]], bool],
    use_pre_observation: bool = False,
    pre_obs: Optional[Callable[[Tuple[int, ...]], Any]] = None,
) -> Dict[str, Any]:
    """Exact finite belief-state AND-OR reachability synthesis.

    Beliefs are sets of (original, current) pairs consistent with the observed
    action/observation history.  At each belief the policy chooses one action;
    every possible observed successor belief must be winning.  Goal beliefs
    (all pairs satisfying the target predicate) may stop.
    """
    if pre_obs is None:
        pre_obs = obs
    # Initial observation classes and beliefs.
    init_groups: Dict[Any, set] = {}
    for s in states:
        d = damage(s)
        key = (pre_obs(s), obs(d)) if use_pre_observation else obs(d)
        init_groups.setdefault(key, set()).add((s, d))
    init_beliefs = {key: frozenset(vals) for key, vals in init_groups.items()}

    # Generate reachable beliefs by closure under actions/observations.
    reachable: Dict[Belief, List[Tuple[str, Dict[str, Belief]]]] = {}
    q = deque()
    for b in init_beliefs.values():
        if b not in reachable:
            reachable[b] = []
            q.append(b)
    while q:
        b = q.popleft()
        trans_list = []
        for a in _action_list(world):
            by_obs: Dict[Any, set] = {}
            valid = True
            for orig, cur in b:
                nxt = apply_action(world, cur, a)
                if nxt is None:
                    valid = False; break
                by_obs.setdefault(obs(nxt), set()).add((orig, nxt))
            if not valid:
                continue
            children = {k: frozenset(v) for k, v in by_obs.items()}
            trans_list.append((a, children))
            for child in children.values():
                if child not in reachable:
                    reachable[child] = []
                    q.append(child)
        reachable[b] = trans_list

    goal_beliefs = {b for b in reachable if all(goal(o, c) for (o, c) in b)}
    winning = set(goal_beliefs)
    rank: Dict[Belief, int] = {b: 0 for b in goal_beliefs}
    choice: Dict[Belief, Tuple[str, Dict[str, Belief]]] = {}
    changed = True
    while changed:
        changed = False
        for b, trans in reachable.items():
            if b in winning:
                continue
            best = None
            for a, children in trans:
                if all(child in winning for child in children.values()):
                    # Prefer action with minimal worst child rank.
                    worst = max((rank[c] for c in children.values()), default=0)
                    if best is None or worst < best[0]:
                        best = (worst, a, children)
            if best is not None:
                worst, a, children = best
                winning.add(b)
                rank[b] = worst + 1
                choice[b] = (a, children)
                changed = True

    def policy_tree(b: Belief, depth: int = 0) -> Dict[str, Any]:
        if b in goal_beliefs and (b not in choice or rank.get(b, 0) == 0):
            return {"stop": True, "belief": sorted([[list(o), list(c)] for o, c in b])}
        if b not in choice:
            return {"unwinnable": True}
        if depth > len(reachable) + 2:
            return {"cycle_guard": True}
        a, children = choice[b]
        return {
            "action": a,
            "belief": sorted([[list(o), list(c)] for o, c in b]),
            "branches": {repr(ok): policy_tree(children[ok], depth + 1) for ok in sorted(children, key=repr)},
        }

    initial_roots = {}
    for key, b in init_beliefs.items():
        initial_roots[repr(key)] = {
            "winning": b in winning,
            "worst_case_depth": rank.get(b),
            "policy_tree": policy_tree(b),
        }
    possible = all(b in winning for b in init_beliefs.values())
    return {
        "possible": possible,
        "initial_group_count": len(init_beliefs),
        "reachable_belief_count": len(reachable),
        "winning_belief_count": len(winning),
        "worst_case_actions": max((rank[b] for b in init_beliefs.values() if b in rank), default=None),
        "initial_roots": initial_roots,
    }


def _goal_role_equal(orig: Tuple[int, ...], cur: Tuple[int, ...]) -> bool:
    return cur[:2] == orig[:2]


def _mask_sensor(s: Tuple[int, ...]) -> Tuple[int]:
    return (s[2],)


def _identity(s: Tuple[int, ...]):
    return s


def _coarse(s: Tuple[int, ...]):
    return ("coarse",)


def analyze_active_probe() -> Dict[str, Any]:
    w = active_probe_world()
    S = [(0, 0, 0), (1, 1, 0)]
    damage = lambda s: (s[0], 0, 0)
    goal = _goal_role_equal
    common, _ = _group_action_possible(w, S, damage, lambda s, d: ("all",), goal)
    one_step_sensor, _ = _group_action_possible(w, S, damage, lambda s, d: ("sensor", _mask_sensor(d)), goal)
    one_step_full, _ = _group_action_possible(w, S, damage, lambda s, d: ("full", d), goal)
    adaptive_post = solve_adaptive_policy(w, S, damage, _mask_sensor, goal, use_pre_observation=False)
    adaptive_post_full = solve_adaptive_policy(w, S, damage, _identity, goal, use_pre_observation=False)
    adaptive_pre_post = solve_adaptive_policy(w, S, damage, _mask_sensor, goal, use_pre_observation=True, pre_obs=_identity)
    return {
        "world": w.description,
        "states": [list(s) for s in S],
        "damaged_states": [list(damage(s)) for s in S],
        "common_word_possible": common,
        "one_step_sensor_policy_possible": one_step_sensor,
        "one_step_full_state_feedback_possible": one_step_full,
        "adaptive_post_sensor_history_possible": adaptive_post["possible"],
        "adaptive_post_sensor_history": adaptive_post,
        "adaptive_post_full_history_possible": adaptive_post_full["possible"],
        "adaptive_pre_and_post_sensor_history_possible": adaptive_pre_post["possible"],
        "adaptive_pre_and_post_sensor_history": adaptive_pre_post,
    }


def analyze_stage2_world(kind: str, use_feedback_obs: str = "identity") -> Dict[str, Any]:
    w = policy_classes.policy_world(kind)
    S = policy_classes._states(kind)
    dmap = policy_classes._damage_map(kind)
    damage = lambda s: dmap((s[0], s[1]))
    goal = lambda orig, cur: cur == orig
    obs_full = lambda s: s
    obs_coarse = _coarse
    common, _ = _group_action_possible(w, S, damage, lambda s, d: ("all",), goal)
    one_step_full, _ = _group_action_possible(w, S, damage, lambda s, d: ("full", d), goal)
    one_step_coarse, _ = _group_action_possible(w, S, damage, lambda s, d: ("coarse",), goal)
    adapt_post_full = solve_adaptive_policy(w, S, damage, obs_full, goal, use_pre_observation=False)
    adapt_post_coarse = solve_adaptive_policy(w, S, damage, obs_coarse, goal, use_pre_observation=False)
    adapt_pre_full = solve_adaptive_policy(w, S, damage, obs_full, goal, use_pre_observation=True, pre_obs=obs_full)
    adapt_pre_coarse = solve_adaptive_policy(w, S, damage, obs_coarse, goal, use_pre_observation=True, pre_obs=obs_coarse)
    return {
        "world": w.description,
        "states": [list(s) for s in S],
        "damaged_states": [list(damage(s)) for s in S],
        "common_word_possible": common,
        "one_step_full_observation_possible": one_step_full,
        "one_step_coarse_observation_possible": one_step_coarse,
        "adaptive_post_full_history_possible": adapt_post_full["possible"],
        "adaptive_post_coarse_history_possible": adapt_post_coarse["possible"],
        "adaptive_pre_and_post_full_history_possible": adapt_pre_full["possible"],
        "adaptive_pre_and_post_coarse_history_possible": adapt_pre_coarse["possible"],
        "adaptive_post_full_history": adapt_post_full,
        "adaptive_pre_and_post_full_history": adapt_pre_full,
    }


def build_study() -> Dict[str, Any]:
    worlds = {
        "common_repair": analyze_stage2_world("common_repair"),
        "noncollapsing": analyze_stage2_world("noncollapsing"),
        "collapsing": analyze_stage2_world("collapsing"),
        "active_probe": analyze_active_probe(),
    }
    summary = {}
    for name, w in worlds.items():
        if name == "active_probe":
            summary[name] = {
                "common_word_possible": w["common_word_possible"],
                "one_step_sensor_policy_possible": w["one_step_sensor_policy_possible"],
                "one_step_full_state_feedback_possible": w["one_step_full_state_feedback_possible"],
                "adaptive_post_sensor_history_possible": w["adaptive_post_sensor_history_possible"],
                "adaptive_post_full_history_possible": w["adaptive_post_full_history_possible"],
                "adaptive_pre_and_post_sensor_history_possible": w["adaptive_pre_and_post_sensor_history_possible"],
            }
        else:
            summary[name] = {
                "common_word_possible": w["common_word_possible"],
                "one_step_full_observation_possible": w["one_step_full_observation_possible"],
                "one_step_coarse_observation_possible": w["one_step_coarse_observation_possible"],
                "adaptive_post_full_history_possible": w["adaptive_post_full_history_possible"],
                "adaptive_post_coarse_history_possible": w["adaptive_post_coarse_history_possible"],
                "adaptive_pre_and_post_full_history_possible": w["adaptive_pre_and_post_full_history_possible"],
                "adaptive_pre_and_post_coarse_history_possible": w["adaptive_pre_and_post_coarse_history_possible"],
            }
    return {
        "study": "adaptive_belief_state_policy_synthesis",
        "worlds": worlds,
        "summary": summary,
        "exact_method": "Finite belief-state AND-OR reachability closure; belief=(set of (original,current) pairs consistent with observation history); actions must have all observed successor beliefs winning; least fixed point yields exact solvability and minimal worst-case depth.",
        "lesson": (
            "Active probing with observation history succeeds where no common word or one-step sensor policy exists; "
            "pre-damage observation memory can recover a collapsed state if it distinguishes originals before damage; "
            "post-damage memory cannot recover distinctions erased by damage when observations coincide."
        ),
        "scope": "finite deterministic local-event worlds and exact finite observation-history controllers; arbitrary stochastic/continuous controllers open",
        "lean_theorems": ["history_policy_collapsed_prefix_cannot_restore_distinguishable"],
    }
