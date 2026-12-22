"""Exact contextual open-loop/feedback control and actuator placement.

Model
-----
Region R is a width-w CA block; environment E is a coupled finite-state
boundary generator.  Controller observes the projection of x_t onto a declared
sensor mask S at times t=0..T (sensor bits only; boundary inputs b_t are not
observed unless they are determined by the observed history).  After observing
x_t the controller chooses an additive intervention mask u_t supported on the
declared actuator mask A, and the coupled step is

    (x_t, q_t) --(b_t, q_{t+1})--> x_{t+1} = F(x_t, b_t) XOR u_t.

An intervention is charged popcount(u_t) (sum of single-cell additive flips);
worst-case cost over all initial coupled states and all environment branches
is minimized.  Open-loop policies fix u_0..u_{T-1} in advance.  Feedback
policies may depend on the observation history (observe, then act).

All small instances are solved by exact exhaustive search/minimax DP.
Greedy baselines are separate; preprocessing/interface tables and online
runtime are reported separately from the intervention count.
"""

from __future__ import annotations

from itertools import combinations, product

from .systems import (
    CoupledEnvironment,
    apply_block,
    ceil_log2,
    environment_interface_metrics,
    sensor_projection,
)

INF = 10**9


class ControlModel:
    """Precomputed coupled transition table for exact control search."""

    def __init__(
        self,
        env: CoupledEnvironment,
        horizon: int,
        initial_states: list[int] | tuple[int, ...] | None = None,
        target_cell: int = 0,
        desired: int = 1,
    ):
        self.env = env
        self.rule = env.rule
        self.w = env.w
        self.horizon = horizon
        self.target_cell = target_cell
        self.desired = desired
        if initial_states is None:
            initial_states = tuple(range(1 << self.w))
        self.initial_states = tuple(sorted(initial_states))
        self.coupled_states = [
            (x, q) for q in sorted(env.q_states) for x in range(1 << self.w)
        ]
        self.index = {s: i for i, s in enumerate(self.coupled_states)}
        self.state_x = [s[0] for s in self.coupled_states]
        self.state_q = [s[1] for s in self.coupled_states]
        self.num_states = len(self.coupled_states)
        self.initials = [
            self.index[(x, q)] for x in self.initial_states for q in env.q0
        ]
        self.target_ok = [
            ((self.state_x[sid] >> target_cell) & 1) == desired
            for sid in range(self.num_states)
        ]
        # Base coupled successors before intervention; intervention XORs x.
        self.base_next: list[tuple[tuple[int, int], ...]] = []
        for sid in range(self.num_states):
            x = self.state_x[sid]
            q = self.state_q[sid]
            succ = []
            for b, q_next in env.transitions[(x, q)]:
                x_next = apply_block(self.rule, self.w, x, b)
                succ.append((x_next, q_next))
            self.base_next.append(tuple(succ))
        self._next_cache: dict[tuple[int, int], tuple[int, ...]] = {}

    def next_after(self, sid: int, u: int) -> tuple[int, ...]:
        key = (sid, u)
        cached = self._next_cache.get(key)
        if cached is not None:
            return cached
        out = tuple(
            self.index[(x_next ^ u, q_next)]
            for x_next, q_next in self.base_next[sid]
        )
        self._next_cache[key] = out
        return out

    def obs_of_sid(self, sid: int, sensor_mask: int) -> int:
        return sensor_projection(self.state_x[sid], sensor_mask)

    def next_belief(self, belief: int, u: int) -> int:
        nb = 0
        m = belief
        while m:
            lsb = m & -m
            sid = lsb.bit_length() - 1
            for ns in self.next_after(sid, u):
                nb |= 1 << ns
            m ^= lsb
        return nb

    def split_by_observation(
        self, belief: int, sensor_mask: int
    ) -> dict[int, int]:
        groups: dict[int, int] = {}
        m = belief
        while m:
            lsb = m & -m
            sid = lsb.bit_length() - 1
            y = self.obs_of_sid(sid, sensor_mask)
            groups[y] = groups.get(y, 0) | (1 << sid)
            m ^= lsb
        return groups

    def belief_states(self, belief: int) -> list[int]:
        out = []
        m = belief
        while m:
            lsb = m & -m
            out.append(lsb.bit_length() - 1)
            m ^= lsb
        return out


