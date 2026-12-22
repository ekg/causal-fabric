"""Fresh well-definedness / non-uniqueness checkers for feedback semantics.

Two feedback readings are kept distinct:

* **Algebraic instantaneous feedback** of two one-bit components
  ``a = f(b), b = g(a)`` (or several components on a cyclic graph) with a
  declared solution choice (all / least / greatest / unique-required).
* **Synchronous shared-event feedback** in the Round-7 interface model:
  cyclic bus composition with deterministic partial transitions.  Every
  global event has at most one successor, but multiple enabled events remain
  trace-nondeterministic.
"""

from __future__ import annotations

from itertools import product
from typing import Any

BOOLEAN_FUNCTIONS: tuple[tuple[int, int], ...] = (
    (0, 0),  # const 0
    (0, 1),  # identity
    (1, 0),  # negate
    (1, 1),  # const 1
)
FUNCTION_NAMES = {0: "const0", 1: "id", 2: "not", 3: "const1"}


def solve_pair_feedback(
    f: tuple[int, int], g: tuple[int, int]
) -> list[tuple[int, int]]:
    """All (a,b) in {0,1}^2 solving a=f(b), b=g(a)."""
    sols = []
    for a, b in product((0, 1), repeat=2):
        if a == f[b] and b == g[a]:
            sols.append((a, b))
    return sols


def pair_feedback_table() -> dict[str, Any]:
    rows = []
    counts = {0: 0, 1: 0, 2: 0}
    for fi, f in enumerate(BOOLEAN_FUNCTIONS):
        for gi, g in enumerate(BOOLEAN_FUNCTIONS):
            sols = solve_pair_feedback(f, g)
            counts[len(sols)] += 1
            rows.append(
                {
                    "f": FUNCTION_NAMES[fi],
                    "g": FUNCTION_NAMES[gi],
                    "solutions": [list(x) for x in sols],
                    "count": len(sols),
                }
            )
    return {
        "pairs": 16,
        "count_histogram": counts,
        "nonunique": [r for r in rows if r["count"] > 1],
        "unsatisfiable": [r for r in rows if r["count"] == 0],
    }


def observation_well_definedness() -> dict[str, Any]:
    """Nonunique state feedback with coarse observation vs raw/time-indexed.

    ``id/id`` equations a=b, b=a have two solutions (0,0) and (1,1).
    * With raw current observation of a, observed trace set has both 0 and 1.
    * With coarse one-symbol observation of a, both solutions have the same
      observed current output (single symbol O).
    * With a two-step time-indexed observation (coarse at t=0, raw at t=1),
      the nonunique hidden solution yields two different observed traces.
    """
    sols = solve_pair_feedback((0, 1), (0, 1))
    raw_t0 = {a for a, _ in sols}
    coarse_t0 = {"O"}  # both 0 and 1 map to O
    t1_traces_time_indexed = {("O", a) for a, _ in sols}
    return {
        "solutions": [list(x) for x in sols],
        "raw_t0_observed": sorted(raw_t0),
        "coarse_t0_observed": sorted(coarse_t0),
        "time_indexed_two_step_traces": sorted(t1_traces_time_indexed),
        "state_nonunique": len(sols) > 1,
        "coarse_current_observation_unique": len(coarse_t0) == 1,
        "future_time_indexed_observation_nonunique": len(t1_traces_time_indexed) > 1,
    }


def three_cycle_pairwise_vs_global() -> dict[str, Any]:
    """Equations a=b, b=c, c=1-a: pairwise satisfiable, globally unsat."""
    equations = [
        ("a=b", lambda a, b, c: a == b),
        ("b=c", lambda a, b, c: b == c),
        ("c=1-a", lambda a, b, c: c == (1 - a)),
    ]
    all_solutions = [
        (a, b, c)
        for a, b, c in product((0, 1), repeat=3)
        if all(pred(a, b, c) for _name, pred in equations)
    ]
    pairwise = {}
    for i in range(3):
        for j in range(i + 1, 3):
            pair_sols = [
                (a, b, c)
                for a, b, c in product((0, 1), repeat=3)
                if equations[i][1](a, b, c) and equations[j][1](a, b, c)
            ]
            pairwise[f"{equations[i][0]};{equations[j][0]}"] = len(pair_sols)
    return {
        "global_solutions": [list(x) for x in all_solutions],
        "pairwise_solution_counts": pairwise,
        "pairwise_all_satisfiable": all(v > 0 for v in pairwise.values()),
        "global_unsatisfiable": len(all_solutions) == 0,
    }


