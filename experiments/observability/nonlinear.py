"""Exact finite-state experiments for observing and controlling nonlinear CA.

Causal model and conventions
----------------------------
State x in GF(2)^n is an n-bit integer (bit i = cell i), ring indexing.
F is one synchronous step of elementary radius-one rule r:
    F(x)_i = f_r(x_{i-1}, x_i, x_{i+1}),  f_r(l,c,h) = (r >> (4l+2c+h)) & 1.

Control/intervention model (matches x' = A x + B u with B = I over GF(2)):
at time t the sensor set S (a cell bitmask) is observed on x_t; if t < T the
controller chooses an additive mask u_t in GF(2)^n and
    x_{t+1} = F(x_t) XOR u_t.
Cost of a control action is popcount(u_t) (number of single-cell additive
interventions); total cost of a sequence is sum_t popcount(u_t).
An intervention never directly observes or edits the deadline output except
through one or more applications of F; the cost is counted in single-cell
actuator bits, not in banks that could write arbitrary patterns for free.

Observation conventions
-----------------------
* Passive sensor S: at times t = 0..T (inclusive) observe x_t restricted to
  cells in S.  A sensor location is charged once for its whole trace.
* Individual spacetime observation: one (cell, time) bit, cost 1 each.
* Passive indistinguishability classes are fibers of the passive signature.
* Open-loop policy: all u_t fixed in advance (no observation feedback).
* Adaptive policy: u_t may depend on observations y_0..y_t (causal order:
  observe y_t, then choose u_t, then transition to t+1).
"""

from __future__ import annotations

import math
from functools import lru_cache
from itertools import combinations, product

from .linear import rule_bit

INF = 10**9


def apply_rule(rule: int, n: int, x: int) -> int:
    """One synchronous radius-one elementary CA step on a ring of n cells."""
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, left, center, right):
            out |= 1 << i
    return out


def transition_table(rule: int, n: int) -> list[int]:
    return [apply_rule(rule, n, x) for x in range(1 << n)]


def sensor_projection_value(x: int, sensor_mask: int) -> int:
    """Packed bits of x on cells selected by sensor_mask (canonical order)."""
    out = 0
    pos = 0
    i = 0
    m = sensor_mask
    while m:
        if m & 1:
            if (x >> i) & 1:
                out |= 1 << pos
            pos += 1
        i += 1
        m >>= 1
    return out


def passive_trace(
    rule: int, n: int, t_horizon: int, sensor_mask: int, x0: int,
    f_table: list[int] | None = None,
) -> tuple[int, ...]:
    if f_table is None:
        f_table = transition_table(rule, n)
    x = x0
    trace = []
    for t in range(t_horizon + 1):
        trace.append(sensor_projection_value(x, sensor_mask))
        if t < t_horizon:
            x = f_table[x]
    return tuple(trace)


def controlled_trace(
    rule: int, n: int, t_horizon: int, u_seq: tuple[int, ...],
    sensor_mask: int, x0: int, f_table: list[int] | None = None,
) -> tuple[int, ...]:
    if f_table is None:
        f_table = transition_table(rule, n)
    x = x0
    trace = []
    for t in range(t_horizon + 1):
        trace.append(sensor_projection_value(x, sensor_mask))
        if t < t_horizon:
            x = f_table[x] ^ u_seq[t]
    return tuple(trace)


