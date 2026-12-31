"""Observer abstractions and exact cumulative-organization measures.

Observer and evaluator roles are kept separate from the generator in
``model.py``: the generator only enumerates legal events and reachable states.
Everything here is an explicit, finite, observer-relative measurable quantity.
No scalar is treated as "organization"; the battery reports several
non-equivalent measures and their controls.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import model
from .model import Event, RAW


# ---------------------------------------------------------------------------
# Observers: functions from a state to a finite observable profile.
# ---------------------------------------------------------------------------

def obs_types(state: Sequence[int]) -> Tuple[int, ...]:
    """Type repertoire: which module types are present (multiplicity ignored)."""
    return tuple(sorted(model.present_types(state)))


def obs_effect(state: Sequence[int], n: int, K: int, mode: str) -> Tuple[int, ...]:
    """One-step effect repertoire: values a single enabled event could write."""
    return tuple(sorted(model.effect_values(tuple(state), n, K, mode)))


def obs_adjacency(state: Sequence[int]) -> Tuple[Tuple[int, int], ...]:
    """Compositional interfaces: unordered adjacent pairs of occupied types."""
    pairs = set()
    for a, b in zip(state, state[1:]):
        if a != RAW and b != RAW:
            pairs.add((min(a, b), max(a, b)))
    return tuple(sorted(pairs))


def observer_profile(
    name: str, state: Sequence[int], n: int, K: int, mode: str
):
    if name == "types":
        return obs_types(state)
    if name == "effect":
        return obs_effect(state, n, K, mode)
    if name == "adjacency":
        return obs_adjacency(state)
    if name == "bundle":
        return (obs_types(state), obs_effect(state, n, K, mode), obs_adjacency(state))
    if name == "counts":
        return tuple(state.count(t) for t in range(1, K + 1))
    raise ValueError(f"unknown observer {name!r}")


OBSERVER_NAMES = ("types", "effect", "adjacency", "bundle", "counts")


def reachable_states_within(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> Set[Tuple[int, ...]]:
    dist = model.bfs(start, n, K, mode, max_depth=b)
    return set(dist)


def profile_set(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str, observer: str = "bundle"
) -> Set[object]:
    return {
        observer_profile(observer, s, n, K, mode)
        for s in reachable_states_within(start, b, n, K, mode)
    }


def behavior_expansion(
    organized: Tuple[int, ...],
    control: Tuple[int, ...],
    b: int,
    n: int,
    K: int,
    mode: str,
    observers: Sequence[str] = OBSERVER_NAMES,
) -> Dict[str, object]:
    """Budgeted marginal reachable-behaviour set differences.

    Both states get the same incremental constructive budget ``b``.  This is
    NOT reachability from all-raw at matched total work: if ``organized`` is
    reachable from raw in c events then every profile reachable from it in b
    more events is already reachable from raw in <= c+b events (a tautology).
    The operational question is what the existing organisation makes available
    per unit of *additional* work relative to a matched-resource control.
    """
    out: Dict[str, object] = {
        "budget": b,
        "organized": list(organized),
        "control": list(control),
        "organized_max_level": max_level_within(organized, b, n, K, mode),
        "control_max_level": max_level_within(control, b, n, K, mode),
        "raw_max_level": max_level_within((RAW,) * n, b, n, K, mode),
    }
    by_obs: Dict[str, object] = {}
    for obs in observers:
        A = profile_set(organized, b, n, K, mode, obs)
        C = profile_set(control, b, n, K, mode, obs)
        R = profile_set((RAW,) * n, b, n, K, mode, obs)
        diff = sorted(A - C, key=repr)
        by_obs[obs] = {
            "n_organized": len(A),
            "n_control": len(C),
            "n_raw": len(R),
            "n_organized_not_control": len(A - C),
            "n_control_not_organized": len(C - A),
            "n_organized_not_raw": len(A - R),
            "organized_only_examples": [repr(v) for v in diff[:5]],
        }
    out["observers"] = by_obs
    return out


def max_level_within(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> int:
    dist = model.bfs(start, n, K, mode, max_depth=b)
    best = 0
    for s, dd in dist.items():
        if dd <= b and any(s):
            best = max(best, max(s))
    return best


def max_distinct_types_within(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> int:
    dist = model.bfs(start, n, K, mode, max_depth=b)
    return max((len(model.present_types(s)) for s in dist), default=0)


def new_target_types_within(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> List[int]:
    """Non-primitive, not-already-present target types producible in <=b events."""
    dist = model.bfs(start, n, K, mode, max_depth=b)
    prim = model.primitive_outcomes(n, K, mode)
    start_types = model.present_types(start)
    out: Set[int] = set()
    for s, dd in dist.items():
        if dd <= b:
            out |= model.present_types(s) - start_types - prim
    return sorted(out)


def frontier_capacity_gain(
    organized: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> Dict[str, object]:
    """Standing frontier depth at fixed incremental budget, relative to all-raw."""
    org = max_level_within(organized, b, n, K, mode)
    raw = max_level_within((RAW,) * n, b, n, K, mode)
    control = max_level_within(model.copies_state(sum(v != RAW for v in organized), n), b, n, K, mode)
    return {
        "budget": b,
        "organized_max_level": org,
        "raw_max_level": raw,
        "copies_max_level": control,
        "gain_vs_raw": org - raw,
        "gain_vs_matched_copies": org - control,
    }


def sustained_novel_outcomes(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> List[int]:
    """Novel outcome types retained at an endpoint that keeps all starting types.

    A target type is counted iff some state reachable within <=b constructive
    events contains every type present in ``start`` plus that target, and the
    target is neither primitive from all-raw nor already present.  This
    separates genuinely retained accumulation from single-use consumption.
    """
    dist = model.bfs(start, n, K, mode, max_depth=b)
    prim = model.primitive_outcomes(n, K, mode)
    start_types = model.present_types(start)
    out: Set[int] = set()
    for s, dd in dist.items():
        if dd <= b and start_types <= model.present_types(s):
            out |= (model.present_types(s) - start_types - prim)
    return sorted(out)


def cost_profile_vs_raw(
    start: Tuple[int, ...], n: int, K: int, mode: str, targets: Optional[Iterable[int]] = None
) -> List[Dict[str, object]]:
    """Exact shortest constructive cost per target type from start and from raw."""
    s0 = (RAW,) * n
    d_raw = model.bfs(s0, n, K, mode)
    d_start = model.bfs(start, n, K, mode)
    if targets is None:
        targets = range(1, K + 1)
    rows = []
    for t in targets:
        raw_cost = next(
            (dd for s, dd in sorted(d_raw.items(), key=lambda p: (p[1], p[0])) if t in s),
            None,
        )
        start_cost = next(
            (dd for s, dd in sorted(d_start.items(), key=lambda p: (p[1], p[0])) if t in s),
            None,
        )
        present = t in model.present_types(start)
        gain = (
            None
            if raw_cost is None or start_cost is None
            else raw_cost - start_cost
        )
        rows.append(
            {
                "target_type": t,
                "present_in_start": present,
                "from_raw": raw_cost,
                "from_state": start_cost,
                "cost_gain": gain,
                "new_target_cost_gain": None if present else gain,
            }
        )
    return rows


def reachable_profile_counts(
    start: Tuple[int, ...], b: int, n: int, K: int, mode: str
) -> Dict[str, int]:
    return {
        obs: len(profile_set(start, b, n, K, mode, obs)) for obs in OBSERVER_NAMES
    }


def effect_breadth(start: Tuple[int, ...], n: int, K: int, mode: str) -> Dict[str, object]:
    eff = model.effect_values(start, n, K, mode)
    nov = model.novel_outcomes(start, n, K, mode)
    return {
        "present_types": sorted(model.present_types(start)),
        "primitive_outcomes": sorted(model.primitive_outcomes(n, K, mode)),
        "effect_values": sorted(eff),
        "effect_size": len(eff),
        "novel_outcomes": sorted(nov),
        "novel_outcome_count": len(nov),
    }
