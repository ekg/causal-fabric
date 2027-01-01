#!/usr/bin/env python3
"""Exact exhaustive checks for D2 finite guardedness/repair propositions.

The family for n sites (n=2,3) consists of all subsets of the following
one-site-write event library over binary role sites:

* decay_i: 1 -> 0;
* copy_{j -> i} (i != j): target i becomes 1 iff i=0 and source j=1
  (a guarded creation that reads another active role site);
* set_i: unconditional set of i to 1 iff i=0 (unguarded creation).

This is a finite architecture family, not all possible local-event worlds.
It is used to check the exact finite propositions in the D2 note:

P1. In a world without unguarded creation, no role is reachable from the
    all-inactive state.
P2. No singleton K satisfies both regenerative closure and local guardedness.
P3. Whenever no role is reachable from the all-inactive state (the guarded
    boundary of this family), no nonempty K has a single-site-reset-closed
    repair attractor Attr(K).  Unguarded worlds can satisfy D-closure and
    serve as positive boundary controls.
"""
from __future__ import annotations

import itertools
from typing import Dict, List, Sequence, Tuple

from d2_model import (
    Event,
    World,
    all_nonempty_subsets,
    d_closure_analysis,
    guarded_local,
    regenerative_closure,
)


def event_specs(n: int) -> List[Tuple[str, Tuple[int, ...]]]:
    """Return (kind, args) event-library specs in deterministic order."""
    specs: List[Tuple[str, Tuple[int, ...]]] = []
    for i in range(n):
        specs.append(("decay", (i,)))
    for i in range(n):
        for j in range(n):
            if i != j:
                specs.append(("copy", (i, j)))
    for i in range(n):
        specs.append(("set", (i,)))
    return specs


def build_event(spec: Tuple[str, Tuple[int, ...]]) -> Event:
    kind, args = spec
    if kind == "decay":
        (i,) = args
        return Event(
            f"decay_{i}",
            (i,),
            i,
            lambda vals: 0 if vals[0] == 1 else None,
        )
    if kind == "copy":
        i, j = args
        return Event(
            f"copy_{j}_to_{i}",
            (i, j),
            i,
            lambda vals: 1 if vals[0] == 0 and vals[1] == 1 else None,
        )
    if kind == "set":
        (i,) = args
        return Event(
            f"set_{i}",
            (i,),
            i,
            lambda vals: 1 if vals[0] == 0 else None,
        )
    raise ValueError(kind)


def build_library_world(n: int, mask: int, specs: Sequence[Tuple[str, Tuple[int, ...]]]) -> World:
    events = [build_event(spec) for bit, spec in enumerate(specs) if (mask >> bit) & 1]
    return World(
        name=f"lib_n{n}_mask{mask}",
        site_names=tuple(str(i) for i in range(n)),
        alphabets=((0, 1),) * n,
        active_values=({1},) * n,
        events=events,
        x0=(0,) * n,
        description="exhaustive architecture library world",
    )


def run_exhaustive(n_values: Sequence[int] = (2, 3)) -> Dict[str, object]:
    summary: Dict[str, object] = {}
    for n in n_values:
        specs = event_specs(n)
        total_worlds = 1 << len(specs)
        sites = list(range(n))
        subsets = all_nonempty_subsets(sites)
        counts = {
            "n": n,
            "library_events": len(specs),
            "worlds": total_worlds,
            "guarded_empty_worlds": 0,
            "P1_violations": 0,
            "P2_cases_checked": 0,
            "P2_violations": 0,
            "P3_guarded_attr_cases": 0,
            "P3_guarded_dclosure_closed": 0,
            "P3_guarded_violations": 0,
            "P3_unguarded_dclosure_closed_cases": 0,
            "P3_unguarded_attr_cases": 0,
            "guarded_all_inactive_in_attr": 0,
        }
        for mask in range(total_worlds):
            W = build_library_world(n, mask, specs)
            zero = (0,) * n
            # P1: no active role reachable from the all-inactive state.
            reach_zero = W.reachable_from(zero)
            guarded_empty = all(len(W.active_set(s)) == 0 for s in reach_zero)
            if guarded_empty:
                counts["guarded_empty_worlds"] += 1
            else:
                # Verify the only way out of zero is an unguarded set event.
                enabled_from_zero = [e.name for e, _t in W.enabled_events(zero) if _t != zero]
                if not any(name.startswith("set_") for name in enabled_from_zero):
                    counts["P1_violations"] += 1
            # P2: singleton regenerative + local guard impossible.
            for i in sites:
                counts["P2_cases_checked"] += 1
                K = frozenset({i})
                if regenerative_closure(W, K) and guarded_local(W, K):
                    counts["P2_violations"] += 1
            # P3: D-closure of Attr(K) under single-active-site reset.
            for K in subsets:
                dc = d_closure_analysis(W, K)
                if guarded_empty:
                    counts["P3_guarded_attr_cases"] += 1
                    if zero in frozenset(W.reverse_distances_to(W.states_with_active(K))):
                        counts["guarded_all_inactive_in_attr"] += 1
                    if dc["closed"]:
                        counts["P3_guarded_dclosure_closed"] += 1
                else:
                    counts["P3_unguarded_attr_cases"] += 1
                    if dc["closed"]:
                        counts["P3_unguarded_dclosure_closed_cases"] += 1
        counts["P3_guarded_violations"] = counts["P3_guarded_dclosure_closed"]
        summary[str(n)] = counts
    return summary
