#!/usr/bin/env python3
"""Independent checker for E6 results.

Recomputes all laws, policy laws, and exact KL certificates from the world
definitions using a separately written recursion (does not call the history,
policy, or KL helpers in ``e6_core``), then compares every reported exact value
in ``data/e6_results.json``.  Standard library only; no files written.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd
import json
import os
import sys
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from e6_core import (
    make_w_charge,
    make_w_depth,
    make_w_flag,
    make_w_flag_build,
    make_w_ladder,
    make_w_raw,
    make_w_reuse,
    make_w_site,
    make_w_tri,
)

CHECKS = 0
FAILURES: List[str] = []


def fstr(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0


def check(cond: bool, label: str) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    if not cond:
        FAILURES.append(label)


def check_eq(got: Any, want: Any, label: str) -> None:
    check(got == want, f"{label}: got {got!r}, want {want!r}")


# --- independent enumeration ------------------------------------------------

def enum_fixed(world: Any, L: int) -> List[Tuple[Tuple[str, ...], Tuple[Any, ...]]]:
    out: List[Tuple[Tuple[str, ...], Tuple[Any, ...]]] = []

    def go(state: Any, word: Tuple[str, ...], states: Tuple[Any, ...]) -> None:
        if len(word) == L:
            out.append((word, states))
            return
        for a in world.enabled(state):
            nxt = world.apply(state, a)
            if nxt is not None:
                go(nxt, word + (a,), states + (nxt,))

    go(world.initial, (), (world.initial,))
    return out


def enum_terminal(world: Any) -> List[Tuple[Tuple[str, ...], Tuple[Any, ...]]]:
    out: List[Tuple[Tuple[str, ...], Tuple[Any, ...]]] = []

    def go(state: Any, word: Tuple[str, ...], states: Tuple[Any, ...]) -> None:
        en = world.enabled(state)
        if world.is_terminal(state) or not en:
            out.append((word, states))
            return
        for a in en:
            nxt = world.apply(state, a)
            if nxt is not None:
                go(nxt, word + (a,), states + (nxt,))

    go(world.initial, (), (world.initial,))
    return out


def enum_world(world: Any, length: Optional[int]) -> List[Tuple[Tuple[str, ...], Tuple[Any, ...]]]:
    return enum_terminal(world) if length is None else enum_fixed(world, length)


def weights(
    world: Any,
    recs: Sequence[Tuple[Tuple[str, ...], Tuple[Any, ...]]],
    require_probability_law: bool = True,
) -> Dict[Tuple[str, ...], Dict[str, Any]]:
    """Raw UE/US/UH weights for ``recs``.

    ``require_probability_law=True`` (default) keeps the original check that
    the raw UE and US totals are probability laws (total mass 1).  With
    ``require_probability_law=False`` the raw totals may be subprobability
    completion masses in ``(0, 1]`` (fixed-horizon truncation with early
    termination); mass outside ``(0, 1]`` is rejected.
    """
    out: Dict[Tuple[str, ...], Dict[str, Any]] = {}
    n = len(recs)
    for word, states in recs:
        p_ue = Fraction(1)
        p_us = Fraction(1)
        prod = 1
        for t, a in enumerate(word):
            en = world.enabled(states[t])
            by_site: Dict[int, List[str]] = {}
            for e in en:
                by_site.setdefault(world.site_of_action(e), []).append(e)
            site = world.site_of_action(a)
            p_ue *= Fraction(1, len(en))
            p_us *= Fraction(1, len(by_site) * len(by_site[site]))
            prod *= len(en)
        out[word] = {
            "P_UE": p_ue,
            "P_US": p_us,
            "P_UH": Fraction(1, n),
            "product": prod,
            "goal": world.is_goal(word, states),
            "states": states,
        }
    z_ue = sum(v["P_UE"] for v in out.values())
    z_us = sum(v["P_US"] for v in out.values())
    z_uh = sum(v["P_UH"] for v in out.values())
    if require_probability_law:
        if z_ue != 1:
            raise AssertionError("UE weights do not sum to 1")
        if z_us != 1:
            raise AssertionError("US weights do not sum to 1")
    else:
        for label, z in (("UE", z_ue), ("US", z_us)):
            if not (0 < z <= 1):
                raise AssertionError(f"{label} raw completion mass outside (0, 1]")
    if z_uh != 1:
        raise AssertionError("UH weights do not sum to 1")
    return out


def lump(weights_map: Mapping[Tuple[str, ...], Dict[str, Any]], key: str) -> Dict[Tuple[str, ...], Fraction]:
    return {w: v[key] for w, v in weights_map.items()}


def goal_mass(law: Mapping[Tuple[str, ...], Fraction], weights_map: Mapping[Tuple[str, ...], Dict[str, Any]]) -> Fraction:
    return sum((p for w, p in law.items() if weights_map[w]["goal"]), Fraction(0))


def cond_law(law: Mapping[Tuple[str, ...], Fraction], weights_map: Mapping[Tuple[str, ...], Dict[str, Any]]) -> Dict[Tuple[str, ...], Fraction]:
    q = goal_mass(law, weights_map)
    return {w: p / q for w, p in law.items() if weights_map[w]["goal"] and p > 0}


def kl_cert(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction]) -> Tuple[Fraction, int]:
    if sum(P.values()) != 1 or sum(Q.values()) != 1:
        raise AssertionError("laws not normalized")
    D = 1
    for p in P.values():
        if p > 0:
            D = lcm(D, p.denominator)
    R = Fraction(1)
    for w, p in P.items():
        if p == 0:
            continue
        q = Q[w]
        if q <= 0:
            raise AssertionError("support violation")
        n = p * D
        if n.denominator != 1:
            raise AssertionError("noninteger exponent")
        R *= (p / q) ** n.numerator
    return R, D


def kl_eq(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction], c: Any) -> bool:
    R, D = kl_cert(P, Q)
    return R == Fraction(c) ** D


def kl_cmp(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction], c: Any) -> int:
    R, D = kl_cert(P, Q)
    rhs = Fraction(c) ** D
    return (R > rhs) - (R < rhs)


def tv(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction]) -> Fraction:
    return sum((abs(P.get(w, Fraction(0)) - Q.get(w, Fraction(0))) for w in set(P) | set(Q)), Fraction(0)) / 2


def prefix_dist(weights_map: Mapping[Tuple[str, ...], Dict[str, Any]], prefix: Tuple[str, ...], key: str) -> Dict[str, Fraction]:
    matched = [(w, v[key]) for w, v in weights_map.items() if w[: len(prefix)] == prefix and len(w) > len(prefix)]
    tot = sum((p for _w, p in matched), Fraction(0))
    out: Dict[str, Fraction] = {}
    for w, p in matched:
        a = w[len(prefix)]
        out[a] = out.get(a, Fraction(0)) + p
    return {a: p / tot for a, p in out.items()}


def enum_policy(
    world: Any,
    kernel: Callable[[Any, Tuple[str, ...]], Mapping[str, Fraction]],
    length: Optional[int],
    stats: Optional[Dict[str, Any]] = None,
) -> Dict[Tuple[str, ...], Fraction]:
    """Independent policy enumeration.

    With ``length=None`` enumerate maximal terminal histories (unchanged).
    With a fixed ``length`` a branch reaching a terminal state or a state with
    no enabled events before ``length`` is dropped: it contributes no length-L
    history and the kernel is not called there.  ``stats`` records completion
    mass, early-termination mass/deficit and dropped branches.
    """
    out: Dict[Tuple[str, ...], Fraction] = {}
    dropped: List[Dict[str, Any]] = []

    def go(state: Any, word: Tuple[str, ...], p: Fraction) -> None:
        if length is not None:
            if len(word) == length:
                out[word] = out.get(word, Fraction(0)) + p
                return
            en_now = world.enabled(state)
            is_term = world.is_terminal(state)
            if is_term or not en_now:
                dropped.append(
                    {
                        "word": word,
                        "state": state,
                        "P": p,
                        "depth": len(word),
                        "reason": "terminal" if is_term else "no_enabled_events",
                    }
                )
                return
        else:
            en_now = world.enabled(state)
            if world.is_terminal(state) or not en_now:
                out[word] = out.get(word, Fraction(0)) + p
                return
        en = world.enabled(state)
        if not en:
            raise AssertionError("nonterminal state has no enabled action")
        dist = kernel(state, word)
        if set(dist) - set(en):
            raise AssertionError("kernel uses disabled action")
        if any(Fraction(v) < 0 for v in dist.values()):
            raise AssertionError("negative probability")
        if sum((Fraction(v) for v in dist.values()), Fraction(0)) != 1:
            raise AssertionError("kernel not normalized")
        for a, prob in dist.items():
            prob = Fraction(prob)
            if prob:
                nxt = world.apply(state, a)
                if nxt is None:
                    raise AssertionError("disabled action with positive probability")
                go(nxt, word + (a,), p * prob)

    go(world.initial, (), Fraction(1))
    completion = sum(out.values(), Fraction(0))
    early = sum((d["P"] for d in dropped), Fraction(0))
    if completion + early != 1:
        raise AssertionError("policy branch accounting does not sum to 1")
    if stats is not None:
        stats.clear()
        stats.update(
            {
                "history_count": len(out),
                "completion_mass": completion,
                "early_termination_mass": early,
                "early_termination_deficit": Fraction(1) - completion,
                "early_terminated_branches": dropped,
            }
        )
    return out


def uniform_ue_kernel_ind(world: Any) -> Callable[[Any, Tuple[str, ...]], Dict[str, Fraction]]:
    def kernel(state: Any, _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        en = world.enabled(state)
        return {a: Fraction(1, len(en)) for a in en}

    return kernel


def uniform_us_kernel_ind(world: Any) -> Callable[[Any, Tuple[str, ...]], Dict[str, Fraction]]:
    def kernel(state: Any, _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        by_site: Dict[int, List[str]] = {}
        for a in world.enabled(state):
            by_site.setdefault(world.site_of_action(a), []).append(a)
        n_sites = len(by_site)
        return {
            a: Fraction(1, n_sites * len(acts))
            for acts in by_site.values()
            for a in acts
        }

    return kernel


def hit_ue(world: Any, state: Any, memo: Dict[Any, Fraction]) -> Fraction:
    if state in memo:
        return memo[state]
    if world.goal_state is not None and world.goal_state(state):
        memo[state] = Fraction(1)
        return memo[state]
    en = world.enabled(state)
    if not en:
        memo[state] = Fraction(0)
        return memo[state]
    val = sum((hit_ue(world, world.apply(state, a), memo) for a in en), Fraction(0)) / len(en)
    memo[state] = val
    return val


def doob_kernel_ind(world: Any) -> Callable[[Any, Tuple[str, ...]], Dict[str, Fraction]]:
    memo: Dict[Any, Fraction] = {}

    def kernel(state: Any, _word: Tuple[str, ...]) -> Dict[str, Fraction]:
        en = world.enabled(state)
        h = hit_ue(world, state, memo)
        if h == 0:
            return {a: Fraction(1, len(en)) for a in en}
        return {a: Fraction(1, len(en)) * hit_ue(world, world.apply(state, a), memo) / h for a in en}

    return kernel


def max_enabled(world: Any) -> int:
    seen = {world.initial}
    stack = [world.initial]
    best = 0
    while stack:
        s = stack.pop()
        en = world.enabled(s)
        best = max(best, len(en))
        if world.is_terminal(s):
            continue
        for a in en:
            nxt = world.apply(s, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return best


def reachable_states_ind(world: Any) -> List[Any]:
    seen = {world.initial}
    stack = [world.initial]
    while stack:
        s = stack.pop()
        if world.is_terminal(s):
            continue
        for a in world.enabled(s):
            nxt = world.apply(s, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return sorted(seen)


def reach_probability_ind(
    world: Any,
    kernel: Callable[[Any, Tuple[str, ...]], Mapping[str, Fraction]],
    target: Any,
    state: Any = None,
    depth: int = 0,
) -> Fraction:
    if state is None:
        state = world.initial
    if depth > 64:
        raise AssertionError("reachability depth exceeded")
    if state == target:
        return Fraction(1)
    en = world.enabled(state)
    if not en or world.is_terminal(state):
        return Fraction(0)
    total = Fraction(0)
    for a, prob in kernel(state, ()).items():
        prob = Fraction(prob)
        if prob:
            nxt = world.apply(state, a)
            if nxt is None:
                raise AssertionError("disabled action with positive probability")
            total += prob * reach_probability_ind(world, kernel, target, nxt, depth + 1)
    return total


# --- data comparison helpers ------------------------------------------------

def check_dict_words(reported: Mapping[str, Any], weights_map: Mapping[Tuple[str, ...], Dict[str, Any]], label: str) -> None:
    check_eq(len(reported), len(weights_map), f"{label} word count")
    for w, v in weights_map.items():
        key = " ".join(w)
        check(key in reported, f"{label} has word {key}")
        if key not in reported:
            continue
        r = reported[key]
        check_eq(r["P_UE"], fstr(v["P_UE"]), f"{label} {key} UE")
        check_eq(r["P_US"], fstr(v["P_US"]), f"{label} {key} US")
        check_eq(r["P_UH"], fstr(v["P_UH"]), f"{label} {key} UH")
        check_eq(bool(r["goal"]), bool(v["goal"]), f"{label} {key} goal")


# --- fixed-horizon early-termination block validation / tamper probes ------

FIXED_HORIZON_REQUIRED_KEYS = (
    "word_weights",
    "completion_mass",
    "early_termination_mass_defect",
    "is_probability_law",
    "raw_goal_mass",
    "raw_goal_conditional_law",
    "normalized_law",
    "normalized_goal_probability",
    "normalized_goal_conditional_law",
    "normalized_forcing_KL_is_log2",
    "terminal_history_comparison",
    "uniform_policy_api",
)


def validate_uniform_policy_block(api: Mapping[str, Any], goal_word: str) -> List[str]:
    """Invariants for the ``uniform_policy_api`` sub-block of ladder4 horizon 4.

    Enforces for both UE and US: exactly two length-4 histories (all-good goal
    path and last-stage poison); raw P=1/16 each, raw total/completion mass
    1/8; normalized P^cond=1/2 each; raw goal mass 1/16; normalized
    (completion-conditioned) goal probability 1/2; goal-conditional mass 1 on
    the unique goal word; early-termination mass/deficit 7/8 with dropped
    stage-0/1/2 poison branches of masses 1/2, 1/4, 1/8 at terminal state 5;
    and UE/US policy values coincide.
    """
    errs: List[str] = []
    if not isinstance(api, Mapping):
        return ["uniform_policy_api is not a mapping"]
    expected_words = {
        goal_word,
        " ".join(("good_0", "good_1", "good_2", "bad_3_1")),
    }
    expected_dropped = {
        "bad_0_1": Fraction(1, 2),
        "good_0 bad_1_1": Fraction(1, 4),
        "good_0 good_1 bad_2_1": Fraction(1, 8),
    }
    required = (
        "history_count",
        "histories",
        "raw_law_total_mass",
        "normalized_law",
        "raw_goal_mass",
        "normalized_goal_probability",
        "normalized_goal_conditional_law",
        "completion_mass",
        "early_termination_mass",
        "early_termination_deficit",
        "early_terminated_branches",
    )
    for label in ("UE", "US"):
        if label not in api:
            errs.append(f"uniform_policy_api missing {label}")
            continue
        entry = api[label]
        if not isinstance(entry, Mapping):
            errs.append(f"uniform_policy_api {label} is not a mapping")
            continue
        missing = [key for key in required if key not in entry]
        if missing:
            errs.append(f"uniform_policy_api {label} missing keys: {missing}")
            continue
        try:
            hist = {w: Fraction(p) for w, p in entry["histories"].items()}
            if int(entry["history_count"]) != 2:
                errs.append(f"uniform_policy_api {label} history_count must be 2")
            if set(hist) != expected_words:
                errs.append(f"uniform_policy_api {label} histories support mismatch")
            if any(p != Fraction(1, 16) for p in hist.values()):
                errs.append(f"uniform_policy_api {label} raw P must be 1/16 per word")
            raw_total = sum(hist.values(), Fraction(0))
            if raw_total != Fraction(1, 8):
                errs.append(f"uniform_policy_api {label} raw total mass must be 1/8")
            if Fraction(entry["raw_law_total_mass"]) != raw_total:
                errs.append(f"uniform_policy_api {label} raw_law_total_mass != history sum")
            z = Fraction(entry["completion_mass"])
            if z != raw_total:
                errs.append(f"uniform_policy_api {label} completion_mass != history sum")
            if z != Fraction(1, 8):
                errs.append(f"uniform_policy_api {label} completion_mass must be 1/8")
            early_mass = Fraction(entry["early_termination_mass"])
            deficit = Fraction(entry["early_termination_deficit"])
            if early_mass != Fraction(1) - z:
                errs.append(f"uniform_policy_api {label} early_termination_mass != 1 - Z")
            if deficit != Fraction(1) - z:
                errs.append(f"uniform_policy_api {label} early_termination_deficit != 1 - Z")
            if early_mass != Fraction(7, 8) or deficit != Fraction(7, 8):
                errs.append(f"uniform_policy_api {label} early termination mass/deficit must be 7/8")
            norm = {w: Fraction(p) for w, p in entry["normalized_law"].items()}
            if sum(norm.values(), Fraction(0)) != 1:
                errs.append(f"uniform_policy_api {label} normalized_law does not sum to 1")
            if set(norm) != set(hist):
                errs.append(f"uniform_policy_api {label} normalized_law support mismatch")
            for w in set(norm) & set(hist):
                if z <= 0 or norm[w] != hist[w] / z:
                    errs.append(f"uniform_policy_api {label} normalized_law {w} != raw/Z")
            if any(p != Fraction(1, 2) for p in norm.values()):
                errs.append(f"uniform_policy_api {label} normalized P must be 1/2 per word")
            raw_goal = Fraction(entry["raw_goal_mass"])
            if raw_goal != hist.get(goal_word, Fraction(0)):
                errs.append(f"uniform_policy_api {label} raw_goal_mass != goal word raw weight")
            if raw_goal != Fraction(1, 16):
                errs.append(f"uniform_policy_api {label} raw_goal_mass must be 1/16")
            norm_goal = Fraction(entry["normalized_goal_probability"])
            if z <= 0 or norm_goal != raw_goal / z:
                errs.append(f"uniform_policy_api {label} normalized_goal_probability != raw_goal/Z")
            if norm_goal != Fraction(1, 2):
                errs.append(f"uniform_policy_api {label} normalized_goal_probability must be 1/2")
            cond = {
                w: Fraction(p)
                for w, p in entry["normalized_goal_conditional_law"].items()
            }
            if cond != {goal_word: Fraction(1)}:
                errs.append(
                    f"uniform_policy_api {label} normalized_goal_conditional_law must put mass 1 on goal word"
                )
            dropped = entry["early_terminated_branches"]
            if not isinstance(dropped, list) or len(dropped) != 3:
                errs.append(f"uniform_policy_api {label} must list three early-terminated branches")
            else:
                dmap = {}
                for d in dropped:
                    wkey = " ".join(d.get("word", []))
                    dmap[wkey] = Fraction(d["P"])
                    if d.get("reason") != "terminal":
                        errs.append(f"uniform_policy_api {label} early branch {wkey} reason must be terminal")
                    if list(d.get("state", [])) != [5]:
                        errs.append(f"uniform_policy_api {label} early branch {wkey} state must be [5]")
                if dmap != expected_dropped:
                    errs.append(f"uniform_policy_api {label} early-terminated branch masses mismatch")
                if sum(dmap.values(), Fraction(0)) != Fraction(1) - z:
                    errs.append(f"uniform_policy_api {label} early branch masses != 1 - Z")
        except (KeyError, ValueError, TypeError, ZeroDivisionError, AttributeError) as exc:
            errs.append(f"malformed uniform_policy_api {label}: {exc}")
    if "UE" in api and "US" in api and api["UE"] != api["US"]:
        errs.append("uniform_policy_api UE and US entries must coincide")
    return errs


def validate_fixed_horizon_block(block: Mapping[str, Any]) -> List[str]:
    """Return invariant violations for the fixed-horizon ladder4 data block.

    Enforces: raw completion masses 1/8 (UE/US) and 1 (UH); is_probability_law
    flags match mass == 1; normalized_law is a probability law equal to
    P^raw/Z; goal-conditional laws put mass 1 on the unique goal word;
    normalized forcing KL is log2 2; the terminal-history comparison is a
    probability law with q_UE = q_US = 1/16 and forcing KL log2 16; and the
    uniform UE/US policy evaluation sub-block invariants.
    """
    errs: List[str] = []
    if not isinstance(block, Mapping):
        return ["block is not a mapping"]
    for key in FIXED_HORIZON_REQUIRED_KEYS:
        if key not in block:
            errs.append(f"missing key: {key}")
    if errs:
        return errs
    goal_word = " ".join(block.get("goal_word", []))
    try:
        cm = {k: Fraction(block["completion_mass"][k]) for k in ("P_UE", "P_US", "P_UH")}
        is_law = block["is_probability_law"]
        ww = block["word_weights"]
        z = {
            k: sum((Fraction(v[k]) for v in ww.values()), Fraction(0))
            for k in ("P_UE", "P_US", "P_UH")
        }
        for k in ("P_UE", "P_US", "P_UH"):
            if z[k] != cm[k]:
                errs.append(f"raw {k} word sum {z[k]} != completion_mass {cm[k]}")
            if bool(is_law.get(k)) != (cm[k] == 1):
                errs.append(f"is_probability_law {k} inconsistent with mass {cm[k]}")
        if cm["P_UE"] != Fraction(1, 8) or cm["P_US"] != Fraction(1, 8):
            errs.append("raw UE/US completion mass must be 1/8")
        if cm["P_UH"] != 1:
            errs.append("P_UH completion mass must be 1")
        if not errs:
            for k in ("P_UE", "P_US", "P_UH"):
                norm = {w: Fraction(p) for w, p in block["normalized_law"][k].items()}
                if sum(norm.values(), Fraction(0)) != 1:
                    errs.append(f"normalized_law {k} does not sum to 1")
                if set(norm) != set(ww):
                    errs.append(f"normalized_law {k} support mismatch")
                for w in set(norm) & set(ww):
                    if norm[w] != Fraction(ww[w][k]) / cm[k]:
                        errs.append(f"normalized_law {k} {w} != raw/Z")
                cond = {
                    w: Fraction(p)
                    for w, p in block["normalized_goal_conditional_law"][k].items()
                }
                if goal_word not in cond:
                    errs.append(f"normalized goal conditional {k} missing goal word")
                elif cond[goal_word] != 1:
                    errs.append(f"normalized goal conditional {k} goal mass {cond[goal_word]} != 1")
                if sum(cond.values(), Fraction(0)) != 1:
                    errs.append(f"normalized goal conditional {k} not normalized")
                raw_cond = {
                    w: Fraction(p)
                    for w, p in block["raw_goal_conditional_law"][k].items()
                }
                if raw_cond != {goal_word: Fraction(1)}:
                    errs.append(f"raw goal conditional {k} is not delta on unique goal word")
                raw_gm = Fraction(block["raw_goal_mass"][k])
                if goal_word in ww and raw_gm != Fraction(ww[goal_word][k]):
                    errs.append(f"raw_goal_mass {k} != goal word raw weight")
                norm_gm = Fraction(block["normalized_goal_probability"][k])
                if norm_gm != raw_gm / cm[k]:
                    errs.append(f"normalized_goal_probability {k} != raw/Z")
                if not (0 < norm_gm <= 1):
                    errs.append(f"normalized_goal_probability {k} outside (0, 1]")
        if Fraction(block["normalized_forcing_KL_is_log2"]) != 2:
            errs.append("normalized forcing KL must be log2 2")
        term = block["terminal_history_comparison"]
        if int(term.get("terminal_history_count", -1)) != 5:
            errs.append("terminal history count must be 5")
        if (
            Fraction(term["completion_mass"]["P_UE"]) != 1
            or Fraction(term["completion_mass"]["P_US"]) != 1
        ):
            errs.append("terminal completion masses must be 1")
        if (
            Fraction(term["q"]["P_UE"]) != Fraction(1, 16)
            or Fraction(term["q"]["P_US"]) != Fraction(1, 16)
        ):
            errs.append("terminal q_UE/q_US must be 1/16")
        if Fraction(term["forcing_KL_is_log2"]) != 16:
            errs.append("terminal forcing KL must be log2 16")
        if term.get("goal_conditional_law") != {goal_word: "1"}:
            errs.append("terminal goal conditional law must put mass 1 on goal word")
    except (KeyError, ValueError, TypeError, ZeroDivisionError, AttributeError) as exc:
        errs.append(f"malformed fixed-horizon block: {exc}")
    if "uniform_policy_api" in block:
        errs.extend(validate_uniform_policy_block(block["uniform_policy_api"], goal_word))
    return errs


def run_fixed_horizon_tamper_probes(block: Mapping[str, Any]) -> Tuple[int, int, List[str]]:
    """Tamper with copies of the fixed-horizon block; return probe summary.

    Returns ``(n_probes, n_rejected, labels_not_rejected)``.  Probes cover a
    wrong raw completion mass, treating subprobability raw weights as a
    normalized law, claiming the raw UE weights are a probability law, a wrong
    normalized goal probability, wrong terminal-history comparison values, and
    wrong uniform-policy sub-block values (raw total mass, raw subprobability
    substituted for the normalized law, normalized goal probability claimed 1,
    completion mass claimed 1, zeroed early-termination mass, wrong
    goal-conditional word, and mismatched UE/US entries).
    """

    def copy_block() -> Dict[str, Any]:
        return json.loads(json.dumps(block))

    probes: List[Tuple[str, Dict[str, Any]]] = []

    # 1. wrong raw completion mass (claims raw UE mass 1 instead of 1/8)
    t1 = copy_block()
    t1["completion_mass"]["P_UE"] = "1"
    probes.append(("wrong_raw_mass_ue_one", t1))

    # 2. wrong raw completion mass (US 1/16 instead of 1/8)
    t2 = copy_block()
    t2["completion_mass"]["P_US"] = "1/16"
    probes.append(("wrong_raw_mass_us", t2))

    # 3. treating subprobability raw weights as a normalized law
    t3 = copy_block()
    t3["normalized_law"]["P_UE"] = {w: v["P_UE"] for w, v in t3["word_weights"].items()}
    probes.append(("raw_subprob_as_normalized_law", t3))

    # 4. claiming the raw UE weights are a probability law
    t4 = copy_block()
    t4["is_probability_law"]["P_UE"] = True
    probes.append(("raw_ue_claimed_probability_law", t4))

    # 5. wrong normalized goal probability (uses raw 1/16 instead of 1/2)
    t5 = copy_block()
    t5["normalized_goal_probability"]["P_UE"] = "1/16"
    probes.append(("wrong_normalized_goal_mass", t5))

    # 6. wrong terminal q (uses fixed-horizon raw 1/8 instead of 1/16)
    t6 = copy_block()
    t6["terminal_history_comparison"]["q"]["P_UE"] = "1/8"
    probes.append(("wrong_terminal_q", t6))

    # 7. wrong terminal forcing KL (uses normalized 2 instead of 16)
    t7 = copy_block()
    t7["terminal_history_comparison"]["forcing_KL_is_log2"] = "2"
    probes.append(("wrong_terminal_kl", t7))

    # 8. uniform policy raw total mass claimed 1 instead of 1/8
    t8 = copy_block()
    t8["uniform_policy_api"]["UE"]["raw_law_total_mass"] = "1"
    probes.append(("policy_raw_mass_ue_one", t8))

    # 9. uniform policy normalized law replaced by raw subprobability weights
    t9 = copy_block()
    t9["uniform_policy_api"]["US"]["normalized_law"] = dict(
        t9["uniform_policy_api"]["US"]["histories"]
    )
    probes.append(("policy_raw_subprob_as_normalized", t9))

    # 10. uniform policy normalized goal probability claimed 1 instead of 1/2
    t10 = copy_block()
    t10["uniform_policy_api"]["UE"]["normalized_goal_probability"] = "1"
    probes.append(("policy_normalized_goal_claimed_one", t10))

    # 11. uniform policy completion mass claimed 1 instead of 1/8
    t11 = copy_block()
    t11["uniform_policy_api"]["US"]["completion_mass"] = "1"
    probes.append(("policy_completion_mass_one", t11))

    # 12. uniform policy early-termination mass zeroed
    t12 = copy_block()
    t12["uniform_policy_api"]["UE"]["early_termination_mass"] = "0"
    probes.append(("policy_early_mass_zero", t12))

    # 13. uniform policy goal-conditional law points at the non-goal word
    t13 = copy_block()
    t13["uniform_policy_api"]["UE"]["normalized_goal_conditional_law"] = {
        "good_0 good_1 good_2 bad_3_1": "1"
    }
    probes.append(("policy_goal_conditional_wrong_word", t13))

    # 14. uniform policy UE/US disagreement
    t14 = copy_block()
    t14["uniform_policy_api"]["US"]["history_count"] = 3
    probes.append(("policy_us_history_count", t14))

    not_rejected: List[str] = []
    for label, tampered in probes:
        if not validate_fixed_horizon_block(tampered):
            not_rejected.append(label)
    return len(probes), len(probes) - len(not_rejected), not_rejected


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "data", "e6_results.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    check_eq(data.get("schema"), "spontaneous_organization_round3_E6_v1", "schema")

    # --- baseline W_tri ---
    w = make_w_tri()
    recs = enum_world(w, 2)
    wm = weights(w, recs)
    law_ue, law_us, law_uh = lump(wm, "P_UE"), lump(wm, "P_US"), lump(wm, "P_UH")
    tri = data["baseline_separation"]["W_tri"]
    check_eq(len(recs), 5, "W_tri word count")
    check_eq(sum(1 for v in wm.values() if v["goal"]), 3, "W_tri goal count")
    check_dict_words(tri["word_weights"], wm, "W_tri")
    q = {"P_UE": goal_mass(law_ue, wm), "P_US": goal_mass(law_us, wm), "P_UH": goal_mass(law_uh, wm)}
    check_eq(q["P_UE"], Fraction(2, 3), "W_tri q_UE")
    check_eq(q["P_US"], Fraction(5, 8), "W_tri q_US")
    check_eq(q["P_UH"], Fraction(3, 5), "W_tri q_UH")
    check(q["P_UH"] < q["P_US"] < q["P_UE"], "W_tri exact ordering UH < US < UE")
    for k in q:
        check_eq(tri["q"][k], fstr(q[k]), f"W_tri q {k}")
    check_eq(tri["q_order"], "P_UH < P_US < P_UE", "W_tri q_order")
    check_eq(tri["TV"]["P_UE_vs_P_UH"], fstr(tv(law_ue, law_uh)), "W_tri TV UE UH")
    check_eq(tri["TV"]["P_US_vs_P_UH"], fstr(tv(law_us, law_uh)), "W_tri TV US UH")
    check_eq(tri["TV"]["P_UE_vs_P_US"], fstr(tv(law_ue, law_us)), "W_tri TV UE US")
    for key, law in (("P_UE", law_ue), ("P_US", law_us), ("P_UH", law_uh)):
        cond = cond_law(law, wm)
        check(kl_eq(cond, law, Fraction(1, q[key])), f"W_tri forcing KL eq {key}")
        check_eq(tri["forcing_conditional"][key]["forcing_KL_is_log2_inv_q"], fstr(Fraction(1, q[key])), f"W_tri forcing target {key}")
        check_eq(bool(tri["forcing_conditional"][key]["conditional_KL_equals_bound"]), True, f"W_tri forcing flag {key}")
    # deterministic plan
    plan_law = {("a", "a'"): Fraction(1)}
    for key, law, target in (("P_UE", law_ue, 3), ("P_US", law_us, 4), ("P_UH", law_uh, 5)):
        check(kl_eq(plan_law, law, Fraction(target)), f"W_tri plan KL {key}")
        check_eq(tri["deterministic_state_feedback_plan_a_a_prime"][key]["KL_is_log2"], str(target), f"W_tri plan data {key}")
        check_eq(tri["deterministic_state_feedback_plan_a_a_prime"][key]["word_probability"], fstr(law[("a", "a'")]), f"W_tri plan word p {key}")
    goal_products = sorted(v["product"] for v in wm.values() if v["goal"])
    check_eq(goal_products, [3, 6, 6], "W_tri goal products")
    check_eq(tri["UE_plan_sandwich"]["b_min"], 3, "W_tri b_min")
    check_eq(tri["UE_plan_sandwich"]["N_G"], 3, "W_tri N_G")
    check_eq(tri["UE_plan_sandwich"]["N_eff"], fstr(Fraction(2, 3) * 3), "W_tri N_eff")

    # --- W_site ---
    ws = make_w_site()
    recs_s = enum_world(ws, 2)
    wm_s = weights(ws, recs_s)
    law_sue, law_sus, law_suh = lump(wm_s, "P_UE"), lump(wm_s, "P_US"), lump(wm_s, "P_UH")
    site = data["baseline_separation"]["W_site"]
    q_s = {"P_UE": goal_mass(law_sue, wm_s), "P_US": goal_mass(law_sus, wm_s), "P_UH": goal_mass(law_suh, wm_s)}
    check_eq(q_s["P_UE"], Fraction(1, 3), "W_site q_UE")
    check_eq(q_s["P_US"], Fraction(1, 2), "W_site q_US")
    check_eq(q_s["P_UH"], Fraction(1, 3), "W_site q_UH")
    for k in q_s:
        check_eq(site["q"][k], fstr(q_s[k]), f"W_site q {k}")
    check_eq(site["TV_P_US_vs_P_UE"], fstr(tv(law_sus, law_sue)), "W_site TV")
    check_eq(bool(site["P_UE_equals_P_UH_per_word"]), law_sue == law_suh, "W_site UE=UH")
    check_eq(site["q_order"], "P_UE = P_UH < P_US (US/UE flip relative to W_tri)", "W_site q_order")
    check(q_s["P_UE"] == q_s["P_UH"] < q_s["P_US"], "W_site exact ordering UE=UH < US")
    # ordering flip and counterexample strings
    check(q["P_US"] < q["P_UE"] and q_s["P_US"] > q_s["P_UE"], "US ordering flips")
    oc = data["baseline_separation"]["ordering_counterexample"]
    check_eq(oc["W_tri"], "q_UH=3/5 < q_US=5/8 < q_UE=2/3", "ordering counterexample W_tri")
    check_eq(oc["W_site"], "q_US=1/2 > q_UE=q_UH=1/3", "ordering counterexample W_site")

    # --- W_raw ---
    wr = make_w_raw()
    recs_r = enum_world(wr, 2)
    wm_r = weights(wr, recs_r)
    law_rue, law_rus, law_ruh = lump(wm_r, "P_UE"), lump(wm_r, "P_US"), lump(wm_r, "P_UH")
    raw = data["external_vs_internal"]["W_raw"]
    check_dict_words(raw["word_weights"], wm_r, "W_raw")
    q_r = goal_mass(law_rue, wm_r)
    check_eq(q_r, Fraction(3, 4), "W_raw q")
    check_eq(raw["q"], fstr(q_r), "W_raw q data")
    ext_law = {("a", "a"): Fraction(1, 3), ("a", "b"): Fraction(1, 3), ("b", "a"): Fraction(1, 3), ("b", "b"): Fraction(0)}
    check(kl_eq(ext_law, law_rue, Fraction(4, 3)), "W_raw external KL log2 4/3")
    check(kl_eq(ext_law, law_rue, Fraction(1, q_r)), "W_raw external bound")
    check_eq(raw["external_history_conditional"]["KL_is_log2"], "4/3", "W_raw external data")
    check_eq(raw["external_history_conditional"]["conditional_after_a"], {"a": "1/2", "b": "1/2"}, "W_raw cond a")
    check_eq(raw["external_history_conditional"]["conditional_after_b"], {"a": "1", "b": "0"}, "W_raw cond b")
    # same state after a and b
    states_after_first = {v["states"][1] for v in wm_r.values()}
    check_eq(len(states_after_first), 1, "W_raw one state after first event")
    # consistent r=1
    cons_law = {("a", "a"): Fraction(1)}
    check(kl_eq(cons_law, law_rue, Fraction(4)), "W_raw consistent KL log2 4")
    check_eq(raw["consistent_state_feedback"]["min_forcing_KL_is_log2"], "4", "W_raw consistent data")
    grid = raw["consistent_state_feedback"]["grid_goal_probabilities"]
    for rstr, pstr in grid.items():
        r = Fraction(rstr)
        pg = Fraction(1) - (Fraction(1) - r) ** 2
        check_eq(pstr, fstr(pg), f"W_raw consistent grid {rstr}")
        check(pg < 1, f"W_raw r<1 not forcing {rstr}")
    # time-indexed witness
    ti_law = {("a", "a"): Fraction(1, 2), ("a", "b"): Fraction(1, 2)}
    check(kl_eq(ti_law, law_rue, Fraction(2)), "W_raw time-indexed KL log2 2")
    check_eq(raw["time_indexed_open_loop"]["witness_KL_is_log2"], "2", "W_raw ti data")
    for r1r2, pstr in raw["time_indexed_open_loop"]["grid_goal_probabilities"].items():
        r1s, r2s = r1r2.split(",")
        r1, r2 = Fraction(r1s), Fraction(r2s)
        pg = Fraction(1) - (1 - r1) * (1 - r2)
        check_eq(pstr, fstr(pg), f"W_raw ti grid {r1r2}")
        check(pg == 1, f"W_raw ti grid forces {r1r2}")

    # --- W_flag ---
    wf = make_w_flag()
    recs_f = enum_world(wf, 2)
    wm_f = weights(wf, recs_f)
    law_fue, law_fus, law_fuh = lump(wm_f, "P_UE"), lump(wm_f, "P_US"), lump(wm_f, "P_UH")
    flag = data["external_vs_internal"]["W_flag"]
    check_dict_words(flag["word_weights"], wm_f, "W_flag")
    q_f = goal_mass(law_fue, wm_f)
    check_eq(q_f, Fraction(3, 4), "W_flag q")
    # Executable state structure: five states, three decision states, two terminal.
    states_f = reachable_states_ind(wf)
    check_eq(states_f, [(0,), (1,), (2,), (3,), (4,)], "W_flag five executable states")
    check_eq(flag["state_count"], 5, "W_flag state_count")
    check_eq(flag["decision_state_count"], 3, "W_flag decision_state_count")
    check_eq(flag["terminal_state_count"], 2, "W_flag terminal_state_count")
    expected_roles = {
        (0,): "initial_decision",
        (1,): "first_event_memory_a1_seen",
        (2,): "first_event_memory_b1_seen",
        (3,): "goal_terminal",
        (4,): "fail_terminal",
    }
    check_eq(sorted(flag["state_structure"]), ["0", "1", "2", "3", "4"], "W_flag state_structure keys")
    for s in states_f:
        key = str(s[0])
        rep_s = flag["state_structure"][key]
        check_eq(rep_s["state_tuple"], list(s), f"W_flag state {key} tuple")
        check_eq(rep_s["role"], expected_roles[s], f"W_flag state {key} role")
        check_eq(rep_s["enabled_actions"], list(wf.enabled(s)), f"W_flag state {key} enabled")
        check_eq(rep_s["action_count"], len(wf.enabled(s)), f"W_flag state {key} action count")
        check_eq(bool(rep_s["decision_state"]), len(wf.enabled(s)) > 0, f"W_flag state {key} decision")
        check_eq(bool(rep_s["goal"]), bool(wf.goal_state(s)), f"W_flag state {key} goal")
        check_eq(bool(rep_s["terminal"]), bool(wf.is_terminal(s)), f"W_flag state {key} terminal")
    check_eq(flag["first_event_memory_states"], {"a1": 1, "b1": 2}, "W_flag first-event memory states")

    fk = doob_kernel_ind(wf)
    f_law = enum_policy(wf, fk, 2)
    check_eq(goal_mass(f_law, wm_f), Fraction(1), "W_flag Doob goal")
    check(kl_eq(f_law, law_fue, Fraction(4, 3)), "W_flag Doob KL")
    check(kl_eq(f_law, law_fue, Fraction(1, q_f)), "W_flag Doob bound")
    check_eq(flag["state_feedback_doob"]["KL_is_log2"], "4/3", "W_flag Doob data")
    check_eq(bool(flag["state_feedback_doob"]["attains_lower_bound"]), True, "W_flag Doob flag")

    # Exact Doob KL phase decomposition; state 0 is a distinct initial decision phase.
    decomp = flag["doob_kl_phase_decomposition"]
    phase_expect = [
        ((0,), Fraction(1), (Fraction(32, 27), 3), {"a1": Fraction(2, 3), "b1": Fraction(1, 3)}, "state_0_initial_decision", "(1/3) log2(32/27)"),
        ((1,), Fraction(2, 3), (Fraction(1), 2), {"a2": Fraction(1, 2), "b2": Fraction(1, 2)}, "state_1_first_event_memory_a1", "0"),
        ((2,), Fraction(1, 3), (Fraction(2), 1), {"fail": Fraction(0), "rescue": Fraction(1)}, "state_2_first_event_memory_b1", "1/3"),
    ]
    for s, visit, (R, D), kernel_dist, key, exact_contrib in phase_expect:
        en = wf.enabled(s)
        dist = fk(s, ())
        check_eq(
            {a: fstr(Fraction(dist.get(a, 0))) for a in en},
            {a: fstr(p) for a, p in kernel_dist.items()},
            f"W_flag phase {key} kernel",
        )
        check_eq(reach_probability_ind(wf, fk, s), visit, f"W_flag phase {key} visit")
        edge_law = {(a,): Fraction(dist.get(a, 0)) for a in en}
        uniform = {(a,): Fraction(1, len(en)) for a in en}
        check_eq(kl_cert(edge_law, uniform), (R, D), f"W_flag phase {key} conditional KL certificate")
        entry = decomp[key]
        check_eq(entry["state_tuple"], list(s), f"W_flag phase {key} tuple data")
        check_eq(entry["visit_probability"], fstr(visit), f"W_flag phase {key} visit data")
        check_eq(entry["conditional_KL_R"], fstr(R), f"W_flag phase {key} R data")
        check_eq(entry["conditional_KL_D"], D, f"W_flag phase {key} D data")
        check_eq(entry["kernel"], {a: fstr(p) for a, p in kernel_dist.items()}, f"W_flag phase {key} kernel data")
        check_eq(entry["contribution_bits_exact"], exact_contrib, f"W_flag phase {key} contribution exact")
    check_eq(decomp["total_exact"], "log2(4/3)", "W_flag phase total")
    check_eq(decomp["sum_identity"], "(1/3) log2(32/27) + 1/3 = log2(4/3)", "W_flag phase sum identity")
    check_eq(decomp["sum_identity_check"], "(4/3)^3 = 64/27 = 2 * 32/27", "W_flag phase sum check")
    check(Fraction(4, 3) ** 3 == Fraction(64, 27) == 2 * Fraction(32, 27), "W_flag phase exact identity")

    oba = flag["one_bit_accounting"]
    check_eq(oba["raw_state_count"], 5, "one-bit raw state count")
    check_eq(oba["decision_state_count"], 3, "one-bit decision state count")
    check_eq(oba["terminal_state_count"], 2, "one-bit terminal state count")
    check_eq(oba["first_event_memory_distinction_bits"], 1, "one-bit memory distinction bits")
    check_eq(oba["ceil_log2_state_count"], 3, "one-bit ceil log2 state count")
    check_eq(oba["ceil_log2_decision_state_count"], 2, "one-bit ceil log2 decision state count")
    check_eq(oba["initial_decision_state"], 0, "one-bit initial decision state")
    check_eq(bool(oba["initial_decision_phase_separate"]), True, "one-bit initial phase separate")
    check_eq(oba["first_event_memory_states"], {"a1": 1, "b1": 2}, "one-bit memory states")
    check_eq(oba["initial_phase_conditional_KL_R"], "32/27", "one-bit initial phase R")
    check_eq(oba["initial_phase_conditional_KL_D"], 3, "one-bit initial phase D")
    check_eq(oba["initial_phase_contribution_bits_exact"], "(1/3) log2(32/27)", "one-bit initial phase contribution")
    check_eq(oba["post_b1_phase_contribution_bits_exact"], "1/3", "one-bit post-b1 contribution")
    check_eq(oba["total_doob_KL_exact"], "log2(4/3)", "one-bit total KL")
    # iso equality with W_raw under mapping
    iso = {
        ("a", "a"): ("a1", "a2"),
        ("a", "b"): ("a1", "b2"),
        ("b", "a"): ("b1", "rescue"),
        ("b", "b"): ("b1", "fail"),
    }
    check(all(wm_r[k]["P_UE"] == wm_f[v]["P_UE"] and wm_r[k]["goal"] == wm_f[v]["goal"] for k, v in iso.items()), "W_raw/W_flag iso")

    # --- W_depth ---
    wd = make_w_depth()
    recs_d = enum_world(wd, 2)
    wm_d = weights(wd, recs_d)
    law_due, law_dus, law_duh = lump(wm_d, "P_UE"), lump(wm_d, "P_US"), lump(wm_d, "P_UH")
    depth = data["external_vs_internal"]["W_depth"]
    q_due, q_duh = goal_mass(law_due, wm_d), goal_mass(law_duh, wm_d)
    check_eq(q_due, Fraction(3, 4), "W_depth q_UE")
    check_eq(q_duh, Fraction(2, 3), "W_depth q_UH")
    check_eq(depth["q"]["P_UE"], fstr(q_due), "W_depth q_UE data")
    check_eq(depth["q"]["P_UH"], fstr(q_duh), "W_depth q_UH data")
    d_ue0 = prefix_dist(wm_d, (), "P_UE")
    d_uea = prefix_dist(wm_d, ("a",), "P_UE")
    d_uh0 = prefix_dist(wm_d, (), "P_UH")
    d_uha = prefix_dist(wm_d, ("a",), "P_UH")
    check_eq({k: fstr(v) for k, v in d_uh0.items()}, depth["state0_conditional"]["P_UH_depth0"], "W_depth UH d0")
    check_eq({k: fstr(v) for k, v in d_uha.items()}, depth["state0_conditional"]["P_UH_depth1_after_a"], "W_depth UH d1")
    check(d_uh0 != d_uha, "W_depth UH depth dependence")
    check(d_ue0 == d_uea == {"a": Fraction(1, 2), "b": Fraction(1, 2)}, "W_depth UE state only")
    # state after a equals initial
    check_eq(wm_d[("a", "a")]["states"][0], wm_d[("a", "a")]["states"][1], "W_depth state0 revisit")
    check_eq(bool(depth["P_UH_is_consistent_state_feedback"]), False, "W_depth flag")
    check_eq(bool(depth["state0_revisited_at_depth0_and_depth1"]), True, "W_depth revisit data")

    # --- W_flag_build ---
    wfb = make_w_flag_build()
    recs_fb = enum_world(wfb, 3)
    wm_fb = weights(wfb, recs_fb)
    law_fbue = lump(wm_fb, "P_UE")
    fb = data["external_vs_internal"]["W_flag_build"]
    q_fb = goal_mass(law_fbue, wm_fb)
    check_eq(q_fb, Fraction(3, 4), "W_flag_build q")
    check_dict_words(fb["word_weights"], wm_fb, "W_flag_build")
    states_fb = reachable_states_ind(wfb)
    check_eq(states_fb, [(0,), (1,), (2,), (3,), (4,), (5,)], "W_flag_build six executable states")
    check_eq(fb["state_count"], 6, "W_flag_build state_count")
    check_eq(
        fb["enabled_actions_by_state"],
        {str(s[0]): list(wfb.enabled(s)) for s in states_fb},
        "W_flag_build enabled actions",
    )
    fbk = doob_kernel_ind(wfb)
    fb_law = enum_policy(wfb, fbk, 3)
    check_eq(goal_mass(fb_law, wm_fb), Fraction(1), "W_flag_build Doob goal")
    check(kl_eq(fb_law, law_fbue, Fraction(4, 3)), "W_flag_build Doob KL")
    check(all(len(w) == 3 and w[0] == "mark" for w, v in wm_fb.items() if v["goal"]), "W_flag_build mark paths")
    check_eq(fb["state_feedback_doob_KL_is_log2"], "4/3", "W_flag_build data")

    # --- control tokens: ladders ---
    for name, L, k in (("W_ladder_L4_k2", 4, 2), ("W_ladder_L3_k3", 3, 3)):
        wl = make_w_ladder(L, k)
        recs_l = enum_world(wl, None)
        wm_l = weights(wl, recs_l)
        law_l = lump(wm_l, "P_UE")
        q_l = goal_mass(law_l, wm_l)
        check_eq(q_l, Fraction(1, k ** L), f"{name} q")
        goal_words = [w for w, v in wm_l.items() if v["goal"]]
        check_eq(len(goal_words), 1, f"{name} unique goal")
        check(kl_eq(cond_law(law_l, wm_l), law_l, Fraction(k ** L)), f"{name} forcing KL")
        check_eq(max_enabled(wl), k, f"{name} M")
        rep = data["control_tokens"]["ladders"][name]
        check_eq(rep["q"], fstr(q_l), f"{name} q data")
        check_eq(rep["forcing_KL_is_log2"], fstr(Fraction(k ** L)), f"{name} KL data")
        check_eq(rep["M_max_enabled_count"], k, f"{name} M data")
        check_eq(rep["controlled_steps"], L, f"{name} steps data")
        check_eq(bool(rep["token_bound_tight"]), True, f"{name} tight")

    # --- charge worlds ---
    rep_inc = data["control_tokens"]["W_charge_L4_k2"]["inc"]
    rep_set = data["control_tokens"]["W_charge_L4_k2"]["set"]
    for mode, rep in (("inc", rep_inc), ("set", rep_set)):
        wc = make_w_charge(4, 2, mode)
        recs_c = enum_world(wc, None)
        wm_c = weights(wc, recs_c)
        law_c = lump(wm_c, "P_UE")
        q_c = goal_mass(law_c, wm_c)
        check_eq(q_c, Fraction(1, 16), f"charge {mode} q")
        check(kl_eq(cond_law(law_c, wm_c), law_c, Fraction(16)), f"charge {mode} KL")
        gw = [w for w, v in wm_c.items() if v["goal"]]
        check_eq(len(gw), 1, f"charge {mode} unique goal")
        chg = sum(1 for a in gw[0] if a == "charge")
        check_eq(rep["charge_events_in_goal_history"], chg, f"charge {mode} charge count")
        check_eq(rep["forcing_KL_is_log2"], "16", f"charge {mode} KL data")
        check_eq(rep["q"], fstr(q_c), f"charge {mode} q data")
        check_eq(rep["goal_history_length"], len(gw[0]), f"charge {mode} length data")
    check_eq(rep_inc["charge_events_in_goal_history"], 4, "charge inc count")
    check_eq(rep_set["charge_events_in_goal_history"], 1, "charge set count")
    check_eq(rep_inc["forcing_KL_is_log2"], rep_set["forcing_KL_is_log2"], "charge KL same")

    # --- structure reuse ---
    for r in range(1, 6):
        wrs = make_w_reuse(r)
        recs_rs = enum_world(wrs, None)
        wm_rs = weights(wrs, recs_rs)
        law_rsue, law_rsus, law_rsuh = lump(wm_rs, "P_UE"), lump(wm_rs, "P_US"), lump(wm_rs, "P_UH")
        q_ue = goal_mass(law_rsue, wm_rs)
        q_us = goal_mass(law_rsus, wm_rs)
        q_uh = goal_mass(law_rsuh, wm_rs)
        check_eq(q_ue, Fraction(1, 2) + Fraction(1, 2 ** (r + 1)), f"reuse {r} q_UE")
        check_eq(q_us, q_ue, f"reuse {r} q_US")
        check_eq(q_uh, Fraction(2, r + 2), f"reuse {r} q_UH")
        doob = doob_kernel_ind(wrs)
        law_doob = enum_policy(wrs, doob, None)
        check_eq(goal_mass(law_doob, wm_rs), Fraction(1), f"reuse {r} Doob goal")
        check(kl_eq(law_doob, law_rsue, Fraction(1, q_ue)), f"reuse {r} Doob KL")
        q_kappa = hit_ue(wrs, (0, 1), {})
        check_eq(q_kappa, Fraction(1, 2 ** r), f"reuse {r} q kappa")
        rep = data["structure_reuse"]["worlds"][str(r)]
        check_eq(rep["q_UE"], fstr(q_ue), f"reuse {r} q_UE data")
        check_eq(rep["q_UH"], fstr(q_uh), f"reuse {r} q_UH data")
        check_eq(rep["q_kappa_S"], fstr(q_kappa), f"reuse {r} q kappa data")
        check_eq(rep["credit_prob_is_log2"], fstr(Fraction(2 ** r)), f"reuse {r} credit data")
        check_eq(rep["build_cost_is_log2"], "2", f"reuse {r} build cost data")
        check_eq(rep["net_credit_is_log2"], fstr(Fraction(2 ** (r - 1))), f"reuse {r} net data")
        check_eq(bool(rep["doob_attains_lower_bound"]), True, f"reuse {r} doob flag")
        # independent deterministic build policy
        def bk(state: Any, _word: Tuple[str, ...]) -> Dict[str, Fraction]:
            if state == (0, 0):
                return {"build": Fraction(1)}
            en = wrs.enabled(state)
            return {a: Fraction(1, len(en)) for a in en}

        law_b = enum_policy(wrs, bk, None)
        check_eq(goal_mass(law_b, wm_rs), Fraction(1), f"reuse {r} build goal")
        check(kl_eq(law_b, law_rsue, Fraction(2)), f"reuse {r} build KL")
        check_eq(rep["deterministic_build_KL_is_log2"], "2", f"reuse {r} build KL data")

    # --- fixed-horizon early-termination ladder L=4 k=2 (horizon 4) ---
    wl4 = make_w_ladder(4, 2)
    recs_fh = enum_world(wl4, 4)
    wm_fh = weights(wl4, recs_fh, require_probability_law=False)
    fh = data["fixed_horizon_early_termination_ladder4"]
    check_eq(len(recs_fh), 2, "fixed horizon legal word count")
    check_eq(sum(1 for v in wm_fh.values() if v["goal"]), 1, "fixed horizon goal count")
    check_dict_words(fh["word_weights"], wm_fh, "fixed horizon")
    z_fh = {
        key: sum((v[key] for v in wm_fh.values()), Fraction(0))
        for key in ("P_UE", "P_US", "P_UH")
    }
    check_eq(z_fh["P_UE"], Fraction(1, 8), "fixed horizon Z_UE exact")
    check_eq(z_fh["P_US"], Fraction(1, 8), "fixed horizon Z_US exact")
    check_eq(z_fh["P_UH"], Fraction(1), "fixed horizon Z_UH exact")
    for key in ("P_UE", "P_US", "P_UH"):
        check_eq(fh["completion_mass"][key], fstr(z_fh[key]), f"fixed horizon completion_mass {key} data")
        check_eq(
            fh["early_termination_mass_defect"][key],
            fstr(Fraction(1) - z_fh[key]),
            f"fixed horizon defect {key} data",
        )
        check_eq(
            bool(fh["is_probability_law"][key]),
            z_fh[key] == 1,
            f"fixed horizon is_probability_law {key}",
        )
    check_eq(bool(fh["is_probability_law"]["P_UE"]), False, "fixed horizon raw UE subprobability")
    check_eq(bool(fh["is_probability_law"]["P_US"]), False, "fixed horizon raw US subprobability")
    check_eq(bool(fh["is_probability_law"]["P_UH"]), True, "fixed horizon UH normalized law")
    goal_word_fh = [w for w, v in wm_fh.items() if v["goal"]][0]
    check_eq(fh["goal_word"], list(goal_word_fh), "fixed horizon goal word data")
    for key in ("P_UE", "P_US", "P_UH"):
        raw_law = lump(wm_fh, key)
        raw_gm = goal_mass(raw_law, wm_fh)
        check_eq(fh["raw_goal_mass"][key], fstr(raw_gm), f"fixed horizon raw goal mass {key} data")
        check_eq(
            fh["raw_goal_conditional_law"][key],
            {" ".join(goal_word_fh): "1"},
            f"fixed horizon raw goal conditional {key} data",
        )
        norm = {wd: p / z_fh[key] for wd, p in raw_law.items()}
        check_eq(sum(norm.values(), Fraction(0)), 1, f"fixed horizon normalized sum {key}")
        reported_norm = {
            wd: Fraction(p) for wd, p in fh["normalized_law"][key].items()
        }
        check_eq(
            reported_norm,
            {" ".join(wd): p for wd, p in norm.items()},
            f"fixed horizon normalized law {key} data",
        )
        norm_gm = raw_gm / z_fh[key]
        check_eq(
            fh["normalized_goal_probability"][key],
            fstr(norm_gm),
            f"fixed horizon normalized goal probability {key} data",
        )
        cond_norm = {wd: p / norm_gm for wd, p in norm.items() if wm_fh[wd]["goal"]}
        check_eq(
            fh["normalized_goal_conditional_law"][key],
            {" ".join(goal_word_fh): "1"},
            f"fixed horizon normalized goal conditional {key} data",
        )
        check(kl_eq(cond_norm, norm, Fraction(2)), f"fixed horizon normalized forcing KL {key}")
    check_eq(fh["normalized_forcing_KL_is_log2"], "2", "fixed horizon normalized forcing KL data")
    check_eq(
        fh["early_terminated_branch_words"],
        [["bad_0_1"], ["good_0", "bad_1_1"], ["good_0", "good_1", "bad_2_1"]],
        "fixed horizon early branches data",
    )
    # terminal-history model remains a probability law with q=1/16, KL log2 16
    recs_term = enum_terminal(wl4)
    wm_term = weights(wl4, recs_term)
    check_eq(len(recs_term), 5, "terminal comparison history count")
    term = fh["terminal_history_comparison"]
    check_eq(term["terminal_history_count"], 5, "terminal comparison count data")
    check_eq(term["goal_word"], list(goal_word_fh), "terminal comparison goal word data")
    for key in ("P_UE", "P_US", "P_UH"):
        law_t = lump(wm_term, key)
        mass_t = sum(law_t.values(), Fraction(0))
        check_eq(mass_t, 1, f"terminal comparison mass {key}")
        check_eq(term["completion_mass"][key], fstr(mass_t), f"terminal comparison mass data {key}")
        q_t = goal_mass(law_t, wm_term)
        check_eq(term["q"][key], fstr(q_t), f"terminal comparison q data {key}")
    law_t_ue = lump(wm_term, "P_UE")
    cond_t = cond_law(law_t_ue, wm_term)
    check_eq(
        term["goal_conditional_law"],
        {" ".join(goal_word_fh): "1"},
        "terminal comparison goal conditional data",
    )
    check(kl_eq(cond_t, law_t_ue, Fraction(16)), "terminal comparison forcing KL log2 16")
    check_eq(term["forcing_KL_is_log2"], "16", "terminal comparison KL data")
    check_eq(bool(term["identical_goal_word_to_fixed_horizon"]), True, "terminal comparison goal word identical")

    # --- uniform UE/US policy evaluation on the fixed-horizon ladder ---
    for label, kernel_factory in (("UE", uniform_ue_kernel_ind), ("US", uniform_us_kernel_ind)):
        kernel = kernel_factory(wl4)
        called_states: List[Any] = []

        def guarded(
            state: Any,
            word: Tuple[str, ...],
            _kernel: Callable[[Any, Tuple[str, ...]], Mapping[str, Fraction]] = kernel,
            _called: List[Any] = called_states,
        ) -> Mapping[str, Fraction]:
            if wl4.is_terminal(state) or not wl4.enabled(state):
                raise AssertionError("uniform policy kernel called at terminal/dead state")
            _called.append(state)
            return _kernel(state, word)

        pol_stats: Dict[str, Any] = {}
        pol_law = enum_policy(wl4, guarded, 4, stats=pol_stats)
        check_eq(len(pol_law), 2, f"uniform policy {label} history count")
        check_eq(
            set(pol_law),
            {goal_word_fh, ("good_0", "good_1", "good_2", "bad_3_1")},
            f"uniform policy {label} history words",
        )
        check(all(p == Fraction(1, 16) for p in pol_law.values()), f"uniform policy {label} raw P 1/16")
        raw_total = sum(pol_law.values(), Fraction(0))
        check_eq(raw_total, Fraction(1, 8), f"uniform policy {label} raw total mass")
        check_eq(pol_stats["history_count"], 2, f"uniform policy {label} stats count")
        check_eq(pol_stats["completion_mass"], Fraction(1, 8), f"uniform policy {label} completion mass")
        check_eq(pol_stats["early_termination_mass"], Fraction(7, 8), f"uniform policy {label} early mass")
        check_eq(pol_stats["early_termination_deficit"], Fraction(7, 8), f"uniform policy {label} deficit")
        check(
            all(not wl4.is_terminal(s) and wl4.enabled(s) for s in called_states),
            f"uniform policy {label} active-only calls",
        )
        dropped_pol = {d["word"]: d for d in pol_stats["early_terminated_branches"]}
        check_eq(len(dropped_pol), 3, f"uniform policy {label} dropped branch count")
        check_eq(
            {w: d["P"] for w, d in dropped_pol.items()},
            {
                ("bad_0_1",): Fraction(1, 2),
                ("good_0", "bad_1_1"): Fraction(1, 4),
                ("good_0", "good_1", "bad_2_1"): Fraction(1, 8),
            },
            f"uniform policy {label} dropped branch masses",
        )
        check_eq(dropped_pol[("bad_0_1",)]["state"], (5,), f"uniform policy {label} stage0 poison state")
        check(
            all(d["reason"] == "terminal" for d in dropped_pol.values()),
            f"uniform policy {label} drop reasons",
        )
        norm_law = {w: p / raw_total for w, p in pol_law.items()}
        check(all(p == Fraction(1, 2) for p in norm_law.values()), f"uniform policy {label} normalized P 1/2")
        raw_goal = goal_mass(pol_law, wm_fh)
        check_eq(raw_goal, Fraction(1, 16), f"uniform policy {label} raw goal mass")
        norm_goal = raw_goal / raw_total
        check_eq(norm_goal, Fraction(1, 2), f"uniform policy {label} normalized goal prob")
        cond_norm = {w: p / norm_goal for w, p in norm_law.items() if wm_fh[w]["goal"]}
        check_eq(cond_norm, {goal_word_fh: Fraction(1)}, f"uniform policy {label} goal conditional mass 1")
        rep_pol = fh["uniform_policy_api"][label]
        check_eq(rep_pol["history_count"], 2, f"uniform policy {label} data count")
        check_eq(
            rep_pol["histories"],
            {" ".join(w): fstr(p) for w, p in pol_law.items()},
            f"uniform policy {label} data histories",
        )
        check_eq(rep_pol["raw_law_total_mass"], fstr(raw_total), f"uniform policy {label} data raw total")
        check_eq(
            rep_pol["normalized_law"],
            {" ".join(w): fstr(p) for w, p in norm_law.items()},
            f"uniform policy {label} data normalized",
        )
        check_eq(rep_pol["raw_goal_mass"], fstr(raw_goal), f"uniform policy {label} data raw goal")
        check_eq(
            rep_pol["normalized_goal_probability"],
            fstr(norm_goal),
            f"uniform policy {label} data norm goal",
        )
        check_eq(
            rep_pol["normalized_goal_conditional_law"],
            {" ".join(w): fstr(p) for w, p in cond_norm.items()},
            f"uniform policy {label} data goal cond",
        )
        check_eq(
            rep_pol["completion_mass"],
            fstr(pol_stats["completion_mass"]),
            f"uniform policy {label} data completion",
        )
        check_eq(
            rep_pol["early_termination_mass"],
            fstr(pol_stats["early_termination_mass"]),
            f"uniform policy {label} data early mass",
        )
        check_eq(
            rep_pol["early_termination_deficit"],
            fstr(pol_stats["early_termination_deficit"]),
            f"uniform policy {label} data deficit",
        )
        rep_dropped = {" ".join(d["word"]): d for d in rep_pol["early_terminated_branches"]}
        check_eq(
            {w: Fraction(d["P"]) for w, d in rep_dropped.items()},
            {" ".join(w): d["P"] for w, d in dropped_pol.items()},
            f"uniform policy {label} data dropped masses",
        )
        check(
            all(int(d["depth"]) == len(w.split()) for w, d in rep_dropped.items()),
            f"uniform policy {label} data dropped depths",
        )
    check_eq(
        fh["uniform_policy_api"]["UE"],
        fh["uniform_policy_api"]["US"],
        "uniform policy UE/US data coincide",
    )
    check_eq(validate_fixed_horizon_block(fh), [], "fixed horizon block invariants")
    n_probes, n_rejected, not_rejected = run_fixed_horizon_tamper_probes(fh)
    if not_rejected:
        FAILURES.append(f"fixed horizon tamper probes not rejected: {not_rejected}")

    # --- float discipline scan ---
    floats = []

    def scan(obj: Any, keypath: str = "") -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                scan(v, f"{keypath}.{k}" if keypath else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan(v, f"{keypath}[{i}]")
        elif isinstance(obj, float):
            floats.append(keypath)

    scan(data)
    bad_floats = [p for p in floats if not p.endswith("_bits_approx")]
    check_eq(bad_floats, [], "undocumented floats")
    check_eq(len(floats), 21, "display *_bits_approx float count")

    # --- summary ---
    print(
        f"SUMMARY checks={CHECKS} failures={len(FAILURES)} floats={len(floats)} "
        f"tamper_probes={n_probes} tamper_rejected={n_rejected}"
    )
    if FAILURES:
        for f in FAILURES[:50]:
            print("FAIL:", f)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