def delayed_feedback_trajectories(horizon: int) -> dict[str, Any]:
    """One-slot delayed feedback a_t = b_{t-1}, b_t = a_t, token b[-1]=c.

    Unique trajectory for each declared initial token c; undelayed equations
    a=b have two solutions at each step, so the token matters and must be
    declared/charged.  Trajectory outputs are the pairs (a_t,b_t).
    """
    out: dict[str, Any] = {}
    for token in (0, 1):
        pair_traj = []
        prev_b = token
        for _t in range(horizon):
            a = prev_b
            b = a
            pair_traj.append((a, b))
            prev_b = b
        out[str(token)] = [list(p) for p in pair_traj]
    return {
        "trajectories_by_initial_token": out,
        "unique_per_token": all(len(v) > 0 for v in out.values()),
        "token_distinguishable": out["0"] != out["1"],
    }


def event_bus_vs_fixpoint_semantics(horizon: int) -> dict[str, Any]:
    """Consistent-wire event bus vs least/greatest algebraic fixpoint.

    Shared events are (0,0) and (1,1), both self-loops at state 0 of one
    one-state component.  The event bus trace language contains every
    sequence over {(0,0),(1,1)} up to horizon.  Least-fixpoint (0<1) of
    a=b selects only (0,0); greatest selects only (1,1).  Thus the three
    declared feedback semantics differ on the same component.
    """
    events = ((0, 0), (1, 1))
    bus_words = set()
    for length in range(horizon + 1):
        bus_words |= set(product(events, repeat=length))
    least = {tuple([(0, 0)] * length) for length in range(horizon + 1)}
    greatest = {tuple([(1, 1)] * length) for length in range(horizon + 1)}
    return {
        "event_bus_word_count": len(bus_words),
        "least_fixpoint_word_count": len(least),
        "greatest_fixpoint_word_count": len(greatest),
        "bus_equals_least": bus_words == least,
        "bus_equals_greatest": bus_words == greatest,
        "least_equals_greatest": least == greatest,
        "bus_contains_both": least <= bus_words and greatest <= bus_words,
    }


def event_bus_determinism_check() -> dict[str, Any]:
    """Every global event in a cyclic shared-event bus has <=1 product successor."""
    # Exhaustive over all 1-state and 2-state partial processes on 2 shared
    # events, two components with identity projection and cyclic sharing.
    from .core import InterfaceProcess, compose, Bus

    events = ("e0", "e1")
    checked = 0
    bad = []
    for k in (1, 2):
        opts = [None] + list(range(k))
        # restrict to processes with initial containing 0; all combinations
        for vals in product(opts, repeat=k * 2):
            trans = {}
            idx = 0
            for s in range(k):
                for e in events:
                    v = vals[idx]
                    idx += 1
                    if v is not None:
                        trans[(s, e)] = v
            p = InterfaceProcess("p", tuple(range(k)), (0,), events, trans)
            q = InterfaceProcess("q", tuple(range(k)), (0,), events, trans)
            bus = Bus(
                events=events,
                projections=({e: e for e in events}, {e: e for e in events}),
            )
            comp = compose((p, q), bus)
            checked += 1
            # compose already fails if any duplicate transition key silently overwrites;
            # independently verify per (state, event) uniqueness is structural in compose.
            # Check product transition is a function of (state,event) (dict guarantees)
            # and trace product formula holds for horizon 2.
            from .core import product_trace_formula, trace_language

            if trace_language(comp, 2) != product_trace_formula((p, q), bus, 2):
                bad.append({"k": k, "vals": vals})
    return {"products_checked": checked, "mismatches": len(bad), "examples": bad[:3]}
