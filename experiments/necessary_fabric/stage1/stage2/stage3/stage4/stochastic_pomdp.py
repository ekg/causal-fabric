"""Stage-4 exact finite-horizon POMDP policy synthesis for noisy active probing
and pre-damage observation memory.

States are (original_role0, current_role1, sensor).  Observation is sensor only.
Goal is restoration of role1 to original_role (role0 equals original_role0).
A finite-horizon observation-history policy is optimized exactly via rational
belief-state dynamic programming over reachable belief simplexes.
"""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

State = Tuple[int, int, int]  # (orig, cur1, sensor)


def initial_belief() -> Dict[State, Fraction]:
    return {(0, 0, 0): Fraction(1, 2), (1, 0, 0): Fraction(1, 2)}


def goal(s: State) -> bool:
    return s[1] == s[0]


def observe(s: State) -> int:
    return s[2]


def pre_observe(s: State) -> int:
    return s[0]


def transition(s: State, action: str, flip_prob: Fraction) -> Dict[State, Fraction]:
    orig, cur1, sensor = s
    if action == "noop":
        return {s: Fraction(1)}
    if action == "set1":
        return {(orig, 1, sensor): Fraction(1)}
    if action == "clear1":
        return {(orig, 0, sensor): Fraction(1)}
    if action == "probe":
        correct = (orig, cur1, orig)
        flipped = (orig, cur1, 1 - orig)
        if flip_prob == 0:
            return {correct: Fraction(1)}
        if flip_prob == 1:
            return {flipped: Fraction(1)}
        return {correct: Fraction(1) - flip_prob, flipped: flip_prob}
    raise ValueError(action)


ACTIONS = ("clear1", "noop", "probe", "set1")


def _norm(b: Dict[State, Fraction]) -> Tuple[Tuple[State, Fraction], ...]:
    total = sum(b.values(), Fraction(0))
    if total == 0:
        raise ValueError("empty belief")
    return tuple(sorted((s, p / total) for s, p in b.items() if p > 0))


def solve_finite_horizon(
    belief: Dict[State, Fraction],
    horizon: int,
    flip_prob: Fraction,
) -> Dict[str, Any]:
    memo: Dict[Tuple[Tuple[Tuple[State, Fraction], ...], int], Tuple[Fraction, Dict[str, Any]]] = {}

    def norm(b: Dict[State, Fraction]) -> Tuple[Tuple[State, Fraction], ...]:
        return _norm(b)

    def value(b: Tuple[Tuple[State, Fraction], ...], h: int) -> Tuple[Fraction, Dict[str, Any]]:
        key = (b, h)
        if key in memo:
            return memo[key]
        bd = dict(b)
        if h == 0:
            v = sum((p for s, p in b if goal(s)), Fraction(0))
            rec = (v, {"stop": True, "horizon": 0, "goal_probability": str(v)})
            memo[key] = rec
            return rec
        best_v = None
        best_action = None
        best_branches = None
        for a in ACTIONS:
            joint: Dict[State, Fraction] = {}
            for s, p in b:
                for nxt, q in transition(s, a, flip_prob).items():
                    joint[nxt] = joint.get(nxt, Fraction(0)) + p * q
            by_obs: Dict[int, Dict[State, Fraction]] = {}
            for nxt, p in joint.items():
                if p > 0:
                    by_obs.setdefault(observe(nxt), {})[nxt] = p
            ev = Fraction(0)
            branches = {}
            for o, sub in sorted(by_obs.items()):
                mass = sum(sub.values(), Fraction(0))
                sub_norm = norm(sub)
                child_v, child_rec = value(sub_norm, h - 1)
                ev += mass * child_v
                branches[str(o)] = {"observation": o, "mass": str(mass), "belief": [[list(s), str(p)] for s, p in sub_norm], "policy": child_rec}
            if best_v is None or ev > best_v or (ev == best_v and a < str(best_action)):
                best_v = ev
                best_action = a
                best_branches = branches
        rec = (best_v if best_v is not None else Fraction(0), {
            "action": best_action,
            "remaining_horizon": h,
            "value": str(best_v),
            "branches": best_branches,
        })
        memo[key] = rec
        return rec

    b0 = norm(belief)
    v, tree = value(b0, horizon)
    return {
        "horizon": horizon,
        "optimal_success_probability": str(v),
        "initial_belief": [[list(s), str(p)] for s, p in b0],
        "policy_tree": tree,
        "belief_state_count": len({k[0] for k in memo}),
    }


def solve_with_pre_memory(horizon: int, flip_prob: Fraction) -> Dict[str, Any]:
    # Pre-damage observation reveals original class; policy may branch on it.
    roots = {}
    total = Fraction(0)
    for orig in (0, 1):
        belief = {(orig, 0, 0): Fraction(1)}
        res = solve_finite_horizon(belief, horizon, flip_prob)
        roots[str(orig)] = res
        total += Fraction(1, 2) * Fraction(res["optimal_success_probability"])
    return {
        "horizon": horizon,
        "flip_probability": str(flip_prob),
        "optimal_success_probability": str(total),
        "roots": roots,
    }


def build_study() -> Dict[str, Any]:
    worlds = {}
    for label, p in (("deterministic_probe", Fraction(0)),
                     ("noisy_probe_p1_4", Fraction(1, 4)),
                     ("noisy_probe_p1_2", Fraction(1, 2))):
        horizons = []
        for H in range(0, 5):
            res = solve_finite_horizon(initial_belief(), H, p)
            horizons.append({
                "horizon": H,
                "optimal_success_probability": res["optimal_success_probability"],
                "belief_state_count": res["belief_state_count"],
            })
        detail_H3 = solve_finite_horizon(initial_belief(), 3, p)
        worlds[label] = {
            "flip_probability": str(p),
            "horizon_values": horizons,
            "H3_detail": detail_H3,
        }
    # Pre-damage memory vs no memory on noisy p=1/4 at H=2,3,4.
    pre_comparison = []
    for H in (2, 3, 4):
        no_mem = solve_finite_horizon(initial_belief(), H, Fraction(1, 4))
        with_mem = solve_with_pre_memory(H, Fraction(1, 4))
        pre_comparison.append({
            "horizon": H,
            "no_pre_memory_success": no_mem["optimal_success_probability"],
            "with_pre_memory_success": with_mem["optimal_success_probability"],
            "pre_memory_strictly_better": Fraction(with_mem["optimal_success_probability"]) > Fraction(no_mem["optimal_success_probability"]),
        })
    return {
        "study": "finite_horizon_stochastic_pomdp_policy_synthesis",
        "world_model": "state=(orig_role0,current_role1,sensor); observation=sensor; goal=(current_role1==orig_role0); initial belief class0/class1 each 1/2 with current_role1=0; probe noisy copy of orig_role0 to sensor with flip probability p.",
        "actions": list(ACTIONS),
        "worlds": worlds,
        "pre_memory_comparison_p1_4": pre_comparison,
        "exact_method": "Finite-horizon belief-state dynamic programming over rational belief simplexes; observation-conditioned branches; exact Fractions.",
        "lesson": (
            "Finite-horizon adaptive stochastic probing improves restoration probability with horizon; "
            "noisy probe p=1/4 yields 3/4 at H=2 and higher with more observations; deterministic probe p=0 reaches 1; "
            "pre-damage observation memory gives probability 1 at H=1 while no-memory finite-horizon remains below 1."
        ),
        "scope": "Finite horizon, finite rational POMDP, deterministic observation-history policies; infinite-horizon/continuous-observation/undiscounted general stochastic controllers remain open/scoped.",
    }