def allowed_actions(act_mask: int, w: int) -> list[int]:
    actions = [u for u in range(1 << w) if (u & ~act_mask) == 0]
    actions.sort(key=lambda u: (u.bit_count(), u))
    return actions


def feedback_minimax(
    model: ControlModel,
    sensor_mask: int,
    act_mask: int,
    build_policy: bool = False,
) -> dict:
    """Exact minimax worst-case feedback intervention cost."""
    w = model.w
    T = model.horizon
    actions = allowed_actions(act_mask, w)
    cache: dict[tuple[int, int], int] = {}
    choice: dict[tuple[int, int], int] = {}

    def solve(t: int, belief: int) -> int:
        key = (t, belief)
        if key in cache:
            return cache[key]
        if belief == 0:
            cache[key] = 0
            return 0
        if t == T:
            ok = all(model.target_ok[sid] for sid in model.belief_states(belief))
            cache[key] = 0 if ok else INF
            return cache[key]
        best = INF
        best_u = None
        for u in actions:
            nb = model.next_belief(belief, u)
            groups = model.split_by_observation(nb, sensor_mask)
            worst = 0
            for g in groups.values():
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
        return cache[key]

    initial_belief = 0
    for sid in model.initials:
        initial_belief |= 1 << sid
    root_groups = model.split_by_observation(initial_belief, sensor_mask)
    worst = 0
    possible = True
    for g in root_groups.values():
        val = solve(0, g)
        if val >= INF:
            possible = False
            break
        worst = max(worst, val)
    result = {
        "possible": possible,
        "min_interventions": worst if possible else None,
        "dp_states_explored": len(cache),
        "actions_considered": len(actions),
        "sensor_mask": sensor_mask,
        "actuator_mask": act_mask,
    }
    if build_policy and possible:
        def build_tree(t: int, belief: int) -> dict:
            states = model.belief_states(belief)
            if t == T:
                return {
                    "t": t,
                    "terminal": True,
                    "belief": states,
                    "all_target_ok": all(model.target_ok[s] for s in states),
                }
            u = choice[(t, belief)]
            nb = model.next_belief(belief, u)
            groups = model.split_by_observation(nb, sensor_mask)
            children = {
                str(obs): build_tree(t + 1, g)
                for obs, g in sorted(groups.items())
            }
            return {
                "t": t,
                "terminal": False,
                "belief": states,
                "u_mask": u,
                "action_cost": u.bit_count(),
                "children": children,
            }

        result["policy"] = {
            "definition": "minimax_feedback_policy",
            "t": 0,
            "observation_branches": {
                str(obs): build_tree(0, g)
                for obs, g in sorted(root_groups.items())
            },
        }
    return result


def open_loop_min(
    model: ControlModel, act_mask: int
) -> dict:
    """Exact minimum worst-case open-loop intervention sequence."""
    w = model.w
    T = model.horizon
    actions = allowed_actions(act_mask, w)
    all_sequences = sorted(
        product(actions, repeat=T),
        key=lambda seq: (sum(u.bit_count() for u in seq), seq),
    )
    checked = 0
    initial_set = set(model.initials)
    for seq in all_sequences:
        checked += 1
        current = set(initial_set)
        for u in seq:
            nxt: set[int] = set()
            for sid in current:
                for ns in model.next_after(sid, u):
                    nxt.add(ns)
            current = nxt
        if all(model.target_ok[sid] for sid in current):
            return {
                "possible": True,
                "min_interventions": sum(u.bit_count() for u in seq),
                "example_sequence": list(seq),
                "sequences_checked": checked,
                "actuator_mask": act_mask,
            }
    return {
        "possible": False,
        "min_interventions": None,
        "example_sequence": None,
        "sequences_checked": checked,
        "actuator_mask": act_mask,
    }


