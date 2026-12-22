"""Independent adversarial checks for composition/feedback claims (Round 4)."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Any, Dict, List, Tuple

from .core import ceil_log2


# Minimal independent Mealy/environment structures (different representation
# from the collapse module is unnecessary; we use small dict tables directly).


def mk_machine(states, inputs, outputs, delta, lam, initial):
    return {
        "states": tuple(states),
        "inputs": tuple(inputs),
        "outputs": tuple(outputs),
        "delta": dict(delta),
        "lam": dict(lam),
        "initial": tuple(initial),
    }


def mk_env(states, ext_inputs, ext_outputs, if_inputs, if_outputs, omega, eta, zeta, initial):
    return {
        "states": tuple(states),
        "ext_inputs": tuple(ext_inputs),
        "ext_outputs": tuple(ext_outputs),
        "if_inputs": tuple(if_inputs),
        "if_outputs": tuple(if_outputs),
        "omega": dict(omega),
        "eta": dict(eta),
        "zeta": dict(zeta),
        "initial": tuple(initial),
    }


def reachable_env_states(env, region_outputs):
    seen = set(env["initial"])
    stack = list(env["initial"])
    while stack:
        q = stack.pop()
        for u in env["ext_inputs"]:
            for y in region_outputs:
                qn = env["eta"][(q, u, y)]
                if qn not in seen:
                    seen.add(qn)
                    stack.append(qn)
    return tuple(sorted(seen, key=repr))


def context_reachable_region_states(region, env):
    starts = [(s, q) for s in region["initial"] for q in env["initial"]]
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, q = stack.pop()
        for u in env["ext_inputs"]:
            x = env["omega"][(q, u)]
            y = region["lam"][(s, x)]
            nxt = (region["delta"][(s, x)], env["eta"][(q, u, y)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return tuple(sorted({s for s, _ in seen}, key=repr))


def coarsest_econgruence(region, env):
    qE = reachable_env_states(env, region["outputs"])
    states = context_reachable_region_states(region, env)
    block = {s: 0 for s in states}
    ext_inputs = tuple(sorted(env["ext_inputs"], key=repr))
    while True:
        sigs = {}
        for s in states:
            sig = []
            for q in qE:
                for u in ext_inputs:
                    x = env["omega"][(q, u)]
                    y = region["lam"][(s, x)]
                    z = env["zeta"][(q, u, y)]
                    qn = env["eta"][(q, u, y)]
                    sn = region["delta"][(s, x)]
                    sig.append((repr(z), repr(qn), block[sn]))
            sigs[s] = tuple(sig)
        uniq = sorted(set(sigs.values()), key=repr)
        new_block = {s: uniq.index(sigs[s]) for s in states}
        if all(
            (new_block[a] == new_block[b]) == (block[a] == block[b])
            for a in states
            for b in states
        ):
            block = new_block
            break
        block = new_block
    n = len(set(block.values()))
    return {"c_states": n, "c_bits": ceil_log2(n) if n > 1 else 0, "block": block}


def full_behavior_witness(m1, m2):
    start = (m1["initial"], m2["initial"])
    seen = {start}
    stack = [start]
    while stack:
        s1s, s2s = stack.pop()
        # compare all initial pairs (tuples of region initial states)
        for s1, s2 in product(s1s, s2s):
            for x in m1["inputs"]:
                if m1["lam"][(s1, x)] != m2["lam"][(s2, x)]:
                    return (s1, s2, x)
        break
    # BFS over paired state tuples
    starts = tuple((s1, s2) for s1 in m1["initial"] for s2 in m2["initial"])
    seen = set(starts)
    stack = list(starts)
    while stack:
        s1, s2 = stack.pop()
        for x in m1["inputs"]:
            if m1["lam"][(s1, x)] != m2["lam"][(s2, x)]:
                return (s1, s2, x)
            nxt = (m1["delta"][(s1, x)], m2["delta"][(s2, x)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return None


def env_behavior_equal(region, cand, initial_map, env):
    starts = []
    for s0 in region["initial"]:
        t0 = initial_map[s0]
        for q0 in env["initial"]:
            starts.append((s0, t0, q0, q0))
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, t, q1, q2 = stack.pop()
        for u in env["ext_inputs"]:
            x1 = env["omega"][(q1, u)]
            x2 = env["omega"][(q2, u)]
            y1 = region["lam"][(s, x1)]
            y2 = cand["lam"][(t, x2)]
            if env["zeta"][(q1, u, y1)] != env["zeta"][(q2, u, y2)]:
                return False
            nxt = (
                region["delta"][(s, x1)],
                cand["delta"][(t, x2)],
                env["eta"][(q1, u, y1)],
                env["eta"][(q2, u, y2)],
            )
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return True


def valid_one_state_replacements(region, env):
    valid = []
    for vals in product(region["outputs"], repeat=len(region["inputs"])):
        cand = mk_machine(
            (0,),
            region["inputs"],
            region["outputs"],
            {(0, a): 0 for a in region["inputs"]},
            {(0, a): vals[i] for i, a in enumerate(region["inputs"])},
            (0,),
        )
        if env_behavior_equal(region, cand, {s: 0 for s in region["initial"]}, env):
            valid.append(vals)
    return valid


def minimal_quotient_witness() -> dict:
    r = mk_machine(
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 1, (1, 0): 0},
        {(0, 0): 1, (1, 0): 0},
        (0,),
    )
    env = mk_env(
        (0, 1),
        (0,),
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 0, (1, 0): 0},
        {(0, 0, 0): 0, (0, 0, 1): 1, (1, 0, 0): 0, (1, 0, 1): 0},
        {(0, 0, 0): 1, (0, 0, 1): 0, (1, 0, 0): 1, (1, 0, 1): 1},
        (0,),
    )
    env_raw = mk_env(
        (0, 1),
        (0,),
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 0, (1, 0): 0},
        {(0, 0, 0): 0, (0, 0, 1): 1, (1, 0, 0): 0, (1, 0, 1): 0},
        {(q, u, y): y for q in (0, 1) for u in (0,) for y in (0, 1)},
        (0,),
    )
    r1 = mk_machine(
        (0,),
        (0,),
        (0, 1),
        {(0, 0): 0},
        {(0, 0): 1},
        (0,),
    )
    cq_r = coarsest_econgruence(r, env)
    one_valid = valid_one_state_replacements(r, env)
    one_valid_raw = valid_one_state_replacements(r, env_raw)
    return {
        "region_states": 2,
        "environment_states": 2,
        "quotient_cost_region": (cq_r["c_states"], cq_r["c_bits"]),
        "one_state_valid_count_coarse": len(one_valid),
        "one_state_valid_coarse": bool(one_valid),
        "env_behavior_equal_r_r1": env_behavior_equal(r, r1, {0: 0}, env),
        "full_interface_behavior_equal_r_r1": full_behavior_witness(r, r1) is None,
        "raw_observation_quotient_cost": (
            coarsest_econgruence(r, env_raw)["c_states"],
            coarsest_econgruence(r, env_raw)["c_bits"],
        ),
        "raw_one_state_valid_count": len(one_valid_raw),
        "gap_vanishes_raw": len(one_valid_raw) == 0,
    }


def one_state_env_scan() -> dict:
    machines = []
    for dt in product((0, 1), repeat=2):
        for lt in product((0, 1), repeat=2):
            machines.append(
                mk_machine(
                    (0, 1),
                    (0,),
                    (0, 1),
                    {(0, 0): dt[0], (1, 0): dt[1]},
                    {(0, 0): lt[0], (1, 0): lt[1]},
                    (0,),
                )
            )
    gap = 0
    checks = 0
    for m in machines:
        for zvals in product((0, 1), repeat=2):
            env = mk_env(
                (0,),
                (0,),
                (0, 1),
                (0,),
                (0, 1),
                {(0, 0): 0},
                {(0, 0, 0): 0, (0, 0, 1): 0},
                {(0, 0, 0): zvals[0], (0, 0, 1): zvals[1]},
                (0,),
            )
            checks += 1
            cq = coarsest_econgruence(m, env)["c_states"]
            valid_one = bool(valid_one_state_replacements(m, env))
            c_arb = 1 if valid_one else 2
            if c_arb < cq:
                gap += 1
    return {"checks": checks, "gap_cases": gap}


def two_state_env_scan() -> dict:
    r = mk_machine(
        (0, 1),
        (0,),
        (0, 1),
        {(0, 0): 1, (1, 0): 0},
        {(0, 0): 1, (1, 0): 0},
        (0,),
    )
    env_checks = 0
    gap_cases = 0
    feedback_gap = 0
    nonconst_trace_feedback = 0
    for eta_vals in product((0, 1), repeat=4):
        eta = {
            (0, 0, 0): eta_vals[0],
            (0, 0, 1): eta_vals[1],
            (1, 0, 0): eta_vals[2],
            (1, 0, 1): eta_vals[3],
        }
        for zeta_vals in product((0, 1), repeat=4):
            zeta = {
                (0, 0, 0): zeta_vals[0],
                (0, 0, 1): zeta_vals[1],
                (1, 0, 0): zeta_vals[2],
                (1, 0, 1): zeta_vals[3],
            }
            env = mk_env(
                (0, 1),
                (0,),
                (0, 1),
                (0,),
                (0, 1),
                {(0, 0): 0, (1, 0): 0},
                eta,
                zeta,
                (0,),
            )
            env_checks += 1
            cq = coarsest_econgruence(r, env)
            if cq["c_states"] <= 1:
                continue
            if not valid_one_state_replacements(r, env):
                continue
            gap_cases += 1
            is_feedback = any(
                len({eta[(q, 0, y)] for y in (0, 1)}) > 1 for q in (0, 1)
            )
            if is_feedback:
                feedback_gap += 1
            # trace length 8
            q = 0
            s = 0
            trace = []
            for _ in range(8):
                y = r["lam"][(s, 0)]
                trace.append(zeta[(q, 0, y)])
                s = r["delta"][(s, 0)]
                q = eta[(q, 0, y)]
            if len(set(trace)) > 1:
                nonconst_trace_feedback += 1
    return {
        "env_checks": env_checks,
        "gap_cases": gap_cases,
        "feedback_gap_cases": feedback_gap,
        "nonconstant_trace_gap_cases": nonconst_trace_feedback,
    }


def full_behavior_quotient_invariance_scan() -> dict:
    """Exhaustive 16-machine A={0},B={0,1} behavior-equal pair scan."""
    machines = []
    for dt in product((0, 1), repeat=2):
        for lt in product((0, 1), repeat=2):
            for init in ((0,), (1,), (0, 1)):
                machines.append(
                    mk_machine(
                        (0, 1),
                        (0,),
                        (0, 1),
                        {(0, 0): dt[0], (1, 0): dt[1]},
                        {(0, 0): lt[0], (1, 0): lt[1]},
                        init,
                    )
                )
    # three environments including delayed feedback and coarse observation
    envs = []
    envs.append(
        mk_env(
            (0,),
            (0,),
            (0, 1),
            (0,),
            (0, 1),
            {(0, 0): 0},
            {(0, 0, 0): 0, (0, 0, 1): 0},
            {(0, 0, 0): 0, (0, 0, 1): 1},
            (0,),
        )
    )
    envs.append(
        mk_env(
            (0, 1),
            (0,),
            (0, 1),
            (0,),
            (0, 1),
            {(0, 0): 0, (1, 0): 0},
            {(0, 0, 0): 0, (0, 0, 1): 1, (1, 0, 0): 0, (1, 0, 1): 0},
            {(0, 0, 0): 1, (0, 0, 1): 0, (1, 0, 0): 1, (1, 0, 1): 1},
            (0,),
        )
    )
    envs.append(
        mk_env(
            (0, 1),
            (0,),
            (0, 1),
            (0,),
            (0, 1),
            {(0, 0): 0, (1, 0): 0},
            {(q, 0, y): 1 - q for q in (0, 1) for y in (0, 1)},
            {(q, 0, y): y for q in (0, 1) for y in (0, 1)},
            (0,),
        )
    )
    pairs = 0
    checks = 0
    mismatches = []
    for i in range(len(machines)):
        for j in range(i + 1, len(machines)):
            if full_behavior_witness(machines[i], machines[j]) is not None:
                continue
            pairs += 1
            for ei, env in enumerate(envs):
                checks += 1
                c1 = coarsest_econgruence(machines[i], env)
                c2 = coarsest_econgruence(machines[j], env)
                if c1["c_states"] != c2["c_states"]:
                    mismatches.append((i, j, ei, c1["c_states"], c2["c_states"]))
    return {
        "machines": len(machines),
        "behavior_equal_pairs": pairs,
        "quotient_checks": checks,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:3],
    }


def run() -> dict:
    return {
        "minimal_quotient_witness": minimal_quotient_witness(),
        "one_state_env_scan": one_state_env_scan(),
        "two_state_env_scan": two_state_env_scan(),
        "full_behavior_quotient_invariance_scan": full_behavior_quotient_invariance_scan(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
