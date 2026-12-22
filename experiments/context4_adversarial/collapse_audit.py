"""Independent adversarial checks of response-equality collapse (Round 4)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product
from collections import Counter, defaultdict
from typing import Any, Dict, Hashable, Iterable, List, Mapping, Optional, Sequence, Tuple

from .core import ceil_log2


@dataclass(frozen=True)
class Mealy:
    name: str
    states: Tuple[Hashable, ...]
    inputs: Tuple[Hashable, ...]
    outputs: Tuple[Hashable, ...]
    delta: Mapping[Tuple[Hashable, Hashable], Hashable]
    lam: Mapping[Tuple[Hashable, Hashable], Hashable]
    initial: Tuple[Hashable, ...]


@dataclass(frozen=True)
class Env:
    name: str
    states: Tuple[Hashable, ...]
    ext_inputs: Tuple[Hashable, ...]
    external_outputs: Tuple[Hashable, ...]
    interface_inputs: Tuple[Hashable, ...]
    interface_outputs: Tuple[Hashable, ...]
    omega: Mapping[Tuple[Hashable, Hashable], Hashable]
    eta: Mapping[Tuple[Hashable, Hashable, Hashable], Hashable]
    zeta: Mapping[Tuple[Hashable, Hashable, Hashable], Hashable]
    initial: Tuple[Hashable, ...]


def couple(region: Mealy, env: Env) -> Mealy:
    states = tuple((s, q) for s in region.states for q in env.states)
    delta = {}
    lam = {}
    for s in region.states:
        for q in env.states:
            for u in env.ext_inputs:
                a = env.omega[(q, u)]
                y = region.lam[(s, a)]
                delta[((s, q), u)] = (region.delta[(s, a)], env.eta[(q, u, y)])
                lam[((s, q), u)] = env.zeta[(q, u, y)]
    initial = tuple((s, q) for s in region.initial for q in env.initial)
    out_vals = tuple(sorted(set(lam.values()), key=repr))
    return Mealy(f"{region.name}||{env.name}", states, env.ext_inputs, out_vals, delta, lam, initial)


def reachable_states(machine: Mealy, initial: Optional[Iterable[Hashable]] = None) -> Tuple[Hashable, ...]:
    init = tuple(machine.initial if initial is None else initial)
    seen = set(init)
    stack = list(init)
    while stack:
        s = stack.pop()
        for a in machine.inputs:
            t = machine.delta[(s, a)]
            if t not in seen:
                seen.add(t)
                stack.append(t)
    return tuple(sorted(seen, key=repr))


def minimize_mealy(machine: Mealy, initial: Optional[Iterable[Hashable]] = None):
    reach = reachable_states(machine, initial)
    # initial partition by output rows over all inputs
    sigs = {
        s: tuple(repr(machine.lam[(s, a)]) for a in machine.inputs)
        for s in reach
    }
    uniq = sorted(set(sigs.values()))
    cls = {s: uniq.index(sigs[s]) for s in reach}
    while True:
        new_sig = {}
        for s in reach:
            new_sig[s] = (
                cls[s],
                tuple(cls[machine.delta[(s, a)]] for a in machine.inputs),
            )
        uniq = sorted(set(new_sig.values()))
        new_cls = {s: uniq.index(new_sig[s]) for s in reach}
        if all(new_cls[s] == cls[s] for s in reach):
            break
        cls = new_cls
    n = len(set(cls.values()))
    # quotient output/transition by representative
    rep = {}
    for s in reach:
        rep.setdefault(cls[s], s)
    q_states = tuple(range(n))
    q_delta = {}
    q_lam = {}
    for c, s in rep.items():
        for a in machine.inputs:
            q_delta[(c, a)] = cls[machine.delta[(s, a)]]
            q_lam[(c, a)] = machine.lam[(s, a)]
    q = Mealy(
        f"{machine.name}/min",
        q_states,
        machine.inputs,
        machine.outputs,
        q_delta,
        q_lam,
        tuple(sorted({cls[s] for s in machine.initial if s in cls})),
    )
    return {
        "states": n,
        "bits": ceil_log2(n) if n > 1 else 0,
        "class_of": cls,
        "quotient": q,
        "reachable": reach,
    }


def rooted_canonical_key(machine: Mealy, root: Hashable) -> Any:
    minim = minimize_mealy(machine, initial=(root,))
    q = minim["quotient"]
    states = q.states
    n = len(states)
    index = {s: k for k, s in enumerate(states)}
    out_enc = {
        (k, i): repr(q.lam[(s, a)])
        for k, s in enumerate(states)
        for i, a in enumerate(q.inputs)
    }
    next_idx = {
        (k, i): index[q.delta[(s, a)]]
        for k, s in enumerate(states)
        for i, a in enumerate(q.inputs)
    }
    root_cls = minim["class_of"][root]
    root_idx = index[root_cls]
    best = None
    for perm in permutations(range(n)):
        rows = []
        for old in range(n):
            edges = tuple(
                (i, out_enc[(old, i)], perm[next_idx[(old, i)]])
                for i in range(len(q.inputs))
            )
            rows.append((perm[old], edges))
        rows.sort()
        cand = (perm[root_idx], tuple(rows))
        if best is None or cand < best:
            best = cand
    return best


def response_tree(machine: Mealy, state: Hashable, horizon: int, memo=None) -> Any:
    if horizon == 0:
        return ()
    if memo is None:
        memo = {}
    key = (state, horizon)
    if key in memo:
        return memo[key]
    sig = tuple(
        (
            i,
            repr(machine.lam[(state, a)]),
            response_tree(machine, machine.delta[(state, a)], horizon - 1, memo),
        )
        for i, a in enumerate(machine.inputs)
    )
    memo[key] = sig
    return sig


def response_profile(region: Mealy, env: Env, horizon: Optional[int]) -> frozenset:
    prod = couple(region, env)
    vals = {}
    memo = {}
    for s0 in region.initial:
        vec = []
        for q0 in env.initial:
            if horizon is None:
                vec.append(rooted_canonical_key(prod, (s0, q0)))
            else:
                vec.append(response_tree(prod, (s0, q0), horizon, memo))
        vals[s0] = tuple(vec)
    return frozenset(vals.values())


def layered_cost_singleton(region: Mealy, env: Env, horizon: int) -> dict:
    prod = couple(region, env)
    init = set(prod.initial)
    layers = [frozenset(init)]
    for _ in range(horizon):
        nxt = set()
        for s in layers[-1]:
            for a in prod.inputs:
                nxt.add(prod.delta[(s, a)])
        layers.append(frozenset(nxt))
    counts = []
    for t, layer in enumerate(layers):
        if t == horizon:
            counts.append(1)
        else:
            memo = {}
            sigs = {s: response_tree(prod, s, horizon - t, memo) for s in layer}
            counts.append(len(set(sigs.values())))
    return {
        "layer_counts": counts,
        "max_layer_states": max(counts),
        "bits": ceil_log2(max(counts)) if max(counts) > 1 else 0,
    }


def singleton_stationary_cost(region: Mealy, env: Env) -> dict:
    prod = couple(region, env)
    minim = minimize_mealy(prod)
    return {"states": minim["states"], "bits": minim["bits"]}


# ---------------------------------------------------------------------------
# Enumerated exhaustive small scan: 2 states, 1 input, 2 outputs, singleton env
# ---------------------------------------------------------------------------


def all_two_state_one_input_regions() -> List[Mealy]:
    outs = []
    for dt in product((0, 1), repeat=2):
        for lt in product((0, 1), repeat=2):
            for init in ((0,), (1,), (0, 1)):
                outs.append(
                    Mealy(
                        name=f"R_{dt}_{lt}_{init}",
                        states=(0, 1),
                        inputs=(0,),
                        outputs=(0, 1),
                        delta={(0, 0): dt[0], (1, 0): dt[1]},
                        lam={(0, 0): lt[0], (1, 0): lt[1]},
                        initial=init,
                    )
                )
    return outs


def observation_env(obs_map: Mapping[int, int], name: str) -> Env:
    return Env(
        name=name,
        states=(0,),
        ext_inputs=(0,),
        external_outputs=tuple(sorted(set(obs_map.values()))),
        interface_inputs=(0,),
        interface_outputs=(0, 1),
        omega={(0, 0): 0},
        eta={(0, 0, 0): 0, (0, 0, 1): 0},
        zeta={(0, 0, b): obs_map[b] for b in (0, 1)},
        initial=(0,),
    )


def env_behavior_equal_region_candidate(
    region: Mealy,
    candidate: Mealy,
    initial_map: Mapping[Hashable, Hashable],
    env: Env,
) -> bool:
    starts = []
    for s0 in region.initial:
        t0 = initial_map[s0]
        for q0 in env.initial:
            starts.append((s0, t0, q0, q0))
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, t, q1, q2 = stack.pop()
        for u in env.ext_inputs:
            a1 = env.omega[(q1, u)]
            a2 = env.omega[(q2, u)]
            y1 = region.lam[(s, a1)]
            y2 = candidate.lam[(t, a2)]
            if env.zeta[(q1, u, y1)] != env.zeta[(q2, u, y2)]:
                return False
            nxt = (
                region.delta[(s, a1)],
                candidate.delta[(t, a2)],
                env.eta[(q1, u, y1)],
                env.eta[(q2, u, y2)],
            )
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return True


def bounded_stationary_search(region: Mealy, env: Env, max_states: int = 2) -> dict:
    inputs = region.inputs
    outputs = region.outputs
    feasible_sigs = set()
    min_reachable_bits = None
    min_reachable_states = None
    for n in range(1, max_states + 1):
        cells = [(s, a) for s in range(n) for a in inputs]
        for next_vals in product(range(n), repeat=len(cells)):
            delta = {cells[k]: next_vals[k] for k in range(len(cells))}
            for out_vals in product(outputs, repeat=len(cells)):
                lam = {cells[k]: out_vals[k] for k in range(len(cells))}
                cand = Mealy("cand", tuple(range(n)), inputs, outputs, delta, lam, (0,))
                valid_any = False
                for init_vals in product(range(n), repeat=len(region.initial)):
                    imap = {region.initial[k]: init_vals[k] for k in range(len(region.initial))}
                    if not env_behavior_equal_region_candidate(region, cand, imap, env):
                        continue
                    valid_any = True
                    # reachable replacement states in coupled product
                    starts = []
                    for s0 in region.initial:
                        for q0 in env.initial:
                            starts.append((s0, imap[s0], q0, q0))
                    seen = set(starts)
                    stack = list(starts)
                    reach_t = set(init_vals)
                    while stack:
                        s, t, q1, q2 = stack.pop()
                        for u in env.ext_inputs:
                            a1 = env.omega[(q1, u)]
                            a2 = env.omega[(q2, u)]
                            y1 = region.lam[(s, a1)]
                            y2 = cand.lam[(t, a2)]
                            t2 = cand.delta[(t, a2)]
                            reach_t.add(t2)
                            nxt = (
                                region.delta[(s, a1)],
                                t2,
                                env.eta[(q1, u, y1)],
                                env.eta[(q2, u, y2)],
                            )
                            if nxt not in seen:
                                seen.add(nxt)
                                stack.append(nxt)
                    cnt = len(reach_t)
                    bits = ceil_log2(cnt) if cnt > 1 else 0
                    if min_reachable_bits is None or bits < min_reachable_bits or (
                        bits == min_reachable_bits and cnt < min_reachable_states
                    ):
                        min_reachable_bits = bits
                        min_reachable_states = cnt
                if valid_any:
                    feasible_sigs.add((n, next_vals, out_vals))
    return {
        "feasible_signature_count": len(feasible_sigs),
        "feasible_signature_sha256": __import__("hashlib").sha256(
            repr(sorted(feasible_sigs)).encode()
        ).hexdigest(),
        "min_reachable_states": min_reachable_states,
        "min_bits": min_reachable_bits,
    }


def exhaustive_small_scan() -> dict:
    regions = all_two_state_one_input_regions()
    obs_maps = [
        (0, 0),
        (0, 1),
        (1, 0),
        (1, 1),
    ]
    envs = [observation_env({0: m[0], 1: m[1]}, f"obs{m}") for m in obs_maps]
    total_checks = 0
    collapse_violations = []
    quotient_violations = []
    table_set_mismatches = []
    for env in envs:
        rows = []
        for region in regions:
            row = {
                "region": region,
                "profiles": {},
                "costs": {},
                "quotient": minimize_mealy(region)["bits"],
            }
            for key, horizon in (("T1", 1), ("T2", 2), ("stationary", None)):
                row["profiles"][key] = response_profile(region, env, horizon)
                if horizon is None:
                    row["costs"][key] = singleton_stationary_cost(region, env)
                else:
                    row["costs"][key] = layered_cost_singleton(region, env, horizon)
            # bounded replacement table identity on stationarity
            row["bounded"] = bounded_stationary_search(region, env, max_states=2)
            rows.append(row)
        for key in ("T1", "T2", "stationary"):
            groups = defaultdict(list)
            for row in rows:
                groups[row["profiles"][key]].append(row)
            for group in groups.values():
                if len(group) < 2:
                    continue
                base = group[0]
                for other in group[1:]:
                    total_checks += 1
                    if base["costs"][key] != other["costs"][key]:
                        collapse_violations.append(
                            {"env": env.name, "horizon": key, "a": base["region"].name, "b": other["region"].name}
                        )
        # stationary feasible table sets and quotient cost comparison
        groups = defaultdict(list)
        for row in rows:
            groups[row["profiles"]["stationary"]].append(row)
        for group in groups.values():
            if len(group) < 2:
                continue
            base = group[0]
            for other in group[1:]:
                if base["bounded"]["feasible_signature_sha256"] != other["bounded"]["feasible_signature_sha256"]:
                    table_set_mismatches.append(
                        {"env": env.name, "a": base["region"].name, "b": other["region"].name}
                    )
                if base["quotient"] != other["quotient"]:
                    quotient_violations.append(
                        {
                            "env": env.name,
                            "a": base["region"].name,
                            "b": other["region"].name,
                            "quotient_bits": [base["quotient"], other["quotient"]],
                            "arbitrary_bits": base["costs"]["stationary"]["bits"],
                        }
                    )
    return {
        "regions": len(regions),
        "environments": len(envs),
        "profile_equality_cost_checks": total_checks,
        "collapse_violations": collapse_violations[:2],
        "collapse_violation_count": len(collapse_violations),
        "stationary_feasible_table_set_mismatch_count": len(table_set_mismatches),
        "quotient_full_output_cost_violation_count": len(quotient_violations),
        "quotient_violation_example": quotient_violations[0] if quotient_violations else None,
    }


# ---------------------------------------------------------------------------
# Explicit collapse / failure-boundary fixtures
# ---------------------------------------------------------------------------


def parity2_parity4_fixture() -> dict:
    B = (0, 1, 2, 3)

    def parity_env():
        return Env(
            "E_parity_coarse_single",
            (0,),
            (0,),
            (0, 1),
            (0,),
            B,
            {(0, 0): 0},
            {(0, 0, b): 0 for b in B},
            {(0, 0, b): b % 2 for b in B},
            (0,),
        )

    r2 = Mealy(
        "R_parity2",
        (0, 1),
        (0,),
        B,
        {(0, 0): 1, (1, 0): 0},
        {(0, 0): 0, (1, 0): 1},
        (0,),
    )
    r4 = Mealy(
        "R_parity4",
        (0, 1, 2, 3),
        (0,),
        B,
        {(0, 0): 1, (1, 0): 2, (2, 0): 3, (3, 0): 0},
        {(0, 0): 0, (1, 0): 1, (2, 0): 2, (3, 0): 3},
        (0,),
    )
    env = parity_env()
    profiles = {}
    costs = {}
    for name, r in (("R2", r2), ("R4", r4)):
        profiles[name] = {}
        costs[name] = {}
        for key, h in (("T1", 1), ("T2", 2), ("T3", 3), ("stationary", None)):
            profiles[name][key] = response_profile(r, env, h)
            costs[name][key] = (
                singleton_stationary_cost(r, env) if h is None else layered_cost_singleton(r, env, h)
            )
    return {
        "E_response_equal": {
            key: profiles["R2"][key] == profiles["R4"][key] for key in profiles["R2"]
        },
        "arbitrary_costs": costs,
        "ordinary_full_output_min_states": [
            minimize_mealy(r2)["states"],
            minimize_mealy(r4)["states"],
        ],
        "full_output_quotient_bits": [minimize_mealy(r2)["bits"], minimize_mealy(r4)["bits"]],
    }


def not_a_vs_parity_accumulate_distribution() -> dict:
    r1 = Mealy(
        "R_not_a",
        (0,),
        (0, 1),
        (0, 1),
        {(0, 0): 0, (0, 1): 0},
        {(0, 0): 1, (0, 1): 0},
        (0,),
    )
    r2 = Mealy(
        "R_parity_accumulate",
        (0, 1),
        (0, 1),
        (0, 1),
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
        (0,),
    )
    env = Env(
        "E_full",
        (0,),
        (0, 1),
        (0, 1),
        (0, 1),
        (0, 1),
        {(0, u): u for u in (0, 1)},
        {(0, u, b): 0 for u in (0, 1) for b in (0, 1)},
        {(0, u, b): b for u in (0, 1) for b in (0, 1)},
        (0,),
    )
    dist_rows = {}
    for n in (1, 2, 3, 4):
        dists = []
        for r in (r1, r2):
            prod = couple(r, env)
            dist = Counter()
            for word in product(prod.inputs, repeat=n):
                st = prod.initial[0]
                out = []
                for u in word:
                    out.append(prod.lam[(st, u)])
                    st = prod.delta[(st, u)]
                dist[tuple(out)] += 1
            dists.append(dist)
        dist_rows[f"len{n}"] = {
            "equal": dists[0] == dists[1],
            "support_sizes": [len(dists[0]), len(dists[1])],
            "uniform_bijection": all(
                v == 1 and sum(dists[i].values()) == 2 ** n
                for i in (0, 1)
                for v in dists[i].values()
            ),
        }
    return {
        "distributions": dist_rows,
        "pointwise_profile_equal": response_profile(r1, env, None) == response_profile(r2, env, None),
        "pointwise_T2_equal": response_profile(r1, env, 2) == response_profile(r2, env, 2),
        "stationary_min_cost": [
            singleton_stationary_cost(r1, env),
            singleton_stationary_cost(r2, env),
        ],
    }


def hidden_initial_multi_init_fixture() -> dict:
    r_const = Mealy(
        "R_const0",
        (0,),
        (0, 1),
        (0, 1),
        {(0, a): 0 for a in (0, 1)},
        {(0, a): 0 for a in (0, 1)},
        (0,),
    )
    r_switch = Mealy(
        "R_delayed_switch",
        (0, 1),
        (0, 1),
        (0, 1),
        {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
        {(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
        (0,),
    )
    env = Env(
        "E_multi_init",
        ("q0", "q1"),
        (0,),
        (0, 1),
        (0, 1),
        (0, 1),
        {("q0", 0): 0, ("q1", 0): 1},
        {(q, 0, b): q for q in ("q0", "q1") for b in (0, 1)},
        {(q, 0, b): b for q in ("q0", "q1") for b in (0, 1)},
        ("q0", "q1"),
    )
    # compare only q0
    env_one = Env(
        "E_q0_only",
        ("q0",),
        (0,),
        (0, 1),
        (0, 1),
        (0, 1),
        {("q0", 0): 0},
        {("q0", 0, b): "q0" for b in (0, 1)},
        {("q0", 0, b): b for b in (0, 1)},
        ("q0",),
    )
    bf = {}
    for name, r in (("const", r_const), ("switch", r_switch)):
        # exhaustive one-state replacements under full env
        valid_one = 0
        for vals in product((0, 1), repeat=2):
            cand = Mealy(
                "one",
                (0,),
                (0, 1),
                (0, 1),
                {(0, a): 0 for a in (0, 1)},
                {(0, a): vals[i] for i, a in enumerate((0, 1))},
                (0,),
            )
            if env_behavior_equal_region_candidate(r, cand, {0: 0}, env):
                valid_one += 1
        bf[name] = {"one_state_valid_count_full_Q0": valid_one}
    return {
        "q0_only_response_equal": response_profile(r_const, env_one, None)
        == response_profile(r_switch, env_one, None),
        "full_Q0_response_equal": response_profile(r_const, env, None)
        == response_profile(r_switch, env, None),
        "full_Q0_one_state_search": bf,
        "identity_two_state_replacement_valid": env_behavior_equal_region_candidate(
            r_switch, r_switch, {0: 0, 1: 1}, env
        ),
    }


def changed_initial_set_fixture() -> dict:
    r_const = Mealy(
        "R_const0",
        (0,),
        (0,),
        (0, 1),
        {(0, 0): 0},
        {(0, 0): 0},
        (0,),
    )
    r_two = Mealy(
        "R_two_consts",
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 0, (1, 0): 1},
        {(0, 0): 0, (1, 0): 1},
        (0,),
    )
    r_two_all = Mealy(
        "R_two_consts_all",
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 0, (1, 0): 1},
        {(0, 0): 0, (1, 0): 1},
        (0, 1),
    )
    env = observation_env({0: 0, 1: 1}, "full1")
    return {
        "fixed_initial_response_equal": response_profile(r_const, env, None)
        == response_profile(r_two, env, None),
        "fixed_initial_costs": [
            singleton_stationary_cost(r_const, env),
            singleton_stationary_cost(r_two, env),
        ],
        "all_initial_costs": [
            singleton_stationary_cost(r_const, env),
            singleton_stationary_cost(r_two_all, env),
        ],
    }


def finite_horizon_vs_stationary_fixture() -> dict:
    r_delay2 = Mealy(
        "R_delay2",
        (0, 1, 2),
        (0, 1),
        (0, 1),
        {(s, a): (1 if s == 0 else 2) for s in (0, 1, 2) for a in (0, 1)},
        {(s, a): (0 if s in (0, 1) else 1) for s in (0, 1, 2) for a in (0, 1)},
        (0,),
    )
    r_const = Mealy(
        "R_const0",
        (0,),
        (0, 1),
        (0, 1),
        {(0, a): 0 for a in (0, 1)},
        {(0, a): 0 for a in (0, 1)},
        (0,),
    )
    env = Env(
        "E_full",
        (0,),
        (0, 1),
        (0, 1),
        (0, 1),
        (0, 1),
        {(0, u): u for u in (0, 1)},
        {(0, u, b): 0 for u in (0, 1) for b in (0, 1)},
        {(0, u, b): b for u in (0, 1) for b in (0, 1)},
        (0,),
    )
    rows = {}
    for T in (1, 2, 3):
        rows[f"T{T}"] = {
            "profiles_equal": response_profile(r_delay2, env, T)
            == response_profile(r_const, env, T),
            "delay2_layered": layered_cost_singleton(r_delay2, env, T),
            "const_layered": layered_cost_singleton(r_const, env, T),
        }
    return {
        "horizons": rows,
        "stationary_delay2": singleton_stationary_cost(r_delay2, env),
        "stationary_const": singleton_stationary_cost(r_const, env),
        "T3_profiles_equal": response_profile(r_delay2, env, 3)
        == response_profile(r_const, env, 3),
    }


def run() -> dict:
    return {
        "exhaustive_small_scan": exhaustive_small_scan(),
        "parity2_parity4": parity2_parity4_fixture(),
        "distribution_pair": not_a_vs_parity_accumulate_distribution(),
        "hidden_initial_state": hidden_initial_multi_init_fixture(),
        "changed_initial_set": changed_initial_set_fixture(),
        "finite_horizon_vs_stationary": finite_horizon_vs_stationary_fixture(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