def _zero_future_terminals(
    model: ControlModel, t: int, sid: int, memo: dict
) -> frozenset[int]:
    key = (t, sid)
    if key in memo:
        return memo[key]
    if t == model.horizon:
        result = frozenset({sid})
    else:
        result_set: set[int] = set()
        for ns in model.next_after(sid, 0):
            result_set.update(_zero_future_terminals(model, t + 1, ns, memo))
        result = frozenset(result_set)
    memo[key] = result
    return result


def greedy_feedback_policy(
    model: ControlModel, sensor_mask: int, act_mask: int
) -> dict:
    """Receding-horizon myopic greedy feedback baseline.

    At each belief node, choose the action minimizing the worst-case number of
    terminal states that would still violate the target if no further actions
    were taken, then total such violations, then immediate popcount, then the
    action mask.  This is a deliberately cheap baseline, not the optimum.
    """
    w = model.w
    T = model.horizon
    actions = allowed_actions(act_mask, w)
    zero_memo: dict[tuple[int, int], frozenset[int]] = {}

    def bad_count(t: int, belief: int) -> int:
        bad = set()
        for sid in model.belief_states(belief):
            terminals = _zero_future_terminals(model, t, sid, zero_memo)
            for sid_t in terminals:
                if not model.target_ok[sid_t]:
                    bad.add(sid_t)
        return len(bad)

    def build(t: int, belief: int) -> tuple[dict | None, int]:
        if t == T:
            ok = all(model.target_ok[s] for s in model.belief_states(belief))
            node = {
                "t": t,
                "terminal": True,
                "belief": model.belief_states(belief),
                "all_target_ok": ok,
            }
            return (node if ok else None), (0 if ok else INF)
        best_score = None
        best_u = None
        best_groups: dict[int, int] = {}
        for u in actions:
            nb = model.next_belief(belief, u)
            groups = model.split_by_observation(nb, sensor_mask)
            worst_bad = 0
            sum_bad = 0
            for g in groups.values():
                bc = bad_count(t + 1, g)
                worst_bad = max(worst_bad, bc)
                sum_bad += bc
            score = (worst_bad, sum_bad, u.bit_count(), u)
            if best_score is None or score < best_score:
                best_score = score
                best_u = u
                best_groups = groups
        children = {}
        worst_next = 0
        for obs, g in sorted(best_groups.items()):
            child, cost = build(t + 1, g)
            if child is None:
                return None, INF
            children[str(obs)] = child
            worst_next = max(worst_next, cost)
        node = {
            "t": t,
            "terminal": False,
            "belief": model.belief_states(belief),
            "u_mask": best_u,
            "action_cost": best_u.bit_count(),
            "children": children,
        }
        return node, best_u.bit_count() + worst_next

    initial_belief = 0
    for sid in model.initials:
        initial_belief |= 1 << sid
    root_groups = model.split_by_observation(initial_belief, sensor_mask)
    root_branches = {}
    worst = 0
    possible = True
    for obs, g in sorted(root_groups.items()):
        node, cost = build(0, g)
        if node is None:
            possible = False
            break
        root_branches[str(obs)] = node
        worst = max(worst, cost)
    if not possible:
        return {
            "possible": False,
            "min_interventions": None,
            "policy": None,
            "sensor_mask": sensor_mask,
            "actuator_mask": act_mask,
        }
    return {
        "possible": True,
        "min_interventions": worst,
        "policy": {
            "definition": "greedy_receding_horizon_policy",
            "t": 0,
            "observation_branches": root_branches,
        },
        "sensor_mask": sensor_mask,
        "actuator_mask": act_mask,
    }