def passive_classes(
    rule: int, n: int, t_horizon: int, sensor_mask: int,
    f_table: list[int] | None = None,
) -> dict:
    if f_table is None:
        f_table = transition_table(rule, n)
    by_sig: dict[tuple[int, ...], list[int]] = {}
    for x in range(1 << n):
        sig = passive_trace(rule, n, t_horizon, sensor_mask, x, f_table)
        by_sig.setdefault(sig, []).append(x)
    classes = sorted(
        (sorted(states) for states in by_sig.values()),
        key=lambda c: (len(c), c[0]),
    )
    num_states = 1 << n
    unresolved_pairs = sum(len(c) * (len(c) - 1) // 2 for c in classes)
    entropy = math.log2(num_states) - sum(
        len(c) * math.log2(len(c)) for c in classes
    ) / num_states
    return {
        "classes": classes,
        "num_classes": len(classes),
        "max_class_size": max(len(c) for c in classes),
        "identifies_initial_state": len(classes) == num_states,
        "unresolved_pairs": unresolved_pairs,
        "entropy_bits": entropy,
    }


# ---------------------------------------------------------------------------
# Passive sensor placement: exact exhaustive vs greedy baselines
# ---------------------------------------------------------------------------

def all_sensor_sets(n: int) -> list[int]:
    return list(range(1 << n))


def passive_sensor_search(rule: int, n: int, t_horizon: int) -> dict:
    """Exact minimum grouped sensors, plus greedy class/entropy/pair baselines."""
    f_table = transition_table(rule, n)
    num_states = 1 << n
    evals: dict[int, dict] = {}
    for s in all_sensor_sets(n):
        evals[s] = passive_classes(rule, n, t_horizon, s, f_table)

    min_cost = None
    optimal_sets: list[int] = []
    for cost in range(n + 1):
        sets = [s for s in range(1 << n) if s.bit_count() == cost]
        ok = [s for s in sets if evals[s]["identifies_initial_state"]]
        if ok:
            min_cost = cost
            optimal_sets = ok
            break

    def greedy(key_name: str) -> dict:
        chosen_mask = 0
        chosen: list[int] = []
        while not evals[chosen_mask]["identifies_initial_state"]:
            best_cell = None
            best_score = None
            for cell in range(n):
                if (chosen_mask >> cell) & 1:
                    continue
                cand = chosen_mask | (1 << cell)
                if key_name == "entropy":
                    # Prefer higher entropy (max information about state).
                    score = (evals[cand]["entropy_bits"], -len(chosen))
                elif key_name == "classes":
                    score = (evals[cand]["num_classes"], -len(chosen))
                elif key_name == "pairs":
                    # Prefer fewer unresolved state pairs.
                    score = (-evals[cand]["unresolved_pairs"], -len(chosen))
                else:
                    raise ValueError(key_name)
                if best_score is None or score > best_score:
                    best_score = score
                    best_cell = cell
            chosen_mask |= 1 << best_cell
            chosen.append(best_cell)
        return {
            "sensor_set": chosen,
            "sensor_mask": chosen_mask,
            "cost": len(chosen),
            "suboptimal": len(chosen) > min_cost,
        }

    return {
        "rule": rule,
        "n": n,
        "t_horizon": t_horizon,
        "exact_min_sensors": min_cost,
        "optimal_sensor_sets": optimal_sets,
        "all_identifying_sets": [s for s in range(1 << n) if evals[s]["identifies_initial_state"]],
        "greedy_entropy": greedy("entropy"),
        "greedy_classes": greedy("classes"),
        "greedy_pairs": greedy("pairs"),
        "full_sensor_entropy_bits": evals[(1 << n) - 1]["entropy_bits"],
        "sensor_eval": {
            s: {
                "num_classes": evals[s]["num_classes"],
                "max_class_size": evals[s]["max_class_size"],
                "identifies": evals[s]["identifies_initial_state"],
                "entropy_bits": evals[s]["entropy_bits"],
                "unresolved_pairs": evals[s]["unresolved_pairs"],
            }
            for s in evals
        },
    }


def min_individual_observations_nonlinear(
    rule: int, n: int, t_horizon: int
) -> dict:
    """Exact minimum individual (cell, time) observations to identify x0.

    Counting bound: k bits have at most 2^k signatures, so k >= n for any
    deterministic rule; observing all n cells at time 0 attains n.
    The exhaustive search below verifies this on small instances.
    """
    f_table = transition_table(rule, n)
    # Precompute passive state trajectories for every x0.
    trajectories = []
    for x in range(1 << n):
        traj = []
        cur = x
        for t in range(t_horizon + 1):
            traj.append(cur)
            if t < t_horizon:
                cur = f_table[cur]
        trajectories.append(traj)
    points = [(t, cell) for t in range(t_horizon + 1) for cell in range(n)]
    for k in range(1, len(points) + 1):
        for subset in combinations(range(len(points)), k):
            sigs = set()
            for x in range(1 << n):
                sig = tuple(
                    (trajectories[x][points[i][0]] >> points[i][1]) & 1
                    for i in subset
                )
                sigs.add(sig)
            if len(sigs) == (1 << n):
                return {
                    "min_individual_observations": k,
                    "example_points": [points[i] for i in subset],
                    "subsets_checked": sum(
                        math.comb(len(points), j) for j in range(1, k + 1)
                    ),
                }
    return {"min_individual_observations": None, "example_points": None}


# ---------------------------------------------------------------------------
# Active probing for initial-state identification
# ---------------------------------------------------------------------------

def _enumerate_controls(n: int, t_horizon: int):
    """Yield control sequences sorted by total intervention cost."""
    all_seq = list(product(range(1 << n), repeat=t_horizon))
    all_seq.sort(key=lambda seq: (sum(u.bit_count() for u in seq), seq))
    return all_seq


def min_interventions_identify_open_loop(
    rule: int, n: int, t_horizon: int, sensor_mask: int
) -> dict:
    """Exact minimum open-loop interventions so sensor traces identify x0."""
    f_table = transition_table(rule, n)
    if sensor_mask == 0:
        return {
            "possible": False,
            "min_interventions": None,
            "example_control": None,
            "reason": "no sensors: observation signature is empty for all states",
        }
    num_states = 1 << n
    sequences = _enumerate_controls(n, t_horizon)
    for seq in sequences:
        sigs = set()
        for x in range(num_states):
            sigs.add(
                controlled_trace(rule, n, t_horizon, seq, sensor_mask, x, f_table)
            )
        if len(sigs) == num_states:
            return {
                "possible": True,
                "min_interventions": sum(u.bit_count() for u in seq),
                "example_control": list(seq),
            }
    return {
        "possible": False,
        "min_interventions": None,
        "example_control": None,
        "reason": "no open-loop intervention sequence makes the sensor map injective",
    }


def min_interventions_identify_adaptive(
    rule: int, n: int, t_horizon: int, sensor_mask: int
) -> dict:
    """Exact min worst-case adaptive interventions to identify hidden x0.

    A node is a frozenset of (initial_state, current_state) pairs sharing the
    same observation history up to time t.  If two different initial states
    have merged to the same current state in a node they can never be
    distinguished from the node onward, so the node is infeasible.
    """
    f_table = transition_table(rule, n)
    num_states = 1 << n
    obs_of = [sensor_projection_value(x, sensor_mask) for x in range(num_states)]
    if sensor_mask == 0:
        return {
            "possible": False,
            "min_interventions": None,
            "reason": "no sensors: observation signature is empty for all states",
        }

    @lru_cache(maxsize=None)
    def solve(t: int, pairs: tuple[tuple[int, int], ...]) -> int:
        initials = {x0 for x0, _ in pairs}
        if len(initials) <= 1:
            return 0
        if t == t_horizon:
            return INF
        # Same current state with distinct initials is permanently merged.
        cur_states = [xc for _, xc in pairs]
        if len(set(cur_states)) < len(cur_states):
            return INF
        best = INF
        for u in range(1 << n):
            next_pairs = tuple(
                sorted((x0, f_table[xc] ^ u) for x0, xc in pairs)
            )
            # Split by observation at time t+1.
            groups: dict[int, list[tuple[int, int]]] = {}
            for pair in next_pairs:
                groups.setdefault(obs_of[pair[1]], []).append(pair)
            worst = 0
            for group in groups.values():
                val = solve(t + 1, tuple(group))
                if val >= INF:
                    worst = INF
                    break
                worst = max(worst, val)
            if worst < INF:
                cost = u.bit_count() + worst
                if cost < best:
                    best = cost
        return best

    # Split initial uncertainty by observation at time 0 (free).
    roots: dict[int, list[tuple[int, int]]] = {}
    for x in range(num_states):
        roots.setdefault(obs_of[x], []).append((x, x))
    worst = 0
    impossible = False
    for group in roots.values():
        val = solve(0, tuple(group))
        if val >= INF:
            impossible = True
            break
        worst = max(worst, val)
    return {
        "possible": not impossible,
        "min_interventions": None if impossible else worst,
    }


# ---------------------------------------------------------------------------
# Forcing one output at a deadline
# ---------------------------------------------------------------------------

def open_loop_force_output(
    rule: int, n: int, t_deadline: int, target_cell: int, desired: int,
    uncertainty_states: list[int] | None = None,
) -> dict:
    """Exact minimum open-loop interventions to force x_T[target]=desired."""
    f_table = transition_table(rule, n)
    if uncertainty_states is None:
        uncertainty_states = list(range(1 << n))
    sequences = _enumerate_controls(n, t_deadline)
    checked = 0
    for seq in sequences:
        checked += 1
        ok = True
        for x0 in uncertainty_states:
            x = x0
            for t in range(t_deadline):
                x = f_table[x] ^ seq[t]
            if ((x >> target_cell) & 1) != desired:
                ok = False
                break
        if ok:
            return {
                "possible": True,
                "min_interventions": sum(u.bit_count() for u in seq),
                "example_control": list(seq),
                "sequences_checked": checked,
            }
    return {
        "possible": False,
        "min_interventions": None,
        "example_control": None,
        "sequences_checked": checked,
        "reason": "no open-loop sequence forces the deadline output",
    }


def adaptive_force_output(
    rule: int, n: int, t_deadline: int, target_cell: int, desired: int,
    sensor_mask: int, uncertainty_states: list[int] | None = None,
    build_policy: bool = False,
) -> dict:
    """Exact minimax adaptive (feedback) interventions to force deadline output.

    Belief states are bitmasks of possible current states after the current
    observation.  Cost is the maximum number of single-cell interventions
    along any execution path (minimax worst-case).
    """
    f_table = transition_table(rule, n)
    num_states = 1 << n
    next_table = [
        [f_table[x] ^ u for u in range(1 << n)] for x in range(num_states)
    ]
    obs_of = [sensor_projection_value(x, sensor_mask) for x in range(num_states)]

    def bits_of(mask: int) -> list[int]:
        out = []
        while mask:
            lsb = mask & -mask
            out.append(lsb.bit_length() - 1)
            mask ^= lsb
        return out

    cache: dict[tuple[int, int], int] = {}
    choice: dict[tuple[int, int], int] = {}

    def solve(t: int, belief: int) -> int:
        key = (t, belief)
        if key in cache:
            return cache[key]
        states = bits_of(belief)
        if not states:
            cache[key] = 0
            return 0
        if t == t_deadline:
            ok = all(((x >> target_cell) & 1) == desired for x in states)
            cache[key] = 0 if ok else INF
            return cache[key]
        best = INF
        best_u = None
        for u in range(1 << n):
            next_belief_all = 0
            for x in states:
                next_belief_all |= 1 << next_table[x][u]
            # Observation at t+1 splits the belief; each branch has its own
            # continuation policy.
            groups = [0] * (1 << sensor_mask.bit_count())
            for y in bits_of(next_belief_all):
                groups[obs_of[y]] |= 1 << y
            worst = 0
            for g in groups:
                if g == 0:
                    continue
                val = solve(t + 1, g)
                if val >= INF:
                    worst = INF
                    break
                worst = max(worst, val)
            if worst < INF:
                cost = u.bit_count() + worst
                if cost < best:
                    best = cost
                    best_u = u
        cache[key] = best
        if best_u is not None:
            choice[key] = best_u
        return best

    if uncertainty_states is None:
        uncertainty_states = list(range(num_states))
    initial_mask = 0
    for x in uncertainty_states:
        initial_mask |= 1 << x
    # Observation at time 0 is free and splits initial uncertainty.
    groups = [0] * (1 << sensor_mask.bit_count())
    for x in bits_of(initial_mask):
        groups[obs_of[x]] |= 1 << x
    worst = 0
    possible = True
    for g in groups:
        if g == 0:
            continue
        val = solve(0, g)
        if val >= INF:
            possible = False
            break
        worst = max(worst, val)
    result = {
        "possible": possible,
        "min_interventions": worst if possible else None,
        "states_explored": len(cache),
    }
    if build_policy and possible:
        # Reconstruct root-to-leaf policy tree.
        def build_tree(t: int, belief: int) -> dict:
            states = bits_of(belief)
            if t == t_deadline:
                return {
                    "terminal": True,
                    "belief": states,
                    "all_desired": all(
                        ((x >> target_cell) & 1) == desired for x in states
                    ),
                }
            u = choice[(t, belief)]
            next_belief_all = 0
            for x in states:
                next_belief_all |= 1 << next_table[x][u]
            groups_next: dict[int, int] = {}
            for y in bits_of(next_belief_all):
                groups_next[obs_of[y]] = groups_next.get(obs_of[y], 0) | (1 << y)
            children = {}
            for obs_val, child_belief in sorted(groups_next.items()):
                children[str(obs_val)] = build_tree(t + 1, child_belief)
            return {
                "t": t,
                "belief": states,
                "u_mask": u,
                "children": children,
            }

        root_children = {}
        for obs_val, g in enumerate(groups):
            if g == 0:
                continue
            root_children[str(obs_val)] = build_tree(0, g)
        result["policy"] = {"t": 0, "observation_branches": root_children}
    return result


def simulate_adaptive_policy(
    rule: int,
    n: int,
    t_deadline: int,
    target_cell: int,
    desired: int,
    sensor_mask: int,
    policy: dict,
    uncertainty_states: list[int] | None = None,
) -> dict:
    """Verify a policy tree by simulating every state in uncertainty_states."""
    f_table = transition_table(rule, n)
    if uncertainty_states is None:
        uncertainty_states = list(range(1 << n))
    failures = []
    max_interventions = 0
    for x0 in uncertainty_states:
        x = x0
        obs = sensor_projection_value(x, sensor_mask)
        node = policy["observation_branches"][str(obs)]
        total = 0
        for t in range(t_deadline):
            if node.get("terminal"):
                break
            u = node["u_mask"]
            total += u.bit_count()
            x = f_table[x] ^ u
            obs_next = sensor_projection_value(x, sensor_mask)
            node = node["children"][str(obs_next)]
        if ((x >> target_cell) & 1) != desired:
            failures.append((x0, x))
        max_interventions = max(max_interventions, total)
    return {
        "verified": not failures,
        "failures": failures,
        "max_interventions_on_paths": max_interventions,
    }