def verify_policy(
    model: ControlModel,
    sensor_mask: int,
    act_mask: int,
    policy: dict,
    expected_cost: int | None = None,
) -> dict:
    """Exhaustively simulate every environment branch through a policy tree."""
    failures: list[dict] = []
    max_cost = 0
    leaves = 0
    node_visits = 0
    root_branches = policy["observation_branches"]
    stack = []
    for sid in model.initials:
        obs0 = model.obs_of_sid(sid, sensor_mask)
        key = str(obs0)
        if key not in root_branches:
            failures.append({"reason": "missing_root_branch", "obs": obs0, "sid": sid})
            continue
        stack.append((sid, root_branches[key], 0, 0))
    while stack:
        sid, node, total, t = stack.pop()
        node_visits += 1
        if node.get("terminal"):
            leaves += 1
            max_cost = max(max_cost, total)
            if not model.target_ok[sid]:
                failures.append(
                    {
                        "reason": "target_miss",
                        "t": t,
                        "x": model.state_x[sid],
                        "q": model.state_q[sid],
                    }
                )
            continue
        if node["t"] != t:
            failures.append({"reason": "layer_mismatch", "node_t": node["t"], "t": t})
            continue
        u = node["u_mask"]
        if u & ~act_mask:
            failures.append({"reason": "disallowed_actuator", "u": u})
        next_total = total + u.bit_count()
        if t >= model.horizon:
            failures.append({"reason": "action_past_deadline", "t": t})
            continue
        x = model.state_x[sid]
        q = model.state_q[sid]
        for b, q_next in model.env.transitions[(x, q)]:
            x_next = apply_block(model.rule, model.w, x, b) ^ u
            nsid = model.index[(x_next, q_next)]
            obs_key = str(model.obs_of_sid(nsid, sensor_mask))
            if obs_key not in node["children"]:
                failures.append(
                    {
                        "reason": "missing_child_branch",
                        "t": t + 1,
                        "obs": obs_key,
                    }
                )
                continue
            stack.append((nsid, node["children"][obs_key], next_total, t + 1))
    verified = not failures and (
        expected_cost is None or max_cost == expected_cost
    )
    return {
        "verified": verified,
        "failures": failures,
        "max_interventions_on_paths": max_cost,
        "leaf_paths_checked": leaves,
        "node_visits": node_visits,
    }


def _count_policy_tree(policy: dict) -> dict:
    decision_nodes = 0
    terminal_nodes = 0
    branch_edges = 0

    def walk(node: dict):
        nonlocal decision_nodes, terminal_nodes, branch_edges
        if node.get("terminal"):
            terminal_nodes += 1
            return
        decision_nodes += 1
        children = node.get("children", {})
        branch_edges += len(children)
        for child in children.values():
            walk(child)

    for node in policy.get("observation_branches", {}).values():
        walk(node)
    return {
        "decision_nodes": decision_nodes,
        "terminal_nodes": terminal_nodes,
        "branch_edges": branch_edges,
        "root_observation_branches": len(policy.get("observation_branches", {})),
    }


def policy_resource_metrics(
    model: ControlModel,
    sensor_mask: int,
    act_mask: int,
    policy: dict,
    search_result: dict,
    verification: dict | None = None,
) -> dict:
    """Separate policy storage, interface/preprocessing, and online runtime."""
    w = model.w
    T = model.horizon
    tree = _count_policy_tree(policy)
    sensor_bits = sensor_mask.bit_count()
    obs_bits = sensor_bits
    action_bits = w
    decision_table_bits = tree["decision_nodes"] * action_bits
    branch_table_bits = tree["branch_edges"] * obs_bits
    policy_table_bits = decision_table_bits + branch_table_bits
    state_count = 1 << w
    env_iface = environment_interface_metrics(model.env)
    return {
        "cost_unit": "worst-case number of single-cell additive interventions",
        "min_interventions": search_result["min_interventions"],
        "policy_decision_nodes": tree["decision_nodes"],
        "policy_terminal_nodes": tree["terminal_nodes"],
        "policy_root_observation_branches": tree["root_observation_branches"],
        "policy_branch_edges": tree["branch_edges"],
        "policy_decision_table_bits": decision_table_bits,
        "policy_branch_table_bits": branch_table_bits,
        "policy_table_bits": policy_table_bits,
        "full_state_baseline": {
            "persistent_state_bits": w,
            "full_state_controller_entries": T * (1 << w),
            "full_state_controller_bits": T * (1 << w) * (2 * w),
        },
        "interface_and_preprocessing": {
            **env_iface,
            "sensor_state_projection_table_entries": state_count,
            "sensor_state_projection_table_bits": state_count * sensor_bits,
            "actuator_map_entries": 1 << w,
            "actuator_map_bits": (1 << w) * w,
            "preprocessing_dp_states_explored": search_result.get(
                "dp_states_explored", search_result.get("sequences_checked")
            ),
            "verification_paths_checked": (
                None if verification is None else verification["leaf_paths_checked"]
            ),
        },
        "runtime": {
            "sensor_bits_read_per_step": sensor_bits,
            "policy_table_lookups_per_step": 1,
            "environment_interface_lookups_per_step": 1,
            "cell_rule_evaluations_per_step": w,
        },
    }


def open_loop_resource_metrics(
    model: ControlModel, act_mask: int, result: dict
) -> dict:
    env_iface = environment_interface_metrics(model.env)
    w = model.w
    sequence = result.get("example_sequence") or []
    return {
        "cost_unit": "total single-cell additive interventions over open-loop sequence",
        "min_interventions": result["min_interventions"],
        "possible": result["possible"],
        "sequence": sequence,
        "open_loop_policy_bits": len(sequence) * w,
        "full_state_baseline": {
            "persistent_state_bits": w,
            "full_state_controller_entries": model.horizon * (1 << w),
            "full_state_controller_bits": model.horizon * (1 << w) * (2 * w),
        },
        "interface_and_preprocessing": {
            **env_iface,
            "actuator_map_entries": 1 << w,
            "actuator_map_bits": (1 << w) * w,
            "preprocessing_sequences_checked": result.get("sequences_checked"),
        },
        "runtime": {
            "interventions_scheduled_per_step": len(sequence),
            "open_loop_table_lookups_per_step": 0,
            "cell_rule_evaluations_per_step": w,
        },
    }


def actuator_location_table(
    model: ControlModel,
    mode: str,
    sensor_mask: int = None,
    library_cells: list[int] | tuple[int, ...] | None = None,
) -> dict:
    """Exact single-actuator-location cost table for open-loop or feedback."""
    if library_cells is None:
        library_cells = tuple(range(model.w))
    library_cells = tuple(sorted(set(library_cells)))
    table = {}
    for loc in library_cells:
        am = 1 << loc
        if mode == "open":
            res = open_loop_min(model, am)
            table[str(loc)] = {
                "possible": res["possible"],
                "min_interventions": res["min_interventions"],
                "example_sequence": res["example_sequence"],
            }
        elif mode == "feedback":
            if sensor_mask is None:
                raise ValueError("feedback actuator placement needs sensor_mask")
            res = feedback_minimax(model, sensor_mask, am)
            table[str(loc)] = {
                "possible": res["possible"],
                "min_interventions": res["min_interventions"],
            }
        else:
            raise ValueError("mode must be 'open' or 'feedback'")
    finite = [
        (int(loc), rec["min_interventions"])
        for loc, rec in table.items()
        if rec["possible"]
    ]
    if finite:
        best_cost = min(cost for _, cost in finite)
        optimal_locations = sorted(
            loc for loc, cost in finite if cost == best_cost
        )
    else:
        best_cost = None
        optimal_locations = []
    return {
        "environment": model.env.name,
        "mode": mode,
        "target_cell": model.target_cell,
        "desired": model.desired,
        "sensor_mask": sensor_mask,
        "single_location_table": table,
        "best_cost": best_cost,
        "optimal_locations": optimal_locations,
    }


def exact_actuator_location_sets(
    model: ControlModel,
    mode: str,
    sensor_mask: int = None,
    library_cells: list[int] | tuple[int, ...] | None = None,
) -> dict:
    """Exhaustive minimum installed actuator-location sets and costs."""
    if library_cells is None:
        library_cells = tuple(range(model.w))
    library_cells = tuple(sorted(set(library_cells)))
    by_size = {}
    best_override = None
    for k in range(len(library_cells) + 1):
        records = []
        for cells in combinations(library_cells, k):
            am = 0
            for c in cells:
                am |= 1 << c
            if mode == "open":
                res = open_loop_min(model, am)
                mi = res["min_interventions"] if res["possible"] else None
            elif mode == "feedback":
                if sensor_mask is None:
                    raise ValueError("feedback needs sensor_mask")
                res = feedback_minimax(model, sensor_mask, am)
                mi = res["min_interventions"] if res["possible"] else None
            else:
                raise ValueError(mode)
            records.append({"cells": list(cells), "possible": res["possible"], "min_interventions": mi})
        by_size[str(k)] = records
        finite_costs = [r["min_interventions"] for r in records if r["possible"]]
        if finite_costs:
            best_here = min(finite_costs)
            if best_override is None or best_here < best_override[0]:
                best_override = (best_here, k)
    return {
        "environment": model.env.name,
        "mode": mode,
        "by_location_count": by_size,
        "minimum_cost": None if best_override is None else best_override[0],
        "minimum_cost_location_count": None if best_override is None else best_override[1],
    }


def compare_control_environments(
    rule: int,
    w: int,
    horizon: int,
    env_names: tuple[str, ...] | list[str],
    target_cell: int = 0,
    desired: int = 1,
    sensor_mask: int | None = None,
    act_mask: int | None = None,
    initial_states=None,
) -> dict:
    """Exact open-loop and feedback costs across environments for one rule."""
    from .systems import make_named_environment

    if sensor_mask is None:
        sensor_mask = (1 << w) - 1
    if act_mask is None:
        act_mask = (1 << w) - 1
    per_env = {}
    for name in env_names:
        env = make_named_environment(rule, w, name)
        model = ControlModel(
            env,
            horizon,
            initial_states=initial_states,
            target_cell=target_cell,
            desired=desired,
        )
        fb = feedback_minimax(model, sensor_mask, act_mask, build_policy=True)
        ol = open_loop_min(model, act_mask)
        verify = (
            verify_policy(model, sensor_mask, act_mask, fb["policy"], fb["min_interventions"])
            if fb["possible"]
            else None
        )
        per_env[name] = {
            "feedback": {
                "possible": fb["possible"],
                "min_interventions": fb["min_interventions"],
                "dp_states_explored": fb["dp_states_explored"],
                "verification": verify,
            },
            "open_loop": {
                "possible": ol["possible"],
                "min_interventions": ol["min_interventions"],
                "example_sequence": ol["example_sequence"],
            },
        }
    # Summarize changes.
    feedback_changes = []
    open_loop_changes = []
    gap_changes = []
    names = list(per_env)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            fa, fb_ = per_env[a]["feedback"]["min_interventions"], per_env[b]["feedback"]["min_interventions"]
            oa, ob = per_env[a]["open_loop"]["min_interventions"], per_env[b]["open_loop"]["min_interventions"]
            if fa != fb_:
                feedback_changes.append({"env_a": a, "env_b": b, "a": fa, "b": fb_})
            if oa != ob:
                open_loop_changes.append({"env_a": a, "env_b": b, "a": oa, "b": ob})
            gap_a = None if oa is None or fa is None else oa - fa
            gap_b = None if ob is None or fb_ is None else ob - fb_
            if gap_a != gap_b:
                gap_changes.append(
                    {"env_a": a, "env_b": b, "a": gap_a, "b": gap_b}
                )
    return {
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "target_cell": target_cell,
        "desired": desired,
        "sensor_mask": sensor_mask,
        "actuator_mask": act_mask,
        "per_environment": per_env,
        "feedback_cost_changes": feedback_changes,
        "open_loop_cost_changes": open_loop_changes,
        "feedback_gap_changes": gap_changes,
    }
